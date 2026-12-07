"""Run the ENGR 222 bracket design analysis from this file."""
from pathlib import Path
import sys
import pandas as pd
from engineering import (
    load_and_clean_data, calculate_metrics, rank_feasible_designs,
    create_figures, write_summary
)

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "bracket_designs.csv"
RESULTS_DIR = BASE_DIR / "results"
FIGURES_DIR = BASE_DIR / "figures"

def main():
    RESULTS_DIR.mkdir(exist_ok=True)
    try:
        cleaned, rejected, stats = load_and_clean_data(DATA_FILE)
        analyzed = calculate_metrics(cleaned)
        feasible = rank_feasible_designs(analyzed)

        analyzed.to_csv(RESULTS_DIR / "analyzed_designs.csv", index=False)
        feasible.to_csv(RESULTS_DIR / "feasible_designs.csv", index=False)
        rejected.to_csv(RESULTS_DIR / "rejected_records.csv", index=False)
        write_summary(analyzed, feasible, stats, RESULTS_DIR / "summary.txt")
        create_figures(analyzed, feasible, FIGURES_DIR)

        print("Bracket analysis completed successfully.")
        print(f"Rows: {stats['original_rows']} | Duplicates removed: {stats['duplicates_removed']}")
        print(f"Rejected: {stats['rejected_rows']} | Valid: {stats['cleaned_rows']}")
        print("\\nFeasible designs (best first):")
        if feasible.empty:
            print("No feasible designs found.")
        else:
            print(feasible[["Design", "Material", "FoS", "Mass_kg",
                            "Cost_USD", "Safety_per_kg"]].to_string(index=False))
            print(f"\\nRecommended design: {feasible.iloc[0]['Design']}")
        print(f"\\nResults saved in: {RESULTS_DIR}")
        print(f"Figures saved in: {FIGURES_DIR}")
    except (FileNotFoundError, pd.errors.EmptyDataError, ValueError) as error:
        print(f"Input or validation error: {error}")
        sys.exit(1)
    except Exception as error:
        print(f"Unexpected error during analysis: {error}")
        raise

if __name__ == "__main__":
    main()
