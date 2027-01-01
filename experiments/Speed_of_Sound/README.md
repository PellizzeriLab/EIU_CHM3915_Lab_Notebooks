# Speed of Sound | CHM 3915

Week 3 introduces structured acoustic resonance measurements, validation, and preliminary plotting. Weeks 4 and 5 will add statistics, uncertainty, sound speed and heat capacity ratios.

## Colab setup
Run the first cell in each notebook. It loads `common/setup.py` from the `Development` branch with `LAB_NAME = "Speed_of_Sound"`. The folder name **must** be `experiments/Speed_of_Sound/` (case-sensitive). After promotion to production, change the branch default to `main`.

## Required CSV schema
`gas,run,mode,frequency_hz` (one resonance per row). Gas values: `air`, `argon`, `nitrogen`, `CO2`, `methane`; run and mode 1–5. The schema is a proposed teaching interface, **not verified against the instrument export**. Adapt the importer to the actual data format before student release. No sample measurements are fabricated.

## Grading
Prelab 10 points; laboratory 25 points. Instructor solutions and keys are not for the public repository.

## Validation before release
Check the CSV mapping, complete all student exercises in a fresh Colab runtime, and verify your existing setup script accepts this experiment identifier.

# Speed of Sound Weeks 4–5
Week 4: sample statistics, t intervals and propagation. Week 5: resonance regression, sound speed, gamma and scientific figures. Run the first cell on Development. Use real data with columns gas,run,mode,frequency_hz. Supply actual tube length, temperature and molar masses; do not fabricate measurements. Instructor solutions are private.