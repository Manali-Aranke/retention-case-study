"""Writes data/sample-reviews.csv: 600 made-up employee reviews of a made-up firm.

The reviews exist so the method can run in public. They describe no real
company and no real person.

Run:  python data/make_sample.py
"""
import csv
import random
from pathlib import Path

SEED = 464
ROWS = {"Audit": 210, "Tax": 130, "Consulting": 150, "Technology": 92, "Legal": 18}

# theme: (what a happy review says, what an unhappy review says)
THEMES = {
    "pay": ("pay is fair for the level", "pay has not kept up with living costs"),
    "workload": ("workload is fine outside busy season", "long hours in busy season"),
    "progression": ("clear path to promotion", "promotion is slow after year two"),
    "learning": ("good training and exam support", "no time to use the training budget"),
    "management": ("managers give useful feedback", "feedback depends on the manager you get"),
    "flexibility": ("hybrid working is trusted", "office days change at short notice"),
}

# how likely each complaint is, by service line (weights, not percentages)
COMPLAINTS = {
    "Audit": {"workload": 6, "pay": 2, "progression": 2, "learning": 1, "management": 2, "flexibility": 1},
    "Tax": {"workload": 3, "pay": 2, "progression": 3, "learning": 1, "management": 2, "flexibility": 1},
    "Consulting": {"workload": 3, "pay": 1, "progression": 2, "learning": 1, "management": 3, "flexibility": 3},
    "Technology": {"workload": 1, "pay": 6, "progression": 2, "learning": 2, "management": 2, "flexibility": 1},
    "Legal": {"workload": 2, "pay": 2, "progression": 2, "learning": 1, "management": 2, "flexibility": 1},
}

RATING_WEIGHTS = {
    "Audit": [8, 14, 28, 35, 15],
    "Tax": [5, 10, 25, 40, 20],
    "Consulting": [5, 9, 24, 40, 22],
    "Technology": [6, 12, 26, 38, 18],
    "Legal": [5, 10, 25, 40, 20],
}
RECOMMEND = {1: 0.05, 2: 0.15, 3: 0.50, 4: 0.85, 5: 0.97}
PROS_CONS = {1: (1, 3), 2: (1, 2), 3: (2, 2), 4: (2, 1), 5: (3, 1)}


def pick(rng, weights, count):
    names = list(weights)
    chosen = []
    while len(chosen) < count:
        name = rng.choices(names, [weights[n] for n in names])[0]
        if name not in chosen:
            chosen.append(name)
    return chosen


def main():
    rng = random.Random(SEED)
    even = {name: 1 for name in THEMES}
    rows = []
    for line, count in ROWS.items():
        for _ in range(count):
            rating = rng.choices([1, 2, 3, 4, 5], RATING_WEIGHTS[line])[0]
            n_pros, n_cons = PROS_CONS[rating]
            cons = pick(rng, COMPLAINTS[line], n_cons)
            pros = [t for t in pick(rng, even, n_pros + n_cons) if t not in cons][:n_pros]
            rows.append({
                "year": rng.choice([2019, 2020, 2021, 2022, 2023]),
                "service_line": line,
                "status": "Former" if rng.random() < (0.55 if rating <= 2 else 0.25) else "Current",
                "overall_rating": rating,
                "recommend": "Yes" if rng.random() < RECOMMEND[rating] else "No",
                "pros": "; ".join(THEMES[t][0] for t in pros),
                "cons": "; ".join(THEMES[t][1] for t in cons),
            })
    rng.shuffle(rows)
    out = Path(__file__).resolve().parent / "sample-reviews.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["review_id"] + list(rows[0]))
        writer.writeheader()
        for i, row in enumerate(rows, start=1):
            writer.writerow({"review_id": "R%04d" % i, **row})
    print("wrote %s | %d rows" % (out.name, len(rows)))


if __name__ == "__main__":
    main()
