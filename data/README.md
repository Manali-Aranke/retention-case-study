# Data

## sample-reviews.csv

600 made-up employee reviews of a firm that does not exist. `make_sample.py` writes the file and gives the same rows on every run.

No row describes a real company or a real person. The file is free to reuse.

| Column | Meaning |
|---|---|
| `review_id` | R0001 to R0600 |
| `year` | 2019 to 2023 |
| `service_line` | Audit, Tax, Consulting, Technology or Legal |
| `status` | Current or Former |
| `overall_rating` | 1 to 5 |
| `recommend` | Yes or No |
| `pros` | Short phrases, separated by semicolons |
| `cons` | Short phrases, separated by semicolons |

Legal has 18 reviews on purpose. It shows the rule that a group under 30 reviews gets no percentage.

## What is not here

The reviews used in the 2023 coursework are not in this repository. Review sites do not allow their text to be copied.
