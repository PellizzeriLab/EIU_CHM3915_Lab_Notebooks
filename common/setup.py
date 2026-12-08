"""Shared setup for CHM 3915 notebooks in Google Colab."""

import importlib
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tempfile
from urllib.error import HTTPError, URLError
from urllib.parse import quote
import urllib.request

REPO_OWNER = "PellizzeriLab"
REPO_NAME = "EIU_CHM3915_Lab_Notebooks"
DEFAULT_BRANCH = "notebook-review-shared-tools"


class SetupError(Exception):
    """A problem that prevents a laboratory from being set up safely."""


def github_raw_url(*parts, branch=DEFAULT_BRANCH):
    if not isinstance(branch, str) or not branch.strip():
        raise SetupError("The GitHub branch cannot be empty.")
    components = [REPO_OWNER, REPO_NAME, branch, *map(str, parts)]
    return "https://raw.githubusercontent.com/" + "/".join(
        quote(component, safe="") for component in components
    )


def validate_experiment_name(experiment):
    if (not isinstance(experiment, str) or not experiment.strip()
            or experiment in {".", ".."}
            or any(token in experiment for token in ('..', '/', '\\', ':', '*',
                                                      '?', '"', '<', '>', '|'))
            or any(ord(char) < 32 for char in experiment)):
        raise SetupError(f"Invalid experiment name: {experiment!r}")
    return experiment


def validate_manifest_entry(path):
    if (not isinstance(path, str) or not path or '\\' in path or ':' in path
            or any(ord(char) < 32 for char in path)):
        raise SetupError(f"Invalid path in files.txt: {path!r}")
    parsed = PurePosixPath(path)
    if parsed.is_absolute() or '..' in parsed.parts or not parsed.parts:
        raise SetupError(f"Invalid path in files.txt: {path!r}")
    return str(parsed)


def download_file(url, destination):
    """Download atomically so an interrupted download is never mistaken for a file."""
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as file:
            temporary = Path(file.name)
        urllib.request.urlretrieve(url, temporary)
        os.replace(temporary, destination)
    except HTTPError as exc:
        raise SetupError(f"Could not download {url}: HTTP {exc.code} ({exc.reason}). "
                         "Check that the file and branch exist on GitHub.") from exc
    except (URLError, OSError) as exc:
        raise SetupError(f"Could not download {url}: {exc}. "
                         "Check your connection and run the setup cell again.") from exc
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def package_installed(import_name):
    try:
        importlib.import_module(import_name)
        return True
    except ModuleNotFoundError as exc:
        if exc.name == import_name or import_name.startswith(f"{exc.name}."):
            return False
        raise SetupError(f"{import_name} is installed but its dependency "
                         f"{exc.name} is missing: {exc}") from exc
    except ImportError as exc:
        raise SetupError(f"Could not import {import_name}: {exc}") from exc


def install_requirements(filename, required=True):
    """Install missing distributions; an optional '# import=module' maps their import."""
    path = Path(filename)
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise SetupError(f"Could not read {path}: {exc}") from exc
    for line_number, line in enumerate(lines, 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        match = re.fullmatch(
            r"([A-Za-z0-9][A-Za-z0-9_.-]*)(?:\s+#\s*import=([A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*))?",
            line,
        )
        if not match:
            raise SetupError(f"Invalid requirement in {path}, line {line_number}: {line}")
        distribution = match.group(1)
        import_name = match.group(2) or distribution.replace("-", "_")
        try:
            if package_installed(import_name):
                print(f"Already installed: {distribution}")
                continue
            print(f"Installing: {distribution}")
            subprocess.run([sys.executable, "-m", "pip", "install", distribution], check=True)
            importlib.invalidate_caches()
            if not package_installed(import_name):
                raise SetupError(f"Installed {distribution}, but cannot import {import_name}.")
        except (subprocess.CalledProcessError, OSError, SetupError) as exc:
            message = f"Could not install or import {distribution}: {exc}"
            if required:
                raise SetupError(message) from exc
            print(f"WARNING: {message}")


def _load_manifest(parts, branch):
    with tempfile.TemporaryDirectory() as temp_dir:
        manifest = Path(temp_dir) / "files.txt"
        download_file(github_raw_url(*parts, "files.txt", branch=branch), manifest)
        try:
            lines = manifest.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeError) as exc:
            raise SetupError(f"Could not read files.txt for {'/'.join(parts)}: {exc}") from exc
    return [validate_manifest_entry(line.strip()) for line in lines
            if line.strip() and not line.strip().startswith("#")]


def load_manifest(experiment, branch=DEFAULT_BRANCH):
    validate_experiment_name(experiment)
    return _load_manifest(("experiments", experiment), branch)


def _download_files(parts, files, root, branch):
    for name in files:
        destination = root.joinpath(*PurePosixPath(name).parts)
        if not destination.resolve().is_relative_to(root):
            raise SetupError(f"File would escape the download directory: {name}")
        if destination.exists():
            if not destination.is_file():
                raise SetupError(f"Expected a file, but found a directory: {destination}")
            print(f"Already present: {name}")
            continue
        download_file(github_raw_url(*parts, *PurePosixPath(name).parts, branch=branch),
                      destination)
        print(f"Downloaded: {name}")


def download_experiment_files(experiment, branch=DEFAULT_BRANCH):
    _download_files(("experiments", experiment), load_manifest(experiment, branch),
                    Path.cwd().resolve(), branch)


def download_common_files(branch=DEFAULT_BRANCH):
    working_dir = Path.cwd().resolve()
    common_dir = working_dir / "_chm3915_common"
    if not common_dir.resolve().is_relative_to(working_dir):
        raise SetupError("The common scripts directory is outside the experiment directory.")
    _download_files(("common",), _load_manifest(("common",), branch), common_dir, branch)
    common_path = str(common_dir)
    if common_path in sys.path:
        sys.path.remove(common_path)
    sys.path.insert(0, common_path)
    importlib.invalidate_caches()


def setup_experiment(experiment, branch=DEFAULT_BRANCH):
    """Set up an isolated working directory and download this experiment's files."""
    validate_experiment_name(experiment)
    try:
        import google.colab
        in_colab = True
    except ModuleNotFoundError as exc:
        if exc.name not in {"google", "google.colab"}:
            raise
        in_colab = False

    if in_colab:
        working_dir = Path("/content/CHM3915") / experiment
    elif Path.cwd().name == experiment:
        working_dir = Path.cwd()
    else:
        working_dir = Path.cwd() / "CHM3915" / experiment
    working_dir.mkdir(parents=True, exist_ok=True)
    os.chdir(working_dir)
    print(f"Setting up {experiment} from branch {branch} in {working_dir}")
    download_experiment_files(experiment, branch)
    download_common_files(branch)
    with tempfile.TemporaryDirectory() as temp_dir:
        for name, required in (("requirements.txt", True), ("optional_requirements.txt", False)):
            destination = Path(temp_dir) / name
            download_file(github_raw_url("experiments", experiment, name, branch=branch), destination)
            install_requirements(destination, required=required)
    if in_colab:
        from google.colab import output
        output.enable_custom_widget_manager()
    print("Setup complete. Run the remaining cells and save your work.")
