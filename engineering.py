"""Engineering calculations, data cleaning, feasibility checks, and plots."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

REQUIRED_COLUMNS = [
    "Design", "Material", "Area_mm2", "Mass_kg",
    "Force_N", "Yield_MPa", "Cost_USD"
]

class BracketDesign:
    """Represents one bracket design and its engineering properties."""
    def __init__(self, design, material, area_mm2, mass_kg,
                 force_n, yield_mpa, cost_usd):
        self.design = design
        self.material = material
        self.area_mm2 = area_mm2
        self.mass_kg = mass_kg
        self.force_n = force_n
        self.yield_mpa = yield_mpa
        self.cost_usd = cost_usd

    def calculate_stress(self):
        """Return normal stress in MPa (N/mm^2 equals MPa)."""
        return self.force_n / self.area_mm2

    def calculate_factor_of_safety(self):
        """Return yield strength divided by normal stress."""
        stress = self.calculate_stress()
        return self.yield_mpa / stress

def load_and_clean_data(csv_path):
    """Load CSV, verify columns, remove duplicates, and reject bad records."""
    df = pd.read_csv(csv_path)
    missing_columns = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    original_count = len(df)
    df = df.drop_duplicates().copy()
    duplicate_count = original_count - len(df)

    numeric_cols = ["Area_mm2", "Mass_kg", "Force_N", "Yield_MPa", "Cost_USD"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    required_values_present = df[REQUIRED_COLUMNS].notna().all(axis=1)
    positive_values = (
        (df["Area_mm2"] > 0) &
        (df["Mass_kg"] > 0) &
        (df["Force_N"] > 0) &
        (df["Yield_MPa"] > 0) &
        (df["Cost_USD"] > 0)
    )
    valid_mask = required_values_present & positive_values
    rejected = df.loc[~valid_mask].copy()
    rejected["Rejection_Reason"] = np.where(
        ~required_values_present.loc[~valid_mask],
        "Missing required value",
        "Physically invalid value (required values must be positive)"
    )
    cleaned = df.loc[valid_mask].copy()
    return cleaned, rejected, {
        "original_rows": original_count,
        "duplicates_removed": duplicate_count,
        "rejected_rows": len(rejected),
        "cleaned_rows": len(cleaned)
    }

def calculate_metrics(df):
    """Calculate stress, factor of safety, safety-per-kg, and feasibility."""
    result = df.copy()
    result["Stress_MPa"] = result["Force_N"] / result["Area_mm2"]
    result["FoS"] = result["Yield_MPa"] / result["Stress_MPa"]
    result["Safety_per_kg"] = result["FoS"] / result["Mass_kg"]
    result["Feasible"] = (
        (result["FoS"] >= 2.0) &
        (result["Mass_kg"] <= 4.0) &
        (result["Cost_USD"] <= 60.0)
    )
    return result

def rank_feasible_designs(analyzed):
    """Return feasible designs ranked by safety-per-kg, highest first."""
    feasible = analyzed.loc[analyzed["Feasible"]].copy()
    return feasible.sort_values("Safety_per_kg", ascending=False).reset_index(drop=True)

def create_figures(analyzed, feasible, figure_dir):
    """Create the two figures required by the assignment."""
    figure_dir = Path(figure_dir)
    figure_dir.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(analyzed["Mass_kg"], analyzed["FoS"])
    for _, row in analyzed.iterrows():
        ax.annotate(row["Design"], (row["Mass_kg"], row["FoS"]),
                    xytext=(5, 5), textcoords="offset points")
    ax.axhline(2.0, linestyle="--", label="Minimum FoS = 2.0")
    ax.axvline(4.0, linestyle=":", label="Maximum mass = 4.0 kg")
    ax.set_xlabel("Mass (kg)")
    ax.set_ylabel("Factor of Safety")
    ax.set_title("Bracket Mass vs Factor of Safety")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(figure_dir / "mass_vs_fos.png", dpi=200)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5))
    if not feasible.empty:
        ax.bar(feasible["Design"], feasible["Safety_per_kg"])
    ax.set_xlabel("Feasible bracket design")
    ax.set_ylabel("Safety per kg (FoS/kg)")
    ax.set_title("Feasible Designs Ranked by Safety per kg")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(figure_dir / "feasible_safety_per_kg.png", dpi=200)
    plt.close(fig)

def write_summary(analyzed, feasible, cleaning_stats, output_path):
    """Write a concise engineering summary."""
    lines = [
        "ENGR 222 - Bracket Design Analysis and Selection",
        "",
        f"Original data rows: {cleaning_stats['original_rows']}",
        f"Exact duplicates removed: {cleaning_stats['duplicates_removed']}",
        f"Rejected rows: {cleaning_stats['rejected_rows']}",
        f"Valid analyzed designs: {cleaning_stats['cleaned_rows']}",
        f"Feasible designs: {len(feasible)}",
        "",
        "Requirements: FoS >= 2.0; mass <= 4.0 kg; cost <= $60.",
        "Ranking: Safety_per_kg = FoS / Mass_kg.",
        ""
    ]
    if feasible.empty:
        lines.append("No design satisfies all requirements.")
    else:
        winner = feasible.iloc[0]
        lines += [
            f"Recommended design: {winner['Design']} ({winner['Material']})",
            f"FoS: {winner['FoS']:.3f}",
            f"Mass: {winner['Mass_kg']:.2f} kg",
            f"Cost: ${winner['Cost_USD']:.2f}",
            f"Safety per kg: {winner['Safety_per_kg']:.4f}",
            "Reason: It is feasible and has the highest Safety_per_kg among feasible designs."
        ]
    Path(output_path).write_text("\\n".join(lines), encoding="utf-8")
