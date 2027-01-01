# CHM 3915 Physical Chemistry Laboratory

**Eastern Illinois University | Spring 2027 | Google Colab notebooks**

This repository contains student-facing notebooks and shared Python tools for physical chemistry laboratory. Students progressively learn to organize experimental measurements, validate scientific calculations, analyze uncertainty, fit physical models, and produce consistent scientific figures.

> **Repository status:** The `Development` branch is for testing and course preparation. Only use a notebook after your instructor assigns it. The `main` branch is intended for tested, student-ready materials. Earlier materials are retained in an archive branch.

## Getting started

1. Select your assigned notebook in the table below and open it in **Google Colab** (Google account required).
2. Save a copy to your Google Drive: **File → Save a copy in Drive**.
3. Run the first cell, **CHM 3915 Laboratory Setup**, before the other cells. It downloads the shared setup script and required experiment files.
4. Follow the notebook instructions and upload **your own measured data** when prompted. Do not substitute example or reference values for experimental observations.
5. Save the completed notebook and download any generated figures or output files. Colab runtime storage is temporary.

## Student notebooks: current development sequence

The links below target the case-sensitive `Development` branch. They will work **after the corresponding files are committed to the paths shown**. When the materials are released on `main`, links and notebook setup defaults should be changed together.

| Week | Experiment | Prelab | Laboratory |
|---|---|---|---|
| 1 | Rydberg: atomic emission and Python fundamentals | [Week 1 prelab](https://colab.research.google.com/github/PellizzeriLab/EIU_CHM3915_Lab_Notebooks/blob/Development/experiments/Rydberg/W01_Prelab_Atomic_Emission_Colab_STUDENT.ipynb) | [Week 1 lab](https://colab.research.google.com/github/PellizzeriLab/EIU_CHM3915_Lab_Notebooks/blob/Development/experiments/Rydberg/W01_Lab_Atomic_Spectroscopy_STUDENT.ipynb) |
| 2 | Rydberg: PySCF introduction and hydrogen analysis | [Week 2 PySCF prelab](https://colab.research.google.com/github/PellizzeriLab/EIU_CHM3915_Lab_Notebooks/blob/Development/experiments/Rydberg/W02_Prelab_PySCF_Water_STUDENT.ipynb) | [Week 2 lab](https://colab.research.google.com/github/PellizzeriLab/EIU_CHM3915_Lab_Notebooks/blob/Development/experiments/Rydberg/W02_Lab_Rydberg_Hydrogen_STUDENT.ipynb) |
| 3 | Speed of sound: data organization and validation | [Week 3 prelab](https://colab.research.google.com/github/PellizzeriLab/EIU_CHM3915_Lab_Notebooks/blob/Development/experiments/Speed_of_Sound/W03_Prelab_Speed_of_Sound_STUDENT.ipynb) | [Week 3 lab](https://colab.research.google.com/github/PellizzeriLab/EIU_CHM3915_Lab_Notebooks/blob/Development/experiments/Speed_of_Sound/W03_Lab_Speed_of_Sound_Data_STUDENT.ipynb) |
| 4 | Speed of sound: statistics and uncertainty | [Week 4 prelab](https://colab.research.google.com/github/PellizzeriLab/EIU_CHM3915_Lab_Notebooks/blob/Development/experiments/Speed_of_Sound/W04_Prelab_Statistics_Uncertainty_STUDENT.ipynb) | [Week 4 lab](https://colab.research.google.com/github/PellizzeriLab/EIU_CHM3915_Lab_Notebooks/blob/Development/experiments/Speed_of_Sound/W04_Lab_Statistics_Uncertainty_STUDENT.ipynb) |
| 5 | Speed of sound: regression and thermodynamics | [Week 5 prelab](https://colab.research.google.com/github/PellizzeriLab/EIU_CHM3915_Lab_Notebooks/blob/Development/experiments/Speed_of_Sound/W05_Prelab_Regression_Thermodynamics_STUDENT.ipynb) | [Week 5 lab](https://colab.research.google.com/github/PellizzeriLab/EIU_CHM3915_Lab_Notebooks/blob/Development/experiments/Speed_of_Sound/W05_Lab_Regression_Thermodynamics_STUDENT.ipynb) |

### Experiment folders

- [`experiments/Rydberg/`](experiments/Rydberg/): Weeks 1–2, atomic spectroscopy, Rydberg analysis, and introductory PySCF.
- [`experiments/Speed_of_Sound/`](experiments/Speed_of_Sound/): Weeks 3–5, measurement validation, statistics, uncertainty, regression, sound speed, and heat-capacity ratios.

Only current student notebooks belong in the public course index. Instructor solutions and answer keys should be stored **outside this public repository**.

## Shared scientific Python tools

The `common/` folder contains the course setup and reusable analysis modules:

| File | Purpose |
|---|---|
| `setup.py` | Initialize an experiment in Colab and download required files |
| `styles.py` | Consistent figure formatting |
| `plotting.py` | Scientific plotting helpers |
| `fitting.py` | Regression and calibration tools |
| `uncertainty.py` | Uncertainty calculations |
| `significant_figures.py` | Significant-figure utilities |
| `files.txt` | Manifest of shared files to download |

Students write selected scientific functions in their notebooks while using instructor-provided setup and formatting infrastructure. The shared scripts are not necessarily replacements for student exercises.

## Repository organization

```text
common/
    setup.py
    files.txt
    styles.py
    plotting.py
    fitting.py
    uncertainty.py
    significant_figures.py
experiments/
    Rydberg/
        README.md
        files.txt
        requirements.txt
        optional_requirements.txt
        W01_..._STUDENT.ipynb
        W02_..._STUDENT.ipynb
    Speed_of_Sound/
        README.md
        files.txt
        requirements.txt
        optional_requirements.txt
        W03_..._STUDENT.ipynb
        W04_..._STUDENT.ipynb
        W05_..._STUDENT.ipynb
```

Folder names and `LAB_NAME` values are **case-sensitive**. The Rydberg notebooks use `LAB_NAME = "Rydberg"`; the Speed of Sound notebooks use `LAB_NAME = "Speed_of_Sound"`.

## For maintainers: adding or updating an experiment

1. Create `experiments/Experiment_Name/` and use the same identifier in the notebook's `LAB_NAME` setup variable.
2. Add student notebooks using `W##_Prelab_Topic_STUDENT.ipynb` and `W##_Lab_Topic_STUDENT.ipynb`.
3. Provide an experiment `README.md`, `files.txt`, `requirements.txt`, and `optional_requirements.txt`. List one required pip distribution per line in `requirements.txt`; optional packages go in `optional_requirements.txt`. List supporting assets relative to the experiment directory in `files.txt`, or leave a comment if none are needed.
4. Add shared scripts to `common/` and include their relative paths in `common/files.txt` when the setup should download them.
5. Test in a **fresh Colab runtime** from `Development`, including dependencies, file imports, rerunning setup, and actual data loading. Existing downloaded files may be retained; restart the runtime when changing imported scripts or switching branches.
6. Merge tested materials into `main` and update setup-cell defaults and public links to `main` when releasing to students. Do not publish answer keys.

The notebook setup reads `CHM3915_BRANCH` when set; otherwise current development notebooks default to `Development`. If using a different branch, set the environment variable **before** running the first cell. `environment.yml`, if retained, supports local/Conda or Binder workflows and is not used by Colab.

## License

See [LICENSE](LICENSE).
