# Automatic Derivation of Best-Fitting Parameters for Understanding Nanoparticle Morphology Documentation

The following documentation describes the SAXS fitting and geometry-validation subsystem of our senior design project titled: *Automatic Derivation of Best-Fitting Parameters for Understanding Nanoparticle Morphology*. The current research scope is vesicles.

The subsystem reads experimental small-angle X-ray scattering (SAXS) measurements, fits a five-shell spherical vesicle model using SasModels and Bumps, and checks the resulting shell geometry. It is a working fitting baseline; it **does not yet determine molecular properties or enforce full molecular conservation laws**.

## Documentation index

Read the sections in order for a walkthrough of the pipeline, or open the topic most relevant to your work.

| Section | Document | Contents |
|---|---|---|
| 1 | [System Overview and Architecture](01-system-overview.md) | Project goals, module responsibilities, and data flow |
| 2 | [Experimental SAXS Data Processing](02-data-processing.md) | `.dat` input, q-range selection, validation, and experimental data objects |
| 3 | [Five-Shell Vesicle Model](03-five-shell-model.md) | SasModels configuration, parameters, and proposed physical shell interpretation |
| 4 | [Thickness Symmetry Constraints](04-thickness-constraints.md) | Hard parameter ties, independent parameters, and verification |
| 5 | [Numerical Optimization](05-optimization.md) | Bumps/Amoeba fitting, bounds, goodness of fit, and exports |
| 6 | [Vesicle Geometry Calculator](06-vesicle-geometry.md) | Radii, surface areas, shell volumes, and geometric consistency checks |
| 7 | [Fitting Results and Current Limitations](07-results.md) | Three- versus five-shell comparison, verified numerical results, and outstanding work |

## Pipeline at a glance

```text
Experimental SAXS .dat file
          |
          v
five_shell_fit.py  ->  load and validate q, I(q), dI
          |
          v
SasModels core_multi_shell model (n = 5)
          |
          v
Bumps optimization (Amoeba)
          |
          +----> Fitted parameters, CSV, and PNG plot
          |
          v
vesicle.py  ->  shell radii, volumes, and areas
          |
          v
Thickness-symmetry and geometric-volume checks
```

The implemented thickness equalities are **t₁ = t₅** and **t₂ = t₄**; the center thickness **t₃** and all five shell scattering length densities (SLDs) remain independent. The team's proposed physical interpretation places hydration water in the **headgroup regions**, not the hydrocarbon-chain region. The exact shell-to-molecule assignments, particularly shell 3, require research-team confirmation before they can be enforced as molecular constraints.

## Current baseline

A completed five-shell fit of `DL_0_100_T20.0C_abs.dat` reported:

| Quantity | Result |
|---|---:|
| Core radius | 306.294 Å |
| Outer radius | 344.587 Å |
| Membrane thickness | 38.293 Å |
| Bumps normalized chi-square | 12.7741 |
| Thickness symmetry | Passed |
| Geometric volume accounting | Passed |

These checks demonstrate consistent geometry, **not** molecular volume, mass, area, hydration, or curvature conservation. See [Section 7](07-results.md) for the comparison and limitations.

## Where to find the implementation

The fitting workflow is implemented in `five_shell_fit.py`; shell geometry and validation are implemented in `vesicle.py`. The input file currently used is `DL_0_100_T20.0C_abs.dat`. The documentation files are intended to be placed together in the repository's `docs/` directory; the links above are relative to that directory.

For detailed behavior and assumptions, start with [Section 1](01-system-overview.md). For changes to the model or optimizer, update the relevant document alongside the code. The LLM-based literature-to-constraint generator is a separate team component and is not documented here.
