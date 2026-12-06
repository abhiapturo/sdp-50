# Thickness Symmetry Constraints

## Purpose

The five-shell vesicle model includes two hard thickness constraints specified by the research team. Shells 1 and 5 must have equal thickness, as must shells 2 and 4. Shell 3, at the center of the membrane, retains an independent thickness:

$$
t_1=t_5,\qquad t_2=t_4,\qquad t_3\text{ is independent}.
$$

These equalities reduce the number of free thickness parameters while preserving a symmetric *thickness profile* across the membrane. They do not require equal shell volumes or equal scattering length densities (SLDs). Outer shells have larger radii and therefore generally larger volumes even when their thicknesses match corresponding inner shells.

## Implementing Parameter Ties in Bumps

In `five_shell_fit.py`, the `build_model()` function initially supplies five shell thicknesses to SasModels. The following Bumps operations then tie the paired parameters:

```python
model.thickness5.equals(model.thickness1)
model.thickness4.equals(model.thickness2)
```

A parameter tie is different from merely assigning equal initial values. Starting with `thickness1=10` and `thickness5=10` would not, by itself, prevent an optimizer from changing those values independently. Using `.equals()` links them throughout optimization: when the independent thickness changes, its paired thickness follows.

Only the three independent thicknesses receive fitting ranges:

```python
model.thickness1.range(5.0, 15.0)
model.thickness2.range(3.0, 15.0)
model.thickness3.range(5.0, 30.0)
```

The model also fits four global parameters—`background`, `radius`, `radius_pd`, and `scale`—and five independent SLDs. Its **12 independent fit parameters** are therefore four global parameters, three thicknesses, and five SLDs. Importantly, `sld1` through `sld5` are **not tied** to one another. Thickness symmetry does not imply that the inner and outer leaflets have identical scattering contrast or molecular composition.

## Post-Fit Verification

After optimization, the script reads all five shell thicknesses, including the dependent ones, and passes them to `analyze_vesicle()` in `vesicle.py`. The geometry module checks whether the paired thicknesses agree within a small numerical tolerance. A failed check causes `five_shell_fit.py` to raise an error rather than silently accepting inconsistent geometry.

A completed fitting run returned:

| Shell | Fitted thickness (Å) |
|---|---:|
| 1 | 6.236598 |
| 2 | 6.498742 |
| 3 | 12.822624 |
| 4 | 6.498742 |
| 5 | 6.236598 |

The terminal report confirmed `Shell 1 = Shell 5: True`, `Shell 2 = Shell 4: True`, and `Overall symmetry: PASS`. The independent-parameter report listed only `thickness1`, `thickness2`, and `thickness3`, providing a second indication that the paired thicknesses were not optimized separately.

## Scope and Limitations

The enforced equalities are geometric constraints, not complete molecular conservation laws. They do not establish headgroup hydration, hydrocarbon volume conservation, area conservation, or equality between the numbers of lipids in the two leaflets. Those relationships require additional molecular information and research-team-approved physical assumptions before they can be incorporated into the optimizer.
