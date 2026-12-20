# Turning early grocery orders into a weekly habit

[![Turning early grocery orders into a weekly habit](docs/cover.png)](https://piku020505.github.io/instacart-habits/)

A growth and CRM case on Instacart's public 2017 data (3.4M orders, 206,209 shoppers). What should a lifecycle program focus on to turn more shoppers into weekly regulars, and when should it send?

**Short answer:** Focus on getting the second order within 7 days. 46% of users whose second order came that fast became weekly regulars, against 10% when it took 30 days or more. What's in the first basket barely matters: it moves the rate by 5 points at most. Beyond that, time replenishment reminders to each shopper's own history (37.5% land within 3 days of the actual repurchase, against 23.4% with one timer for everyone), cap message frequency to each person's rhythm, and send shortly before the 10am to 4pm peak.

[![Play](https://img.shields.io/badge/%E2%96%B6%20PLAY-Shopper_Orbit-ff9f1c?style=for-the-badge)](https://piku020505.github.io/instacart-habits/) [![Memo](https://img.shields.io/badge/Read_the_CRM_plan-1d1530?style=for-the-badge)](memo.md) [![All cases](https://img.shields.io/badge/All_case_files-ffb300?style=for-the-badge)](https://case-files-pravin.vercel.app/)

**▶ [Play Shopper Orbit](https://piku020505.github.io/instacart-habits/)**: a 3D solar system where the store is the sun and every shopper is a planet. Guess the strongest signal, launch 100 new shoppers into the weekly orbit, then fire restock-reminder rockets with two different timers. Every number in it comes from the analysis in this repo. The full chart explorer is [here](https://piku020505.github.io/instacart-habits/evidence.html).

[![Shopper Orbit gameplay](docs/preview.gif)](https://piku020505.github.io/instacart-habits/)

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white) ![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white) ![matplotlib](https://img.shields.io/badge/matplotlib-11557c) ![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black) ![GitHub Pages](https://img.shields.io/badge/GitHub_Pages-222?logo=githubpages&logoColor=white)

![Early signals](charts/1-early-signals.png)

## Findings

| | |
|---|---|
| Users who became weekly regulars (median gap of 7 days or less from order 4 on) | 26.2% |
| Weekly rate when the 2nd order came within 7 days vs after 30+ days | 46.4% vs 10.4% |
| Biggest swing from first-basket content (size, fresh share, repeats) | 5 points |
| Median days before buying bananas / whole milk again | 10 |
| Reminder lands within 3 days of the repurchase: personal timer vs one timer for everyone | 37.5% vs 23.4% |
| Users who shop every 30+ days | 16% |
| Orders placed 10am to 4pm | 57% |
| Users per arm to detect a +3 point lift in "second order within 7 days" | 3,910 |

![Replenishment](charts/2-replenishment.png)

![Order timing](charts/3-order-timing.png)

## How it's built

| Path | What it does |
|---|---|
| `src/analysis.py` | Builds a table of each user's first three orders and later rhythm, tests the early signals, measures repurchase cycles, backtests personal against generic reminder timers, and sizes the test |
| `src/charts.py` | The three charts above |
| `src/build_page.py`, `src/game_template.html`, `src/page_template.html` | The interactive page in `docs/` |
| `outputs/` | Every table the memo quotes, as CSV |

```bash
pip install -r requirements.txt
# download the Instacart CSVs (Kaggle: instacart-market-basket-analysis) into data/
python src/analysis.py data/
python src/charts.py
python src/build_page.py
```

## Limits

- Only users with 4 or more orders are in the data, so this covers how often retained shoppers order, not who churns after the first order.
- Gaps over 30 days are recorded as 30. That affects 25% of repurchase intervals, so long cycles are understated.
- The link between the early timing gap and becoming a regular is a correlation. The memo sets out the A/B test that would show whether nudging the second order earlier actually causes the habit.

## What I'd do next

1. **Run the second-order test.** A day-3 reminder plus a small second-order incentive against a holdout, with "second order within 7 days" as the main metric. To detect a 3 point lift it needs 3,910 users per arm.
2. **Pilot personal timers on two staples.** Start with bananas and whole milk, and compare reminder-to-order conversion within 3 days against the one-timer-for-everyone version.
3. **Look at first-order churn.** This dataset only has users with 4 or more orders. I'd find data that includes people who never came back after order one, because that's where the biggest drop-off usually is.
4. **Put a cost on each play.** The data has no prices or marketing spend, so the tests above should log incentive cost per extra weekly regular.

## Other cases in this series

All four, played as games: **[Case Files](https://case-files-pravin.vercel.app/)**

- [Where to open one delivery kitchen in Bangalore](https://github.com/piku020505/bangalore-kitchen-gap) (Founder's office)
- [What late deliveries cost a marketplace](https://github.com/piku020505/olist-late-deliveries) (Strategy & ops)
- [From app reviews to a roadmap: NoiseFit](https://github.com/piku020505/noisefit-review-roadmap) (Product)
