# Turning early grocery orders into a weekly habit

[![Turning early grocery orders into a weekly habit](docs/cover.png)](https://piku020505.github.io/instacart-habits/)

A growth and CRM case on Instacart's public 2017 data (3.4M orders, 206,209 shoppers). What should a lifecycle program focus on to turn more shoppers into weekly regulars, and when should it send?

**Short answer:** Focus on getting the second order within 7 days. 46% of users whose second order came that fast became weekly regulars, against 10% when it took 30 days or more. What's in the first basket barely matters: it moves the rate by 5 points at most. Beyond that, time replenishment reminders to each shopper's own history (37.5% land within 3 days of the actual repurchase, against 23.4% with one timer for everyone), cap message frequency to each person's rhythm, and send shortly before the 10am to 4pm peak.

- 📄 **[Read the CRM plan](memo.md)**: four plays, a test design with sample sizes, and the metrics to track
- 🧪 **[Open the interactive page](https://piku020505.github.io/instacart-habits/)**: compare early signals, look up any staple's repurchase cycle, and size the onboarding test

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
| `src/build_page.py`, `src/page_template.html` | The interactive page in `docs/` |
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

## Other cases in this series

- [Where to open one delivery kitchen in Bangalore](https://github.com/piku020505/bangalore-kitchen-gap) (Founder's office)
- [What late deliveries cost a marketplace](https://github.com/piku020505/olist-late-deliveries) (Strategy & ops)
- [From app reviews to a roadmap: NoiseFit](https://github.com/piku020505/noisefit-review-roadmap) (Product)
