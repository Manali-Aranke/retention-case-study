# Retention case study: re-checking my own 2023 report

In 2023, as MSc group coursework, three of us wrote a strategy and HR case study on staff retention at PwC. It used a SWOT, a PESTEL, employee reviews and a comparison with a competitor.

In 2026 I went back to it before reusing it, and checked every fact and every source. This repository is that check, and the method I would use now.

**Result: 5 of the 6 facts in the report did not hold up, and the sentiment finding rested on 16 reviews.**

**Tools:** Python, claim log in CSV. **Portfolio:** [manaliaranke.vercel.app](https://manaliaranke.vercel.app)

This is coursework built on public sources. I have no connection to PwC, and nothing here is the firm's own data.

## The question

Why do people leave a large professional services firm, and what should the firm do about it?

## What the re-check found

| | Rows | Verified | Partly | Not supported | Dead link | Could not check |
|---|---|---|---|---|---|---|
| Facts stated in the text | 6 | 1 | 0 | 5 | 0 | 0 |
| Sources | 14 | 3 | 3 | 0 | 2 | 6 |

The one fact that held up is the strongest one. PwC's Global Workforce Hopes and Fears Survey 2022 asked 52,195 workers in 44 countries:

- one in five said they were likely to switch employer within a year
- 35% planned to ask for a raise, from 44% in technology down to 25% in the public sector

The five that did not hold up:

1. **Headcount and footprint.** We wrote 757 locations in 154 countries. The firm's 2022 review gives nearly 328,000 people in 152 countries.
2. **Pride and recommend scores.** We dated 96% and 93% to March 2023. The figures are from about 2006 and cover the UK firm only.
3. **Top graduate employer three years running.** The Civil Service held first place from 2019 to 2022.
4. **Attrition of 12%, up from 11%.** I could not find the report we named, or the figures.
5. **The competitor's rewards.** The page we cited does not mention the awards or the tuition support we described.

Every row, with what the source says, is in [analysis/claim-log.csv](analysis/claim-log.csv).

## The sentiment finding

The 2023 report said 18.75% of reviews were positive and 6.25% negative, and concluded that staff satisfaction was a problem.

Those shares are 3 of 16 and 1 of 16. With 16 reviews, a positive share of 18.8% could sit anywhere from 6.6% to 43.0%. That is not a finding.

## What I do differently now

| Then | Now |
|---|---|
| A number went in if a web page said it | Every number has a row in a claim log with a status |
| Sources included blogs and sites that sell reports | Primary sources first: the firm's own reports and surveys |
| Percentages on any group size | No percentage for a group under 30 reviews, and a range next to every share |
| One sentiment label per review | Complaints counted by theme and by service line, so the result points at something to fix |
| A competitor comparison from one blog post | Left out until there is a source that supports it |

## Run it

```
python data/make_sample.py
python analysis/review_analysis.py
```

Python 3, standard library only. The script counts the claim log, works out the range for the 16-review result, runs the review method on a sample and finishes with 8 tests.

## About the sample

`data/sample-reviews.csv` holds 600 reviews of a firm that does not exist. I made them up so the method can run in public. What the script prints for the sample shows how the method works. It is not a finding about any real firm.

Real employee reviews are not in this repository. Review sites do not allow their text to be copied, so none of it is republished here.

## What is in the repository

| Path | What it is |
|---|---|
| `analysis/claim-log.csv` | 20 rows: 6 facts and 14 sources, each with a status and what the re-check found |
| `analysis/review_analysis.py` | Counts the claim log, sizes the 16-review result, runs the review method, 8 tests |
| `data/make_sample.py` | Writes the made-up sample, same result on every run |
| `data/sample-reviews.csv` | 600 made-up reviews |
| `outputs/` | The tables and the summary the script writes |

## Limits

- Six pages blocked automated reading in 2026, so six sources are marked "could not check", not "wrong".
- Web pages change. A page that does not support a claim now may have supported it in 2023.
- The SWOT and PESTEL from 2023 are not repeated here. Most of their points came from sources I could not check.
