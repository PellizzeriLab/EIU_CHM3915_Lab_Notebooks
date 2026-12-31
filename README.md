# CHM 3915 Physical Chemistry Laboratory

Open an experiment in Google Colab, save a copy to your Google Drive, and run
the setup cell before the remaining cells. Complete the exercises and submit
your report as directed by your instructor. Colab requires a Google account.

Notebooks are grouped by topic and do not imply a required course sequence.

## Available experiments

| Experiment | Notebook |
|---|---|
| Introduction to programming | [Python exercises](https://colab.research.google.com/github/PellizzeriLab/EIU_CHM3915_Lab_Notebooks/blob/notebook-review-shared-tools/experiments/Intro_to_programming/CHM%203915%20Intro%20to%20Python.ipynb) · [Plotting](https://colab.research.google.com/github/PellizzeriLab/EIU_CHM3915_Lab_Notebooks/blob/notebook-review-shared-tools/experiments/Intro_to_programming/CHM%203915%20Plotting%20in%20Python.ipynb) |
| Bomb calorimetry | [Prelab](https://colab.research.google.com/github/PellizzeriLab/EIU_CHM3915_Lab_Notebooks/blob/notebook-review-shared-tools/experiments/Bomb_Calorimetry/Bomb_Calorimetry_Prelab.ipynb) · [Thermogram analysis](https://colab.research.google.com/github/PellizzeriLab/EIU_CHM3915_Lab_Notebooks/blob/notebook-review-shared-tools/experiments/Bomb_Calorimetry/Thermogram%20Analysis.ipynb) |
| NO2 dimerization | [Notebook](https://colab.research.google.com/github/PellizzeriLab/EIU_CHM3915_Lab_Notebooks/blob/notebook-review-shared-tools/experiments/NO2_Dimerization/NO2_Dimerization.ipynb) |
| Phase diagram | [Prelab](https://colab.research.google.com/github/PellizzeriLab/EIU_CHM3915_Lab_Notebooks/blob/notebook-review-shared-tools/experiments/Phase_Diagram/Phase_Diagram_Prelab.ipynb) · [RI predictor](https://colab.research.google.com/github/PellizzeriLab/EIU_CHM3915_Lab_Notebooks/blob/notebook-review-shared-tools/experiments/Phase_Diagram/RI-Fitting.ipynb) |
| Phenolphthalein kinetics | [Prelab](https://colab.research.google.com/github/PellizzeriLab/EIU_CHM3915_Lab_Notebooks/blob/notebook-review-shared-tools/experiments/Phenolphthalein_Kinetics/Phenolphthalien_Prelab.ipynb) |
| Polymer viscosity | [Prelab](https://colab.research.google.com/github/PellizzeriLab/EIU_CHM3915_Lab_Notebooks/blob/notebook-review-shared-tools/experiments/Polymer_Viscosity/Polymer_Viscosity_Prelab.ipynb) · [Polymer walks](https://colab.research.google.com/github/PellizzeriLab/EIU_CHM3915_Lab_Notebooks/blob/notebook-review-shared-tools/experiments/Polymer_Viscosity/Polymer_Viscosity.ipynb) |
| Speed of sound | [Prelab](https://colab.research.google.com/github/PellizzeriLab/EIU_CHM3915_Lab_Notebooks/blob/notebook-review-shared-tools/experiments/Speed_of_Sound/Speed_of_Sound_Prelab.ipynb) |

The thermogram analysis requires
your own measurement CSV; the notebook prompts you to upload it. Some notebooks
contain exercises or questions that require student input. Colab runtime files
are temporary: download generated files and save your notebook to Drive.

## Shared tools

After running setup, every notebook can import the significant-figures tool:

```python
from significant_figures import measured

result = measured("2.50") * measured("3.0")
print(result)
```

Instructors can make additional shared scripts available by listing their
paths relative to `common/` in `common/files.txt` and publishing both the
manifest and scripts. Shared scripts are downloaded for each experiment.
The shared `fitting`, `plotting`, `styles`, and `uncertainty` modules provide
course-wide fitting, visualization, formatting, and uncertainty helpers.

## Adding an experiment

1. Create `experiments/New_Experiment/` and copy
   `templates/Notebook_Template.ipynb` into it as `New_Experiment.ipynb`.
2. Set `LAB_NAME` in the setup cell to `New_Experiment`.
3. Add supporting files and list their **case-sensitive** relative paths, one
   per line, in `files.txt`. Leave a comment if no files are needed.
4. Create `requirements.txt` and `optional_requirements.txt`; list one pip
   distribution name per line, or leave a comment when there are none. If its
   import name differs, use `scikit-learn # import=sklearn`. Required package
   failures stop setup; optional failures produce a warning.
5. Add an experiment README and a Colab link above. Publish the notebook, shared
   setup, manifests, requirements, and assets to GitHub before using the links.

Setup downloads the manifest and requirements for the selected experiment,
then downloads only listed assets into its isolated runtime directory. Existing
files are retained, including shared scripts, so delete a runtime file if you
need a fresh copy. Restart the runtime after changing a previously imported
script or switching branches. For
testing a published branch, set the `CHM3915_BRANCH` environment variable
before running the setup cell; both the setup utility and assets use that
branch. These Colab links and setup cells use
`notebook-review-shared-tools` while the branch is under review.

The existing `environment.yml` is retained for local/Binder testing during the
transition. The Colab workflow does not use it.

## License

See [LICENSE](LICENSE).
