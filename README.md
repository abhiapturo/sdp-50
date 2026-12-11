# Automatic Derivation of Best-Fitting Parameters for Understanding Nanoparticle Morphology
University of Connecticut | Senior Design Project 2026-2027

## Overview
This project aims to automate the determination of physically meaningful molecular parameters from a small-angle X-ray scattering (SAXS) data. We are only focusing on vesicles.

Our proposed system combines a large language model (LLM) for literature-based constraint generation, a constraint validator, and a numerical fitting engine. The objective is to derive molecular properties that are consistent with experimental scattering measurements, approved physical constraints, and reference data supplied by Dr. Mu-Ping Nieh's research team.

## Proposed System Architecture

```mermaid
flowchart TD
    A[Scientific literature and sample information] --> B[LLM constraint generator]
    B --> C[Candidate constraint JSON]
    C --> D[Constraint validator]
    R[Researcher-approved rules and test cases] --> D
    D -->|Accepted| E[validated_constraints.json]
    D -->|Rejected or review required| F[Correction or scientific review]
    E --> G[SAXS fitting engine]
    H[Experimental SAXS data] --> G
    G --> I[Derived molecular parameters]
    I --> J[Baseline comparison]
    K[Independent research reference data] --> J
```

| Component | Function | Status
|---|---|---|
| LLM Constraint Generator | Extract relevant equations, assumptions, molecule properations, units, and sources from fed literature | In progress |
| Constraint validator | Check candidate constraints, compare against mathematical, physical, and model requirements | In progress |
| JSON interface | Transfer validated constraints and pass them onto the fitting engine | In progress |
| SAXS fitting engine | Fit vesicle parameters using SasModels and Bumps optimization | Implemented baseline |
| Geometry calculator | Calculate shell radii, volumes, areas, and geometric consistency | Implemented |
| Molecular property extraction | Derive target molecular properties from the fitting solution | Planned |
| Baseline evaluator | Compare derived properties against research reference data | Planned |