
import pandas as pd
from pathlib import Path

root = Path(__file__).resolve().parent.parent
output_dir = root / "member2_outputs"

# ==========================================
# 1. CHECK ALL SEVEN OUTPUT FILES
# ==========================================

required_files = [
    "graduate_employment_by_field.csv",
    "estimated_salary_by_state.csv",
    "affordability_by_state.csv",
    "field_clusters.csv",
    "cluster_summary.csv",
    "career_recommendations.csv",
    "recommendation_sensitivity.csv"
]

print("=== OUTPUT FILE VALIDATION ===")

for filename in required_files:
    path = output_dir / filename

    if path.exists():
        file_data = pd.read_csv(path)
        print(f"PASS: {filename} ({len(file_data)} rows)")
    else:
        print(f"FAIL: Missing {filename}")

# ==========================================
# 2. VALIDATE RECOMMENDATION SCORES
# ==========================================

data = pd.read_csv(
    output_dir / "career_recommendations.csv"
)

print("\n=== RECOMMENDATION VALIDATION ===")

print("Total scenarios:", len(data))
print("Missing scores:", data["career_score"].isna().sum())

print(
    "Scores outside 0-100:",
    (~data["career_score"].between(0, 100)).sum()
)

print(
    "Duplicate scenario IDs:",
    data["scenario_id"].duplicated().sum()
)

# ==========================================
# 3. TOP FIVE RECOMMENDATIONS
# ==========================================

print("\nTop 5 recommendations:")
print(
    data.nlargest(5, "career_score")[
        [
            "field_name_en",
            "qualification",
            "state",
            "career_score"
        ]
    ].to_string(index=False)
)

# ==========================================
# 4. VALIDATE K-MEANS CLUSTERS
# ==========================================

clusters = pd.read_csv(
    output_dir / "field_clusters.csv"
)

print("\n=== K-MEANS VALIDATION ===")
print("Number of fields:", len(clusters))
print("Number of clusters:", clusters["cluster"].nunique())

print("\nValidation complete!")

