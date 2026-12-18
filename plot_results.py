import pandas as pd
import matplotlib.pyplot as plt

history = pd.read_csv("history.csv")

rounds = [0]
candidate_scores = [56.0]
best_scores = [56.0]

best = 56.0

for _, row in history.iterrows():

    rounds.append(row["round"])
    candidate_scores.append(row["check_score"])

    if row["kept"]:
        best = row["check_score"]

    best_scores.append(best)

plt.figure(figsize=(8, 5))

plt.plot(
    rounds,
    candidate_scores,
    "o--",
    label="Candidate Accuracy"
)

plt.plot(
    rounds,
    best_scores,
    "s-",
    label="Best Retained Accuracy"
)

plt.xlabel("Optimization Round")
plt.ylabel("Check Accuracy (%)")
plt.title("Accuracy Across Optimization Rounds")

plt.xticks(rounds)
plt.ylim(0, 105)
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig("accuracy_chart.png", dpi=300)
plt.show()