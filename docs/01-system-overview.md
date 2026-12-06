# System Overview and Architecture

## Purpose

The **Automatic Derivation of Best-Fitting Parameters for Understanding Nanoparticle Morphology** senior design project investigates how to estimate physically meaningful properties of **vesicles** from small-angle X-ray scattering (SAXS) measurements. The intended molecular outputs are area per lipid, hydrocarbon length, hydrocarbon volume, headgroup hydration, and molecular packing parameter. The broader objective set by [Dr. Mu-Ping Nieh](https://materials-science.institute.uconn.edu/person/mu-ping-nieh/)'s research team is to incorporate physical constraints into parameter fitting so that a numerically close match to the data is also physically plausible.

This document describes the current rendition of **five_shell_fit.py** and **vesicle.py**, not the completed molecular-property extraction system. Teammate Brendan Lynch is separately developing an LLM-based literature-to-constraint generator; integration of generated constraints into fitting remains future work.

## Current Architecture

The implementation consists of two principal Python modules:

| Module | Responsibility |
| --- | --- |
| `five_shell_fit.py` | Loads and validates SAXS data, configures the five-shell scattering model, runs numerical optimization, and exports results. |
| `vesicle.py` | Calculates shell boundaries, volumes, and surface areas from fitted geometry, then checks thickness symmetry and geometric volume accounting. |

The processing sequence is:

**SAXS `.dat` file → data validation → five-shell model → Bumps optimization → fitted parameters → vesicle geometry checks → terminal report, CSV, and PNG plot.**

The experimental file `DL_0_100_T20.0C_abs.dat` provides scattering-vector values (`q`), measured intensities (`I`), and intensity uncertainties (`dI`). The current program selects measurements between **0.005 and 0.7 Å⁻¹**; the provided dataset yields **297 points** in this interval.

## Five-Shell Model and Constraints

The fitter uses the `core_multi_shell` model from `sasmodels` to represent a water-filled spherical core surrounded by five concentric shells. The core and solvent scattering length densities are fixed to the research team's supplied water value. Shell thicknesses obey the confirmed hard constraints **t₁ = t₅** and **t₂ = t₄**, while **t₃** is independent. All five shell scattering length densities (SLDs) are fitted independently. Together with radius, radius polydispersity, scale, and background, the implementation has **12 independent fitting parameters**.

`bumps` searches for a fit using the Amoeba (Nelder–Mead) method. The resulting geometric values are passed to `vesicle.py`, which checks that the paired thicknesses match and that the sum of individual shell volumes equals the volume between the innermost and outermost boundaries.

## Current Results and Boundaries

In one successful five-shell run, the program reported a core radius of **306.294 Å**, membrane thickness of **38.293 Å**, and a Bumps normalized chi-square of **12.7741**. Both symmetry and geometric volume-accounting checks passed. These results provide a reproducible implementation baseline, **not** proof that all molecular conservation laws hold.

The present code does **not yet** enforce molecular mass, area, density, hydration, or spontaneous-curvature constraints, nor does it calculate all five requested molecular outputs. Future work will connect researcher-validated physical equations—and potentially reviewed LLM-generated constraints—to the fitting objective and assess physical consistency alongside SAXS agreement.