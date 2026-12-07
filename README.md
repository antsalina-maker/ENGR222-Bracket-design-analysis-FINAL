# ENGR 222 - Bracket Design Analysis and Selection

## Introduction
This project compares bracket alternatives made from steel, aluminum, and titanium. The Python program evaluates engineering safety, mass, and cost requirements and recommends the highest-ranked feasible design.

## Project Overview
The program reads `data/bracket_designs.csv`, validates the records, calculates stress and factor of safety, checks the design limits, and ranks feasible brackets using Safety per kg.

## Graphical Summary / Project Workflow
`bracket_designs.csv` → load and validate → remove duplicates / reject missing or invalid records → calculate stress, FoS, and Safety per kg → apply requirements → rank feasible designs → save tables and figures → recommend the top design.

## Methods
- Stress (MPa) = Force (N) / Area (mm²); 1 N/mm² = 1 MPa.
- Factor of Safety (FoS) = Yield Strength (MPa) / Stress (MPa).
- Safety per kg = FoS / Mass (kg).
- Feasible if FoS ≥ 2.0, Mass ≤ 4.0 kg, and Cost ≤ $60.
- pandas reads and organizes the CSV data; NumPy supports validation logic; Matplotlib creates the figures.
- `engineering.py` contains the analysis functions and `BracketDesign` class; `main.py` runs the workflow.

## Repository Structure
```text
ENGR222_Bracket_Project/
├── README.md
├── main.py
├── engineering.py
├── models.py
├── requirements.txt
├── data/
│   └── bracket_designs.csv
├── results/
│   ├── analyzed_designs.csv
│   ├── feasible_designs.csv
│   ├── rejected_records.csv
│   └── summary.txt
└── figures/
    ├── mass_vs_fos.png
    └── feasible_safety_per_kg.png
```

## How to Run
1. Install Python 3 and the packages listed in `requirements.txt`.
2. Open a terminal in the project folder.
3. Run `python main.py`.
4. Inspect the generated files in `results/` and `figures/`.

## Input Data and Validation
The supplied data include an exact duplicate, a negative applied force, a missing mass value, and blank rows. Exact duplicate rows are removed. Records with missing required fields or nonpositive physical values are rejected and saved separately in `results/rejected_records.csv`. The original CSV is preserved.

## Results
The program creates `analyzed_designs.csv`, `feasible_designs.csv`, `rejected_records.csv`, `summary.txt`, and two figures. The feasible table is ranked from highest to lowest Safety per kg.

## Recommendation / Discussion
For the supplied dataset, Design C (Aluminum) is the highest-ranked feasible alternative. It meets the factor-of-safety, mass, and cost limits and has the largest Safety per kg among feasible designs.

## Limitations and Future Improvement
This analysis uses the provided static load and simplified normal-stress equation. It does not evaluate fatigue, buckling, stress concentrations, connection details, manufacturing tolerances, or changing load conditions. A future version could include additional load cases and more detailed structural analysis.
