"""Pool the four local option readers for a descriptive choice-only difficulty pilot."""

import json
from statistics import mean
from suite import ROOT, tasks
from charts import pilot_report


def calibration():
    pilot_report()  # Verify stored samples first.
    models = [
        json.loads((ROOT / "pilot" / (url.split("/")[-1][:-5] + ".json")).read_text())
        for url in (ROOT / "pilot/models.txt").read_text().splitlines()
    ]
    for i, task in enumerate(tasks()):
        rate = mean(model[i]["successes"] / 5 for model in models)
        level = "easy" if rate >= 0.8 else "hard" if rate < 0.4 else "medium"
        yield task, rate, level


if __name__ == "__main__":
    print("task,choice_accuracy,choice_difficulty")
    for task, rate, level in calibration():
        print(f"{task},{rate:.2f},{level}")
