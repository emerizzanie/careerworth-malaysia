
import pandas as pd
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent

data = pd.read_csv(
    project_root / "member2_outputs" / "career_recommendations.csv"
)

# Alternative weighting scenarios
weight_scenarios = {
    "Balanced": [0.30, 0.30, 0.20, 0.20],
    "Employment Focus": [0.50, 0.20, 0.15, 0.15],
    "Affordability Focus": [0.20, 0.50, 0.15, 0.15],
    "Job Quality Focus": [0.20, 0.20, 0.30, 0.30]
}

score_columns = [
    "employment_score",
    "affordability_score",
    "skilled_job_score",
    "mismatch_score"
]

results = []

for scenario_name, weights in weight_scenarios.items():

    temp = data.copy()

    temp["evaluation_score"] = 100 * sum(
        weight * temp[column]
        for weight, column in zip(weights, score_columns)
    )

    temp = temp.sort_values(
        "evaluation_score",
        ascending=False
    )

    top = temp.iloc[0]

    results.append({
        "weight_scenario": scenario_name,
        "top_field": top["field_name_en"],
        "top_state": top["state"],
        "top_qualification": top["qualification"],
        "top_score": round(top["evaluation_score"], 2)
    })

evaluation = pd.DataFrame(results)

print("\nRECOMMENDATION SENSITIVITY ANALYSIS")
print(evaluation.to_string(index=False))

evaluation.to_csv(
    project_root / "member2_outputs" /
    "recommendation_sensitivity.csv",
    index=False
)

print("\nEvaluation results saved!")


# Check consistency of the original and recalculated scores
balanced_weights = [0.30, 0.30, 0.20, 0.20]

data["recalculated_balanced"] = 100 * sum(
    weight * data[column]
    for weight, column in zip(
        balanced_weights,
        score_columns
    )
)

# Check maximum difference between scores
max_difference = (
    data["career_score"] -
    data["recalculated_balanced"]
).abs().max()

print("\nBALANCED SCORE CONSISTENCY CHECK")
print("Maximum score difference:", max_difference)

# Display the actual highest-ranked scenarios
print("\nTOP 5 ORIGINAL SCORES")
print(
    data.nlargest(5, "career_score")[
        [
            "field_name_en",
            "state",
            "qualification",
            "career_score"
        ]
    ].to_string(index=False)
)

print("\nTOP 5 RECALCULATED SCORES")
print(
    data.nlargest(5, "recalculated_balanced")[
        [
            "field_name_en",
            "state",
            "qualification",
            "recalculated_balanced"
        ]
    ].to_string(index=False)
)
