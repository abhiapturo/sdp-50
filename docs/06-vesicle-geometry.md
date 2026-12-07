# Vesicle Geometry Calculator

## Purpose and Integration

The `vesicle.py` module provides geometric calculations and validation for the five-shell vesicle model. While `five_shell_fit.py` uses SasModels and Bumps to determine fitted scattering parameters, `vesicle.py` converts the fitted core radius and shell thicknesses into physically interpretable geometric quantities. The decision to separate these calculations from the optimization itself comes from the belief that it would make the geometry easier to inspect, test, and reuse when additional molecular constraints are introduced.

After a fit, `five_shell_fit.py` constructs a list of the five shell thicknesses and calls `analyze_vesicle(model.radius.value, thicknesses)`. The geometry module reports shell boundaries, volumes, surface areas, and validation results.

## Computing Shell Boundaries

The vesicle is represented by a water-filled core with radius $R_0$ and five concentric shells. The outer radius of each shell is obtained by adding its thickness to the previous boundary:

$$
R_i = R_{i-1} + t_i, \qquad i=1,\ldots,5
$$

The `calculate_radii()` function uses cumulative addition to return six radii: the core boundary and the outer boundary of each shell. Consequently, the total membrane thickness is $R_5-R_0$, and the overall outer radius is $R_5$.

## Shell Volumes and Surface Areas

The `sphere_volume()` and `shell_volume()` functions calculate the volume enclosed between consecutive radii:

$$
V_i = \frac{4\pi}{3}\left(R_i^3-R_{i-1}^3\right).
$$

`calculate_shell_volumes()` applies this equation to all five shells. Surface areas are calculated using $A(R)=4\pi R^2$. The `calculate_shell_areas()` function returns both the inner and outer surface area of each shell; neighboring shells share the same boundary area.

A successful five-shell run produced the following geometric summary:

| Measurement | Computed result |
|---|---:|
| Core radius | 306.294 Å |
| Outer radius | 344.587 Å |
| Membrane thickness | 38.293 Å |
| Sum of shell volumes | 51,024,226.790 Å³ |

Even when two shells have equal thickness, they need not have equal volume. For example, the fitted thicknesses of shells 1 and 5 are both approximately **6.237 Å**, but their volumes are approximately **7.50 million Å³** and **9.14 million Å³**, respectively. The outer shell occupies a larger spherical radius and therefore encloses more volume.

## Geometry Validation

`validate_symmetry()` checks the research team's required thickness ties, $t_1=t_5$ and $t_2=t_4$, using a floating-point tolerance. `validate_volume()` compares the sum of the five calculated shell volumes against the total volume between the core radius and outer membrane radius:

$$
\sum_{i=1}^{5}V_i = \frac{4\pi}{3}\left(R_5^3-R_0^3\right).
$$

The `analyze_vesicle()` function also checks that the core radius and all five thicknesses are positive and finite before reporting the geometry. For the recorded fit, the terminal output showed **Overall symmetry: PASS**, **Volume accounting: PASS**, and **Overall geometry validation: PASS**. The fitting script raises an error if its post-fit symmetry or volume-accounting checks fail.

## Scope and Limitations

The volume check is a **geometric identity**: it confirms that the computed shell volumes consistently partition the modeled spherical membrane. It does **not** establish molecular volume conservation or show that headgroups, hydrocarbon chains, and water occupy the appropriate regions. In the proposed physical interpretation, hydration water is associated with the hydrophilic headgroup shells rather than the hydrophobic chain region, but `vesicle.py` currently does not calculate those composition fractions.

Future constraint modules can reuse the radii, volumes, and surface areas calculated here while separately checking research-team-approved equations for molecular occupancy, leaflet area, and other physical properties.
