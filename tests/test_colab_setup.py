import contextlib
import importlib
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from urllib.error import URLError
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("course_setup", ROOT / "common" / "setup.py")
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)


@contextlib.contextmanager
def working_directory(path):
    previous = Path.cwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(previous)


class SetupTests(unittest.TestCase):
    def test_validate_names_and_paths(self):
        for name in ("", ".", "..", "a..b", "a/b", r"a\b", "a:b", "a\nb"):
            with self.subTest(name=name), self.assertRaises(setup.SetupError):
                setup.validate_experiment_name(name)
        for path in ("", "../secret", "a/../secret", "/absolute", r"a\..\secret",
                     "C:/file", "."):
            with self.subTest(path=path), self.assertRaises(setup.SetupError):
                setup.validate_manifest_entry(path)
        self.assertEqual(setup.validate_manifest_entry("Data/a b.csv"), "Data/a b.csv")

    def test_url_encodes_branch_and_path_segments(self):
        url = setup.github_raw_url("experiments", "Test Lab", "a #.csv", branch="test/branch")
        self.assertTrue(url.endswith("/test%2Fbranch/experiments/Test%20Lab/a%20%23.csv"))

    def test_required_and_optional_install_failure(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "requirements.txt"
            path.write_text("missing-package # import=missing_module\n", encoding="utf-8")
            failure = subprocess.CalledProcessError(1, ["pip"])
            with mock.patch.object(setup, "package_installed", return_value=False), \
                    mock.patch.object(setup.subprocess, "run", side_effect=failure):
                with self.assertRaises(setup.SetupError):
                    setup.install_requirements(path)
                setup.install_requirements(path, required=False)

    def test_missing_dependency_is_not_mistaken_for_missing_package(self):
        error = ModuleNotFoundError("missing dependency", name="dependency")
        with mock.patch.object(setup.importlib, "import_module", side_effect=error):
            with self.assertRaisesRegex(setup.SetupError, "dependency"):
                setup.package_installed("some_package")

    def test_failed_download_leaves_no_partial_file(self):
        with tempfile.TemporaryDirectory() as temp_dir, \
                mock.patch.object(setup.urllib.request, "urlretrieve",
                                  side_effect=URLError("offline")):
            with self.assertRaisesRegex(setup.SetupError, "offline"):
                setup.download_file("https://example.invalid/data", Path(temp_dir) / "data")
            self.assertEqual(list(Path(temp_dir).iterdir()), [])

    def test_all_experiment_manifests_download_and_preserve_existing_files(self):
        requests = []

        def copy_from_repository(url, destination):
            parts = [unquote(part) for part in urlsplit(url).path.split("/") if part]
            self.assertEqual(parts[:3], [setup.REPO_OWNER, setup.REPO_NAME, "test/branch"])
            source = ROOT.joinpath(*parts[3:])
            requests.append(source)
            Path(destination).parent.mkdir(parents=True, exist_ok=True)
            Path(destination).write_bytes(source.read_bytes())

        with tempfile.TemporaryDirectory() as temp_dir, \
                mock.patch.object(setup, "download_file", side_effect=copy_from_repository), \
                mock.patch.object(setup, "install_requirements") as install, \
                mock.patch.object(sys, "path", list(sys.path)), \
                mock.patch.dict(sys.modules):
            for experiment in sorted((ROOT / "experiments").iterdir()):
                if not experiment.is_dir():
                    continue
                with self.subTest(experiment=experiment.name):
                    with working_directory(temp_dir):
                        setup.setup_experiment(experiment.name, branch="test/branch")
                        for item in (ROOT / "common" / "files.txt").read_text(
                                encoding="utf-8").splitlines():
                            if item and not item.startswith("#"):
                                self.assertEqual((Path.cwd() / "_chm3915_common" / item).read_bytes(),
                                                 (ROOT / "common" / item).read_bytes())
                        sys.modules.pop("significant_figures", None)
                        sigfig = importlib.import_module("significant_figures")
                        self.assertEqual(Path(sigfig.__file__).resolve(),
                                         (Path.cwd() / "_chm3915_common" /
                                          "significant_figures.py").resolve())
                        self.assertEqual(str(sigfig.measured("2.50") * sigfig.measured("3.0")),
                                         "7.5")
                        for item in (experiment / "files.txt").read_text(encoding="utf-8").splitlines():
                            if item and not item.startswith("#"):
                                self.assertEqual(Path(item).read_bytes(), (experiment / item).read_bytes())
                        entries = [item for item in
                                   (experiment / "files.txt").read_text(encoding="utf-8").splitlines()
                                   if item and not item.startswith("#")]
                        if entries:
                            Path(entries[0]).write_bytes(b"student changes")
                        asset_requests = [path for path in requests if path.name not in {
                            "files.txt", "requirements.txt", "optional_requirements.txt"
                        }]
                        setup.setup_experiment(experiment.name, branch="test/branch")
                        self.assertEqual(asset_requests, [path for path in requests if path.name not in {
                            "files.txt", "requirements.txt", "optional_requirements.txt"
                        }])
                        if entries:
                            self.assertEqual(Path(entries[0]).read_bytes(), b"student changes")
            self.assertEqual(install.call_count, 4 * len(list((ROOT / "experiments").iterdir())))

    def test_common_manifest_rejects_path_traversal(self):
        def write_manifest(url, destination):
            Path(destination).write_text("../secret.py\n", encoding="utf-8")

        with tempfile.TemporaryDirectory() as temp_dir, working_directory(temp_dir), \
                mock.patch.object(setup, "download_file", side_effect=write_manifest):
            with self.assertRaises(setup.SetupError):
                setup.download_common_files("test/branch")

    def test_common_directory_cannot_escape_through_symlink(self):
        with tempfile.TemporaryDirectory() as temp_dir, tempfile.TemporaryDirectory() as outside:
            try:
                (Path(temp_dir) / "_chm3915_common").symlink_to(outside, target_is_directory=True)
            except OSError:
                self.skipTest("Creating symlinks is not permitted")
            with working_directory(temp_dir):
                with self.assertRaises(setup.SetupError):
                    setup.download_common_files()

    def test_rejects_symlink_escape(self):
        with tempfile.TemporaryDirectory() as temp_dir, tempfile.TemporaryDirectory() as outside:
            root = Path(temp_dir)
            try:
                (root / "link").symlink_to(outside, target_is_directory=True)
            except OSError:
                self.skipTest("Creating symlinks is not permitted")
            with working_directory(root), mock.patch.object(setup, "load_manifest",
                                                             return_value=["link/file"]):
                with self.assertRaises(setup.SetupError):
                    setup.download_experiment_files("Lab")


if __name__ == "__main__":
    unittest.main()
