
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from pathlib import Path
from IPython.display import display
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

project_root = Path.cwd().parent

output_dir = project_root / "member2_outputs"
output_dir.mkdir(parents=True, exist_ok=True)
matches = list(project_root.rglob("master_dataset.csv"))



if not matches:
    raise FileNotFoundError("master_dataset.csv not found")

df = pd.read_csv(matches[0])

print("Dataset loaded:", df.shape)


features = [
    "field_employment_rate_pct",
    "field_mismatch_proxy_pct",
    "field_pct_in_skilled_jobs"
]

cluster_data = (
    df.groupby("field_name_en", as_index=False)[features]
      .median()
      .dropna()
)

display(cluster_data.round(2))
print("Number of fields:", len(cluster_data))


scaler = StandardScaler()

X_scaled = scaler.fit_transform(
    cluster_data[features]
)

print("Scaled data shape:", X_scaled.shape)


scores = {}

max_k = min(5, len(cluster_data) - 1)

for k in range(2, max_k + 1):
    model = KMeans(
        n_clusters=k,
        random_state=42,
        n_init=10
    )

    labels = model.fit_predict(X_scaled)

    score = silhouette_score(X_scaled, labels)
    scores[k] = score

    print(f"k={k}, Silhouette Score={score:.3f}")

best_k = max(scores, key=scores.get)

print("\nBest number of clusters:", best_k)

plt.figure(figsize=(8, 5))
plt.plot(
    list(scores.keys()),
    list(scores.values()),
    marker="o"
)

plt.xlabel("Number of Clusters (k)")
plt.ylabel("Silhouette Score")
plt.title("K-Means Silhouette Score Comparison")
plt.xticks(list(scores.keys()))
plt.grid(alpha=0.3)
plt.tight_layout()
plt.show()


kmeans = KMeans(
    n_clusters=best_k,
    random_state=42,
    n_init=10
)

cluster_data["cluster"] = kmeans.fit_predict(X_scaled)

display(
    cluster_data.sort_values(
        ["cluster", "field_name_en"]
    )
)



plt.figure(figsize=(12, 7))

scatter = plt.scatter(
    cluster_data["field_employment_rate_pct"],
    cluster_data["field_pct_in_skilled_jobs"],
    c=cluster_data["cluster"],
    cmap="coolwarm",
    s=140,
    edgecolors="black",
    vmin=-0.5,
    vmax=1.5
)


# Add field names without cutting off labels
for _, row in cluster_data.iterrows():

    field_name = row["field_name_en"]
    x = row["field_employment_rate_pct"]
    y = row["field_pct_in_skilled_jobs"]

    if "Engineering" in field_name:
        # Place Engineering label to the left
        plt.annotate(
            field_name,
            (x, y),
            xytext=(-12, 8),
            textcoords="offset points",
            ha="right",
            fontsize=9
        )
    else:
        plt.annotate(
            field_name,
            (x, y),
            xytext=(6, 6),
            textcoords="offset points",
            fontsize=8
        )

plt.xlabel("Graduate Employment Rate (%)")
plt.ylabel("Percentage in Skilled Jobs (%)")
plt.title("K-Means Clustering of Fields of Study (k=2)")

cbar = plt.colorbar(scatter, ticks=[0, 1])
cbar.set_label("Cluster")

plt.xlim(89.5, 96)
plt.tight_layout()

plt.savefig(
    output_dir / "kmeans_clusters.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


output_dir = project_root / "member2_outputs"
output_dir.mkdir(parents=True, exist_ok=True)

cluster_data.to_csv(
    output_dir / "field_clusters.csv",
    index=False
)

print("Clustering results saved successfully!")


# Analyse cluster characteristics
cluster_summary = (
    cluster_data.groupby("cluster")[features]
    .mean()
    .round(2)
)

print("\nCluster Summary:")
print(cluster_summary.to_string())

print("\nNumber of fields per cluster:")
print(cluster_data["cluster"].value_counts().sort_index())

print("\nFields in each cluster:")
for cluster_id, group in cluster_data.groupby("cluster"):
    print(f"\nCluster {cluster_id}:")
    for field in group["field_name_en"]:
        print("-", field)


from pathlib import Path

# Save results for Member 3

cluster_data.to_csv(
    output_dir / "field_clusters.csv",
    index=False
)

cluster_summary.to_csv(
    output_dir / "cluster_summary.csv"
)

print("Clustering results saved successfully!")

from pathlib import Path

# Find the main CareerWorth folder
project_root = Path(__file__).resolve().parent.parent

# Create Member 2 output folder
output_dir = project_root / "member2_outputs"
output_dir.mkdir(parents=True, exist_ok=True)

# Save clustering results
cluster_data.to_csv(
    output_dir / "field_clusters.csv",
    index=False
)

# Save cluster summary
cluster_summary = (
    cluster_data.groupby("cluster")[features]
    .mean()
    .round(2)
)

cluster_summary.to_csv(
    output_dir / "cluster_summary.csv"
)

print("\nK-Means output files saved successfully!")
