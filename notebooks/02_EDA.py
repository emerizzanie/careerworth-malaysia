
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from IPython.display import display

# Find the master dataset in the repository
project_root = Path.cwd().parent
matches = list(project_root.rglob("master_dataset.csv"))

if not matches:
    raise FileNotFoundError(
        "master_dataset.csv not found. Check the repository files."
    )

data_path = matches[0]
df = pd.read_csv(data_path)

print("Dataset:", data_path)
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

display(df.head())


print("Dataset information:")
df.info()

print("\nMissing values:")
display(
    df.isnull().sum()
      .sort_values(ascending=False)
      .head(15)
)

print("\nDuplicate scenario IDs:")
print(df["scenario_id"].duplicated().sum())

print("\nFields of study:")
print(df["field_name_en"].unique())

print("\nStates:")
print(df["state"].unique())



# One employment-rate value per field
employment = (
    df.groupby("field_name_en", as_index=False)
      .agg(
          employment_rate=(
              "field_employment_rate_pct", "median"
          ),
          mismatch_proxy=(
              "field_mismatch_proxy_pct", "median"
          )
      )
      .sort_values("employment_rate", ascending=False)
)

display(employment.round(2))

# Improved employment rate chart
plt.figure(figsize=(12, 7))

bars = plt.barh(
    employment["field_name_en"],
    employment["employment_rate"]
)

plt.xlabel("Graduate Employment Rate (%)")
plt.ylabel("Field of Study")
plt.title("Graduate Employment Rate by Field of Study")
plt.xlim(0, 105)
plt.gca().invert_yaxis()

for bar in bars:
    width = bar.get_width()
    plt.text(
        width + 0.5,
        bar.get_y() + bar.get_height() / 2,
        f"{width:.1f}%",
        va="center"
    )

plt.tight_layout()

output_dir = project_root / "member2_outputs"
output_dir.mkdir(exist_ok=True)

plt.savefig(
    output_dir / "employment_rate_by_field.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("Employment chart saved successfully!")


# Calculate median estimated salary by state
salary_by_state = (
    df.groupby("state", as_index=False)
      .agg(
          estimated_salary_rm=(
              "est_gross_salary_p50_rm", "median"
          )
      )
      .sort_values(
          "estimated_salary_rm",
          ascending=False
      )
)

display(salary_by_state.round(2))

# Plot salary by state
plt.figure(figsize=(12, 7))

bars = plt.barh(
    salary_by_state["state"],
    salary_by_state["estimated_salary_rm"]
)

plt.xlabel("Estimated Monthly Gross Salary (RM)")
plt.ylabel("State")
plt.title("Estimated Fresh Graduate Salary by State")
plt.gca().invert_yaxis()

plt.tight_layout()
plt.show()


# Save salary analysis results
output_dir = project_root / "member2_outputs"
output_dir.mkdir(parents=True, exist_ok=True)

salary_by_state.to_csv(
    output_dir / "estimated_salary_by_state.csv",
    index=False
)

plt.figure(figsize=(12, 8))

bars = plt.barh(
    salary_by_state["state"],
    salary_by_state["estimated_salary_rm"]
)

plt.xlabel("Estimated Monthly Gross Salary (RM)")
plt.ylabel("State")
plt.title("Estimated Fresh Graduate Salary by State")
plt.gca().invert_yaxis()

max_salary = salary_by_state["estimated_salary_rm"].max()
plt.xlim(0, max_salary * 1.18)

for bar in bars:
    width = bar.get_width()
    plt.text(
        width + max_salary * 0.01,
        bar.get_y() + bar.get_height() / 2,
        f"RM {width:,.0f}",
        va="center"
    )

plt.tight_layout()

plt.savefig(
    output_dir / "estimated_salary_by_state.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("Salary analysis saved successfully!")


# Affordability analysis by state
affordability = (
    df.groupby("state", as_index=False)
      .agg(
          take_home_salary_rm=("est_take_home_rm", "median"),
          living_cost_rm=("pakw_1person_total_rm", "median"),
          remaining_income_rm=("est_remaining_income_rm", "median")
      )
      .sort_values("remaining_income_rm", ascending=False)
)

display(affordability.round(2))

# Visualise salary vs living costs
x = np.arange(len(affordability))
width = 0.38

plt.figure(figsize=(14, 7))

plt.bar(
    x - width / 2,
    affordability["take_home_salary_rm"],
    width,
    label="Estimated Take-Home Salary"
)

plt.bar(
    x + width / 2,
    affordability["living_cost_rm"],
    width,
    label="Living Cost Benchmark"
)

plt.xticks(
    x,
    affordability["state"],
    rotation=65,
    ha="right"
)

plt.ylabel("Monthly Amount (RM)")
plt.title("Estimated Take-Home Salary vs Living Costs by State")
plt.legend()
plt.tight_layout()
plt.show()


# Rank states by estimated remaining income
remaining_income = affordability[
    ["state", "remaining_income_rm"]
].sort_values(
    "remaining_income_rm",
    ascending=False
)

display(remaining_income.round(2))

plt.figure(figsize=(12, 8))

plt.barh(
    remaining_income["state"],
    remaining_income["remaining_income_rm"]
)

plt.axvline(0, color="black", linewidth=1)
plt.xlabel("Estimated Remaining Monthly Income (RM)")
plt.ylabel("State")
plt.title("Estimated Remaining Income After Living Costs")
plt.gca().invert_yaxis()

plt.tight_layout()
plt.show()


# Calculate affordability gap using state-level medians
affordability["remaining_income_rm"] = (
    affordability["take_home_salary_rm"]
    - affordability["living_cost_rm"]
)

remaining_income = affordability.sort_values(
    "remaining_income_rm",
    ascending=False
)

display(remaining_income.round(2))

# Create remaining-income chart
plt.figure(figsize=(12, 8))

colors = [
    "green" if value >= 0 else "red"
    for value in remaining_income["remaining_income_rm"]
]

plt.barh(
    remaining_income["state"],
    remaining_income["remaining_income_rm"],
    color=colors
)

plt.axvline(0, color="black", linewidth=1)

plt.xlabel("Estimated Remaining Monthly Income (RM)")
plt.ylabel("State")
plt.title("Estimated Monthly Balance After Living Costs")
plt.gca().invert_yaxis()

plt.tight_layout()
plt.show()


# Save affordability data
remaining_income.to_csv(
    output_dir / "affordability_by_state.csv",
    index=False
)

# Save the chart
plt.figure(figsize=(12, 8))

colors = [
    "green" if value >= 0 else "red"
    for value in remaining_income["remaining_income_rm"]
]

plt.barh(
    remaining_income["state"],
    remaining_income["remaining_income_rm"],
    color=colors
)

plt.axvline(0, color="black", linewidth=1)
plt.xlabel("Estimated Remaining Monthly Income (RM)")
plt.title("Estimated Affordability Gap by State")
plt.gca().invert_yaxis()
plt.tight_layout()

plt.savefig(
    output_dir / "affordability_by_state.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("Affordability analysis saved!")


from pathlib import Path

# Set project root and output folder
project_root = Path(__file__).resolve().parent.parent
output_dir = project_root / "member2_outputs"
output_dir.mkdir(parents=True, exist_ok=True)

# 1. Graduate employment by field
employment = (
    df.groupby("field_name_en", as_index=False)
      .agg(
          employment_rate=(
              "field_employment_rate_pct", "median"
          ),
          mismatch_proxy=(
              "field_mismatch_proxy_pct", "median"
          )
      )
      .sort_values("employment_rate", ascending=False)
)

employment.to_csv(
    output_dir / "graduate_employment_by_field.csv",
    index=False
)

# 2. Estimated salary by state
salary_by_state = (
    df.groupby("state", as_index=False)
      .agg(
          estimated_salary_rm=(
              "est_gross_salary_p50_rm", "median"
          )
      )
      .sort_values("estimated_salary_rm", ascending=False)
)

salary_by_state.to_csv(
    output_dir / "estimated_salary_by_state.csv",
    index=False
)

# 3. Affordability by state
affordability = (
    df.groupby("state", as_index=False)
      .agg(
          take_home_salary_rm=(
              "est_take_home_rm", "median"
          ),
          living_cost_rm=(
              "pakw_1person_total_rm", "median"
          )
      )
)

affordability["remaining_income_rm"] = (
    affordability["take_home_salary_rm"]
    - affordability["living_cost_rm"]
)

affordability = affordability.sort_values(
    "remaining_income_rm",
    ascending=False
)

affordability.to_csv(
    output_dir / "affordability_by_state.csv",
    index=False
)

print("\nAll EDA output files saved successfully!")
