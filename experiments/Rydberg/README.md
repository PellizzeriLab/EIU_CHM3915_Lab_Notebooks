# Rydberg Experiment: Atomic Emission and Scientific Python

**CHM 3915 Physical Chemistry Laboratory | Eastern Illinois University | Spring 2027**

This two-week experiment introduces atomic emission spectroscopy, the hydrogen Balmer series, and a progressive approach to scientific programming in **Google Colab**. Students collect or examine authentic emission spectra, develop and test reusable Python functions, determine an experimental hydrogen Rydberg constant, and complete a guided introduction to electronic-structure calculations with **PySCF**.

> **Status:** Draft teaching materials. The spectrometer acquisition workflow, actual CSV column names, and Colab integration should be verified before distribution. Reference Balmer wavelengths are for learning and validation, not substitutes for measured spectra.

## Learning objectives

By the end of the experiment, students should be able to:

1. Relate atomic emission wavelengths to electronic energy differences.
2. Distinguish hydrogen Balmer features from the more complex sodium emission spectrum.
3. Use Colab, NumPy, pandas, Matplotlib, and SciPy for scientific analysis.
4. Write and validate reusable functions for unit conversions, model predictions, residuals, and R².
5. Import authentic spectral data and create consistently formatted, scientifically labeled figures.
6. Determine the hydrogen Rydberg constant from a linearized Balmer relationship and discuss measurement limitations.
7. Run guided PySCF calculations and distinguish total electronic energies from spectral transition energies.

## Two-week sequence

| Week | Activity | Main focus |
|---|---|---|
| **1: January 11–15** | Prelab: Atomic emission and first steps in Colab | Balmer transitions, spectrometer overview, variables and unit conversions |
| **1** | Lab: Atomic spectroscopy | Hydrogen and sodium spectra, NumPy, CSV imports, plots, `photon_energy()` |
| **2: January 18–22** | Asynchronous prelab: PySCF with water | HF/STO-3G and HF/6-31G, reusable Hartree conversion |
| **2** | Lab: Rydberg analysis and hydrogen | Balmer peaks, regression, residuals, R², guided hydrogen PySCF |

**Scheduling:** Monday, January 18 is a university holiday. Complete the Week 2 PySCF prelab before your assigned Tuesday or Thursday laboratory session.

## Student notebooks

Open the appropriate notebook individually in Google Colab and save an editable copy to your own Drive before working. Notebook files are expected to be located alongside this README in `experiments/Rydberg/`.

1. [Week 1 prelab: Atomic emission and Colab](W01_Prelab_Atomic_Emission_Colab_STUDENT.ipynb)
2. [Week 1 lab: Atomic spectroscopy](W01_Lab_Atomic_Spectroscopy_STUDENT.ipynb)
3. [Week 2 prelab: PySCF with water](W02_Prelab_PySCF_Water_STUDENT.ipynb)
4. [Week 2 lab: Rydberg and hydrogen](W02_Lab_Rydberg_Hydrogen_STUDENT.ipynb)

The notebooks contain cell-by-cell instructions and partially completed code. Run cells in order, write your own solutions where prompted, and keep your interpretation in the provided Markdown cells.

**Instructor solutions and answer keys are not part of the public student experiment directory.**

## Google Colab setup

1. Open the notebook from the repository in Colab (or upload the `.ipynb` file to Colab).
2. Save a personal copy before editing.
3. Run its setup/import cells. If the instructor provides the course-wide `styles.py` module, use it for consistent plotting; notebooks include a documented formatting fallback.
4. Upload your authentic CSV files into the current Colab session when prompted. Colab session files are temporary, so preserve your raw measurements and notebook in your own storage.
5. For Week 2, run the PySCF installation cell in the prelab. A new Colab runtime may require reinstalling PySCF for the hydrogen activity.

The repository's shared `setup.py` is intended to initialize individual experiments and common utilities. **Automatic notebook integration is still being finalized**; do not assume that simply opening a notebook downloads every required file.

### Experiment configuration

The following files support the existing manifest-based setup workflow:

| File | Role |
|---|---|
| `requirements.txt` | Core Python packages: `numpy`, `pandas`, `matplotlib`, `scipy` |
| `optional_requirements.txt` | No automatically installed optional packages; PySCF is installed in Week 2 as needed |
| `files.txt` | No preloaded experimental datasets; students supply authentic measurements |

## Experimental measurements

The instructor-operated spectrometer uses a discharge lamp, a **Newport CS260** monochromator, a **Hamamatsu R6355** photomultiplier, and a **BK Precision 2542B** oscilloscope as part of the acquisition system. The exact data-export workflow is subject to successful commissioning.

- **Hydrogen:** collect emission data over the relevant Balmer wavelengths; identify only lines supported by the observed spectrum.
- **Sodium:** collect a comparison spectrum and describe observed differences from hydrogen.
- **Data:** retain original wavelength and detector-signal measurements. Verify column names and units before plotting. Do not label a detector voltage as calibrated absolute optical intensity.
- **Contingency:** if the instrument is unavailable, the instructor may supply **authentic archived measurements**. Clearly identify their source. Do not fabricate data.

Approximate *reference* Balmer wavelengths (nm): Hα 656.3, Hβ 486.1, Hγ 434.0, Hδ 410.2. Detectability depends on scan range, spectral resolution, and signal quality.

Follow all instructor-approved discharge-lamp, electrical, and photomultiplier high-voltage safety instructions. Instrument control and high-voltage adjustment are instructor responsibilities.

## Scientific analysis

For the hydrogen Balmer series,

$$
\frac{1}{\lambda}=R_H\left(\frac14-\frac{1}{n^2}\right),\qquad n=3,4,5,\ldots
$$

In Week 2, students plot measured wavenumber in **m⁻¹** against the dimensionless term $1/4-1/n^2$. The slope estimates the hydrogen Rydberg constant. Discuss the intercept, residuals, regression uncertainty, calibration, and the limitations of a fit based on only a few observed lines.

The guided PySCF activity uses water to introduce a molecular calculation and a neutral hydrogen atom to connect computational chemistry with the experiment. A finite-basis Hartree–Fock ground-state calculation is **not** a direct prediction of Balmer excitation energies.

## Reusable Python toolkit

| Week | Student-developed function | Purpose |
|---|---|---|
| 1 | `photon_energy(wavelength_nm)` | Photon energy in eV |
| 2 | `hartree_to_kjmol(energy_hartree)` | Convert calculated electronic energies; written in prelab and reused in lab |
| 2 | `wavelength_to_wavenumber(wavelength_nm)` | Convert nm to m⁻¹ |
| 2 | `predict_linear(x, slope, intercept)` | Predict a fitted line |
| 2 | `calculate_residuals(y_observed, y_predicted)` | Quantify model discrepancies |
| 2 | `calculate_r_squared(y_observed, y_predicted)` | Evaluate ordinary least-squares goodness of fit |

Plotting appearance is standardized by the instructor-maintained course style. Students remain responsible for scientific choices, units, validation, and interpretation.

## Assessment and reporting

| Assignment | Points |
|---|---:|
| Week 1 prelab | 10 |
| Week 1 Colab laboratory notebook | 25 |
| Week 2 PySCF prelab | 10 |
| Week 2 Colab laboratory notebook | 30 |

Notebook grades are separate from the formal Rydberg report. The planned first report includes an **Abstract** and combined **Results and Discussion**, with appropriate title/author information, references, and supporting information. Follow the current course handout and instructor directions for submission details and deadlines.

## Troubleshooting

- **Colab cannot find a CSV:** upload the file to the current session, check its filename, and inspect the actual column headers.
- **`styles.py` is missing:** use the notebook's documented formatting fallback; do not change the scientific axis labels or units.
- **PySCF import fails:** run the Week 2 installation cell, then retry; record the exact error if it persists.
- **A function returns an unexpected value:** check nm-to-m conversion, the physical units, input validation, and known-answer assertions before analyzing measured data.
- **Instrument data are incomplete:** preserve the raw export, document limitations, and ask the instructor for an authentic archived dataset if needed.

## Repository and maintenance

Repository: `PellizzeriLab/EIU_CHM3915_Lab_Notebooks`  
Development branch: `notebook-review-shared-tools`  
Experiment directory: `experiments/Rydberg/`

This README describes the intended student workflow. Before release, verify the notebook links, `setup.py` integration, instrument CSV schema, and execution of the PySCF cells in a fresh Google Colab session.
