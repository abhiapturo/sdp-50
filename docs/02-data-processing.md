# Experimental SAXS Data Processing

## Purpose and Input Format

The data-processing stage of `five_shell_fit.py` prepares the research team's small-angle X-ray scattering (SAXS) measurements for fitting. The current input is `DL_0_100_T20.0C_abs.dat`, a whitespace-separated numerical file with three columns:

| Column | Variable | Meaning |
|---|---|---|
| 1 | `q` | Scattering-vector magnitude (Å⁻¹) |
| 2 | `I(q)` | Measured scattering intensity (in the dataset's intensity units) |
| 3 | `dI` | Measurement uncertainty associated with `I(q)` |

The program uses the uncertainty values during fitting rather than treating every measurement as equally precise. For this dataset, the original file contains **767 rows**; **297 points** fall within the selected fitting interval.

## Locating and Reading the Dataset

The script locates the file relative to its own directory, not the directory from which the terminal command is executed:

```python
HERE = Path(__file__).resolve().parent
DATA_FILE = HERE / "DL_0_100_T20.0C_abs.dat"
Q_MIN, Q_MAX = 0.005, 0.7
```

The `load_saxs_data(path)` function first checks whether the file exists. It then uses `np.loadtxt(path, ndmin=2)` to read the measurements into a two-dimensional NumPy array. Requiring at least three columns prevents the program from silently misinterpreting an incomplete dataset.

## Filtering and Validation

Only measurements with **0.005 ≤ q ≤ 0.7 Å⁻¹** are used in the present fitting configuration:

```python
selected = raw[(raw[:, 0] >= Q_MIN) &
               (raw[:, 0] <= Q_MAX), :3]
q, intensity, uncertainty = selected.T
```

The slice `:3` keeps the first three columns; `.T` transposes the selected array so its columns can be assigned to separate variables. The program rejects an empty selection, non-finite values within the selected measurements, nonpositive `q` values, and zero or negative intensity uncertainties. These checks produce descriptive errors before an invalid dataset reaches the optimizer.

The function does not require every measured intensity to be positive. Later, the plotting code separately excludes nonpositive measured or modeled intensities because a logarithmic vertical axis cannot display them.

## Passing Data to the Fitting Engine

The arrays returned from `load_saxs_data()` are converted into a SasModels-compatible object:

```python
data = Data1D(x=q, y=intensity, dy=uncertainty)
experiment = Experiment(data=data, model=model)
problem = FitProblem(experiment)
```

Here, `x` contains the scattering-vector values, `y` contains observed intensities, and `dy` contains their uncertainties. The `Experiment` links these data to the five-shell vesicle model. `FitProblem` then provides the interface for Bumps to compare theoretical predictions with the experimental measurements during optimization.

## Outputs and Current Limitations

After fitting, the script exports a CSV containing `q`, observed intensity, uncertainty, predicted intensity, and a standardized residual, defined as `(I_observed - I_fitted) / dI`. This enables inspection of where the theoretical curve disagrees with the measurements.

The current loader assumes a text file with numerical columns in the expected order and uses a fixed `q` range. It does not independently verify experimental calibration, uncertainty estimation, or whether the selected range is scientifically optimal. Those decisions remain with the research team and should be revisited when additional SAXS datasets are introduced.
