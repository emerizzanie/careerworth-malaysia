
import pandas as pd
from pathlib import Path

# Locate project root
project_root = Path(__file__).resolve().parent.parent

# Load dataset
matches = list(project_root.rglob("master_dataset.csv"))

if not matches:
    raise FileNotFoundError("master_dataset.csv not found")

df = pd.read_csv(matches[0])

# Select required columns
columns = [
    "scenario_id",
    "field_name_en",
    "qualification",
    "state",
    "field_employment_rate_pct",
    "field_mismatch_proxy_pct",
    "field_pct_in_skilled_jobs",
    "est_gross_salary_p50_rm",
    "est_take_home_rm",
    "pakw_1person_total_rm",
    "est_remaining_income_rm"
]

data = df[columns].copy()

# Remove rows missing essential values
data = data.dropna(subset=columns)

# Normalisation function
def normalize(series):
    minimum = series.min()
    maximum = series.max()

    if maximum == minimum:
        return pd.Series(0.5, index=series.index)

    return (series - minimum) / (maximum - minimum)

# Calculate component scores
data["employment_score"] = normalize(
    data["field_employment_rate_pct"]
)

data["affordability_score"] = normalize(
    data["est_remaining_income_rm"]
)

data["skilled_job_score"] = normalize(
    data["field_pct_in_skilled_jobs"]
)

data["mismatch_score"] = 1 - normalize(
    data["field_mismatch_proxy_pct"]
)

# Calculate weighted recommendation score
data["career_score"] = 100 * (
    0.30 * data["employment_score"]
    + 0.30 * data["affordability_score"]
    + 0.20 * data["skilled_job_score"]
    + 0.20 * data["mismatch_score"]
)

# Rank all scenarios
data = data.sort_values(
    "career_score",
    ascending=False
)

print("\nTOP 10 CAREER SCENARIOS")
print(
    data[
        [
            "field_name_en",
            "qualification",
            "state",
            "career_score",
            "est_gross_salary_p50_rm",
            "est_remaining_income_rm"
        ]
    ].head(10).round(2).to_string(index=False)
)

# Save output
output_dir = project_root / "member2_outputs"
output_dir.mkdir(parents=True, exist_ok=True)

data.to_csv(
    output_dir / "career_recommendations.csv",
    index=False
)

print("\nRecommendation results saved successfully!")
