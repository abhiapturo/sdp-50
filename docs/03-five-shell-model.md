# Five-Shell Vesicle Model

## Purpose of the Model

The fitting system represents a vesicle as a spherical, water-filled core surrounded by five concentric shells. The implementation in `five_shell_fit.py` uses the `core_multi_shell` model from **SasModels**. Each shell has a thickness and a scattering length density (SLD), allowing the predicted small-angle X-ray scattering (SAXS) intensity to change with the membrane's radial structure. The five-shell representation follows the research team's requested model and provides more internal detail than the initial three-shell fit.

The SasModels shells are initially mathematical scattering regions, not automatically identified chemical compartments. The physical interpretation below is the proposed bilayer mapping based on the research team's feedback and must be confirmed for this specific sample.

## Model Construction

The `build_model()` function initializes the scattering model:

```python
model = Model(
    load_model("core_multi_shell"),
    scale=0.04, background=0.0005,
    radius=305.0, radius_pd=0.22, radius_pd_type="schulz",
    sld_core=9.41, sld_solvent=9.41, n=5,
    thickness1=10.0, thickness2=5.0, thickness3=9.0,
    thickness4=5.0, thickness5=10.0,
    sld1=11.0, sld2=10.2, sld3=8.1,
    sld4=10.1, sld5=11.1
)
```

`radius` specifies the water-core radius in ångströms (Å). `radius_pd` is the relative spread of core radii in a Schulz distribution, not the uncertainty in the fitted radius. The five thickness parameters determine the successive shell boundaries; `sld1` through `sld5` represent their scattering contrasts in units of 10⁻⁶ Å⁻². `scale` adjusts overall scattering intensity, and `background` adds a constant intensity contribution. The core and surrounding solvent SLDs are fixed to the research team's supplied water value of 9.41.

## Proposed Physical Interpretation of the Five Shells

For a conventional lipid bilayer, the hydrophilic headgroups contact water on both sides of the membrane, while the hydrophobic hydrocarbon chains occupy its interior. Under the proposed five-shell interpretation, the regions proceed from the water core outward as follows:

| Shell | Proposed molecular region | Treatment of water in the simplified physical model |
|---|---|---|
| 1 | Inner hydrophilic headgroups | Headgroup hydration may be present |
| 2 | Inner leaflet hydrocarbon chains | No hydration water assigned |
| 3 | Central hydrophobic region, possibly enriched in terminal methyl groups | No hydration water assigned |
| 4 | Outer leaflet hydrocarbon chains | No hydration water assigned |
| 5 | Outer hydrophilic headgroups | Headgroup hydration may be present |

This distinction addresses the research team's correction to an earlier volume-conservation illustration. A drawing that allows headgroup, hydrocarbon, and water in every shell is not an appropriate compartment assignment for this simplified bilayer model. Hydration water belongs in the headgroup regions, not in the hydrocarbon-chain compartments.

For example, if `φ` denotes a component's volume fraction within a shell, the proposed *physical* occupancy rules are:

- Headgroup shells (1 and 5): `φ_head,i + φ_water,i = 1`.
- Hydrophobic shells (2, 3, and 4): `φ_water,i ≈ 0`; in an idealized hydrocarbon-only assignment, `φ_hydrocarbon,i = 1`.

These are proposed molecular constraints, not equations currently enforced by `five_shell_fit.py`. The program does not fit headgroup, chain, or water fractions as separate variables. It also does not infer water content from shell SLD alone. Confirming the exact physical role of shell 3 and the allowable hydration assumptions is necessary before these relationships can be used in optimization.

## Parameters and Model Degrees of Freedom

The implemented shell-thickness constraints are **t₁ = t₅** and **t₂ = t₄**, while **t₃** remains independent. These equalities are enforced through Bumps parameter ties. All five SLD values remain independently fitted; equal thickness does not imply equal scattering density or equal shell volume.

The model therefore has **12 independent fitted parameters**: four global parameters (`radius`, `radius_pd`, `scale`, and `background`), three independent shell thicknesses, and five independent SLDs. Parameter ranges are bounded; for example, the core radius is restricted to 300–700 Å. The implementation of the ties is covered separately in `04-thickness-constraints.md`.

## Fitted Structure, Validation, and Limitations

One completed five-shell fitting run reported a core radius of **306.294 Å**, an outer radius of **344.587 Å**, and a total membrane thickness of **38.293 Å**. The fitted thicknesses from shell 1 through shell 5 were **6.237, 6.499, 12.823, 6.499, and 6.237 Å**. The reported Bumps normalized chi-square was **12.7741**. The fitted center-shell SLD was **7.601 × 10⁻⁶ Å⁻²**, lower than the other fitted shell SLDs; that observation is consistent with, but does not prove, a hydrophobic central assignment.

The fitted radius and thicknesses are passed to `vesicle.py` to calculate shell boundaries, volumes, and surface areas. Its successful symmetry and volume-accounting checks establish geometric consistency only. Molecular volume conservation, hydration, chemical composition, area conservation, density, and spontaneous-curvature constraints have not yet been enforced. Incorporating researcher-approved region assignments and molecular properties is a separate future development step.

## References

- [SasView — `core_multi_shell` model documentation](https://www.sasview.org/docs/user/models/core_multi_shell.html).
- [Implementation of a self-consistent slab model of bilayer structure in the SasView suite](https://pmc.ncbi.nlm.nih.gov/articles/PMC10644672/).
- [Refining Internal Bilayer Structure of Bicelles Resolved by Extended-q Small Angle X-Ray Scattering](https://pmc.ncbi.nlm.nih.gov/articles/PMC8784952/).
