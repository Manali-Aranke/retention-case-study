"""Retention case study: source check counts and a review-analysis method.

Run:    python analysis/review_analysis.py
Reads:  analysis/claim-log.csv and data/sample-reviews.csv
Writes: outputs/*.csv and outputs/summary.md, then runs 8 tests.

Standard library only.
"""
import csv
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"

MIN_REVIEWS = 30  # a group smaller than this is not reported as a percentage
STATUSES = ["Verified", "Partly", "Not supported", "Dead link", "Could not check"]

# The 2023 sentiment chart shows 16 reviews: 3 positive, 1 negative, 12 neutral.
ORIGINAL_RUN = {"reviews": 16, "positive": 3, "negative": 1, "neutral": 12}

THEME_WORDS = {
    "pay": ["pay", "salary"],
    "workload": ["hours", "workload", "busy season"],
    "progression": ["promotion"],
    "learning": ["training", "exam"],
    "management": ["manager", "feedback"],
    "flexibility": ["hybrid", "office days"],
}
POSITIVE = ["fair", "fine", "clear", "good", "useful", "trusted", "support"]
NEGATIVE = ["long hours", "slow", "no time", "not kept up", "short notice", "depends on"]


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(name, header, rows):
    OUT.mkdir(exist_ok=True)
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def wilson(hits, total, z=1.96):
    """95% range for a share, safe for small groups (Wilson score interval)."""
    if total == 0:
        return 0.0, 0.0
    p = hits / total
    scale = 1 + z * z / total
    centre = (p + z * z / (2 * total)) / scale
    half = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / scale
    return max(0.0, centre - half), min(1.0, centre + half)


def pct(value):
    return "%.1f%%" % (100 * value)


def share_cell(hits, total):
    """A share with its range, or a refusal when the group is too small."""
    if total < MIN_REVIEWS:
        return "too few to report"
    low, high = wilson(hits, total)
    return "%s (%s to %s)" % (pct(hits / total), pct(low), pct(high))


def sentiment(text):
    text = text.lower()
    score = sum(text.count(w) for w in POSITIVE) - sum(text.count(w) for w in NEGATIVE)
    return "Positive" if score > 0 else "Negative" if score < 0 else "Neutral"


def themes_in(text):
    text = text.lower()
    return [name for name, words in THEME_WORDS.items() if any(w in text for w in words)]


def source_check(claims):
    by_type = defaultdict(Counter)
    for row in claims:
        by_type[row["type"]][row["status"]] += 1
    rows = []
    for kind in ["Fact", "Source"]:
        rows.append([kind, sum(by_type[kind].values())] + [by_type[kind][s] for s in STATUSES])
    rows.append(["All", len(claims)] + [by_type["Fact"][s] + by_type["Source"][s] for s in STATUSES])
    write_csv("source-check-summary.csv", ["type", "rows"] + STATUSES, rows)
    return by_type


def review_tables(reviews):
    total = len(reviews)
    ratings = Counter(int(r["overall_rating"]) for r in reviews)
    write_csv("rating-distribution.csv", ["rating", "reviews", "share"],
              [[s, ratings[s], pct(ratings[s] / total)] for s in [5, 4, 3, 2, 1]])

    lines = sorted({r["service_line"] for r in reviews})
    by_line = {line: [r for r in reviews if r["service_line"] == line] for line in lines}

    rec_rows = []
    for line in lines + ["All"]:
        group = reviews if line == "All" else by_line[line]
        yes = sum(1 for r in group if r["recommend"] == "Yes")
        rec_rows.append([line, len(group), yes, share_cell(yes, len(group))])
    write_csv("recommend-by-service-line.csv",
              ["service_line", "reviews", "would_recommend", "share_with_95pct_range"], rec_rows)

    theme_rows = []
    top_complaint = {}
    for line in lines:
        group = by_line[line]
        counts = Counter(t for r in group for t in themes_in(r["cons"]))
        if len(group) >= MIN_REVIEWS:
            top_complaint[line] = counts.most_common(1)[0]
        for theme in THEME_WORDS:
            theme_rows.append([line, theme, len(group), counts[theme], share_cell(counts[theme], len(group))])
    write_csv("complaints-by-service-line.csv",
              ["service_line", "theme", "reviews", "reviews_with_complaint", "share_with_95pct_range"],
              theme_rows)

    labels = Counter(sentiment(r["pros"] + " " + r["cons"]) for r in reviews)
    write_csv("sentiment.csv", ["label", "reviews", "share_with_95pct_range"],
              [[k, labels[k], share_cell(labels[k], total)] for k in ["Positive", "Neutral", "Negative"]])
    return ratings, rec_rows, top_complaint, labels


def run_tests(claims, reviews, by_type, rec_rows):
    low, high = wilson(ORIGINAL_RUN["positive"], ORIGINAL_RUN["reviews"])
    ids = [r["review_id"] for r in reviews]
    small = [row for row in rec_rows if row[1] < MIN_REVIEWS]
    checks = [
        ("T1 claim log has 20 rows and only known statuses",
         len(claims) == 20 and all(c["status"] in STATUSES for c in claims)),
        ("T2 six facts: one verified, five not supported",
         by_type["Fact"]["Verified"] == 1 and by_type["Fact"]["Not supported"] == 5
         and sum(by_type["Fact"].values()) == 6),
        ("T3 original run adds up to 16 reviews",
         ORIGINAL_RUN["positive"] + ORIGINAL_RUN["negative"] + ORIGINAL_RUN["neutral"] == 16),
        ("T4 range for 3 of 16 is 6.6% to 43.0%",
         pct(low) == "6.6%" and pct(high) == "43.0%"),
        ("T5 sample has 600 reviews with unique ids",
         len(reviews) == 600 and len(set(ids)) == 600),
        ("T6 every rating is 1 to 5 and every recommend is Yes or No",
         all(r["overall_rating"] in "12345" and r["recommend"] in ("Yes", "No") for r in reviews)),
        ("T7 scorer: good training is positive, long hours is negative, plain text is neutral",
         sentiment("good training") == "Positive" and sentiment("long hours in busy season") == "Negative"
         and sentiment("the office is near the station") == "Neutral"),
        ("T8 a group under 30 reviews is not given a percentage",
         len(small) >= 1 and all(row[3] == "too few to report" for row in small)),
    ]
    for name, ok in checks:
        print(("PASS  " if ok else "FAIL  ") + name)
    return all(ok for _, ok in checks)


def main():
    claims = read_csv(ROOT / "analysis" / "claim-log.csv")
    reviews = read_csv(ROOT / "data" / "sample-reviews.csv")
    by_type = source_check(claims)
    ratings, rec_rows, top_complaint, labels = review_tables(reviews)

    facts = by_type["Fact"]
    sources = by_type["Source"]
    low, high = wilson(ORIGINAL_RUN["positive"], ORIGINAL_RUN["reviews"])
    total = len(reviews)
    average = sum(s * n for s, n in ratings.items()) / total
    small = [row[0] for row in rec_rows if row[1] < MIN_REVIEWS]

    lines = [
        "# Summary",
        "",
        "## Re-check of the 2023 report (real result)",
        "",
        "- Facts stated in the text: %d. Verified: %d. Not supported: %d."
        % (sum(facts.values()), facts["Verified"], facts["Not supported"]),
        "- Sources: %d. Verified: %d. Partly: %d. Dead link: %d. Could not check: %d."
        % (sum(sources.values()), sources["Verified"], sources["Partly"],
           sources["Dead link"], sources["Could not check"]),
        "- The sentiment result rested on %d reviews: %d positive, %d negative, %d neutral."
        % (ORIGINAL_RUN["reviews"], ORIGINAL_RUN["positive"], ORIGINAL_RUN["negative"],
           ORIGINAL_RUN["neutral"]),
        "- With %d reviews, a positive share of %s could sit anywhere from %s to %s."
        % (ORIGINAL_RUN["reviews"], pct(ORIGINAL_RUN["positive"] / ORIGINAL_RUN["reviews"]),
           pct(low), pct(high)),
        "",
        "## Method run on the made-up sample (not a finding about any firm)",
        "",
        "- Reviews: %d. Average rating: %.2f out of 5." % (total, average),
        "- Would recommend: %s." % rec_rows[-1][3],
        "- Sentiment: %d positive, %d neutral, %d negative."
        % (labels["Positive"], labels["Neutral"], labels["Negative"]),
    ]
    for line, (theme, count) in sorted(top_complaint.items()):
        lines.append("- %s: most common complaint is %s (%d reviews)." % (line, theme, count))
    lines.append("- Not reported as percentages (under %d reviews): %s." % (MIN_REVIEWS, ", ".join(small)))
    lines.append("")
    OUT.mkdir(exist_ok=True)
    (OUT / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))

    ok = run_tests(claims, reviews, by_type, rec_rows)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
