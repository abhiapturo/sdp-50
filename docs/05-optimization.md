# Numerical Optimization

## Purpose of the Fitting Stage

The purpose of numerical optimization in `five_shell_fit.py` is to find five-shell vesicle parameters that reproduce the measured small-angle X-ray scattering (SAXS) intensity as closely as possible. **SasModels** evaluates the theoretical intensity for a selected parameter set, while **Bumps** adjusts the independent parameters to reduce disagreement with the experimental measurements. The experimental file supplies scattering-vector values (`q`), intensities (`I(q)`), and intensity uncertainties (`dI`).

## Creating and Solving the Fit Problem

After loading the data and constructing the five-shell model, the script combines them into an experiment and a Bumps fitting problem:

```python
experiment = Experiment(data=data, model=model)
problem = FitProblem(experiment)
result = fit(problem, method="amoeba", steps=3000)
```

The `amoeba` method uses a Nelder–Mead simplex optimizer. It searches parameter space using evaluations of the fitting objective rather than analytical derivatives. The `steps=3000` setting configures the optimizer's step budget; it does not guarantee that the best possible solution has been found.

The script assigns permitted ranges to the independent variables. Examples include a core radius of **300–700 Å**, relative radius polydispersity of **0.20–0.30**, and scale of **0.03–0.06**. Separate bounds are also applied to background, shell thicknesses, and shell scattering length densities (SLDs). The two required thickness ties are enforced by Bumps, leaving **12 independent fit parameters**.

## Objective Function and Fit Quality

For independent measurements with Gaussian uncertainties, the usual weighted sum of squared residuals is:

$$
\chi^2 = \sum_{j=1}^{N}\left[\frac{I_{\mathrm{obs},j}-I_{\mathrm{model},j}}{\sigma_j}\right]^2
$$

Here, $\sigma_j$ is the uncertainty (`dI`) associated with measurement $j$. Bumps' `problem.chisq()` reports a normalized chi-square, which is commonly interpreted using the number of observations and fitted parameters. With **297 selected SAXS points** and **12 independent parameters**, the nominal degrees of freedom are **285**, assuming no additional fitted quantities.

After optimization, the code applies the solution and evaluates the fitted curve:

```python
problem.setp(result.x)
experiment.update()
fitted_I = np.asarray(experiment.theory())
chisq = problem.chisq()
```

## Results, Exports, and Limitations

A successful five-shell run produced a normalized chi-square of **12.7741**, compared with **14.3772** for the original three-shell baseline. The numerical decrease is encouraging, but the models have different numbers of free parameters, and a lower chi-square alone does not establish a better physical interpretation. A value substantially above one also indicates that the fit and reported measurement uncertainties deserve further examination.

The script saves a **PNG** showing observed and fitted scattering intensities and a **CSV** containing `q`, observed intensity, uncertainty, predicted intensity, and the standardized residual:

$$
r_j=\frac{I_{\mathrm{obs},j}-I_{\mathrm{model},j}}{\sigma_j}
$$

Current limitations include sensitivity to starting values and possible local minima. The fitted core radius (**306.294 Å**) also lies close to its lower bound (**300 Å**), which warrants sensitivity testing. At this stage, optimization enforces thickness symmetry but **does not yet include molecular volume, area, mass, hydration, or curvature constraints**.

## References

- [Bumps: FitProblem API](https://bumps.readthedocs.io/en/stable/api/fitproblem.html)
- [Bumps: Optimizer Selection](https://bumps.readthedocs.io/en/stable/guide/optimizer.html)
- [Bumps: Experiment and Normalized Chi-Square](https://bumps.readthedocs.io/en/stable/guide/experiment.html)
