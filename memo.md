# Growth memo: turning early grocery orders into a weekly habit

**To:** growth / CRM lead
**Question:** What should the lifecycle program focus on to turn more shoppers into weekly regulars, and when should messages go out?
**Data:** Instacart's public 2017 dataset: 3.4M orders from 206,209 users, 32M items. Every user in it placed at least 4 orders, so this is about how often retained shoppers order, not about who churns after the first order.

I define a **weekly regular** as a user whose median gap between orders is 7 days or less from their 4th order onward. 26% of users meet that bar.

## Four plays, in priority order

### 1. Get the second order inside 7 days (onboarding)

Of all the early signals I tested, the gap between the first and second order is by far the strongest. Users whose second order came within 7 days became weekly regulars 46% of the time. When the second order took 30 days or more, the figure was 10%, so the fast group is 4.5 times as likely.

What's in the first basket barely matters. Basket size, the share of fresh food and how much of the second basket repeats the first each move the weekly rate by 5 points or less. The timing gap moves it by 43 points (54% at 0 to 3 days against 10% at 30+ days).

![Early signals](charts/1-early-signals.png)

**Caution:** this is correlation. Some people are simply weekly shoppers from day one. Whether a nudge that pulls the second order forward actually creates the habit has to be tested:

| Test | Baseline | Users per arm to detect the lift (80% power, 5% significance) |
|---|---|---|
| Day-3 reminder plus a small second-order incentive, against a holdout. Primary metric: second order within 7 days | 32.6% | +2 pts: 8,739 · +3 pts: 3,910 · +5 pts: 1,425 |

The secondary metric is the weekly-regular rate after 8 weeks. That's the number that justifies the incentive cost.

### 2. Personal replenishment timers, not one schedule for everyone

The most-bought staples come back on fairly regular cycles. Bananas and whole milk come back after a median of 10 days, berries and avocados after 11 to 13, spinach after 15, and onions, carrots and garlic after 19 to 25.

The spread within each product is wide, though. For bananas, the middle half of repurchases falls anywhere between 6 and 21 days. So I tested two ways to time a reminder on 1.57M real repurchases:

| Timer | Lands within 3 days of the actual repurchase | Median miss |
|---|---|---|
| Same timer for everyone (product median) | 23.4% | 7 days |
| Personal timer (median of the user's own last 3 gaps for that product) | **37.5%** | 6 days |

The personal timer hits the window 1.6 times as often. Use it once a user has bought the product at least four times, and fall back to the product median before that.

![Replenishment](charts/2-replenishment.png)

### 3. Match message frequency to each shopper's rhythm

| Rhythm (median gap from order 4 on) | Users | Share |
|---|---|---|
| Weekly (7 days or less) | 54,086 | 26% |
| Every 1-2 weeks | 60,114 | 29% |
| Every 2-4 weeks | 58,998 | 29% |
| 30+ days | 33,011 | 16% |

The 30+ day group is the largest risk for over-messaging. Sending them weekly reminders burns attention for a shop that happens monthly. A frequency cap tied to each person's rhythm is free to set up.

### 4. Send when people actually shop

57% of orders are placed between 10am and 4pm, and 10am is the busiest single hour. Days 0 and 1 together carry 35% of all orders. Day 1 peaks in the morning (9 to 10am) and day 0 in the early afternoon. Schedule reminders shortly before those peaks rather than in the evening.

![Order timing](charts/3-order-timing.png)

## What to measure

- **North star:** weekly ordering users.
- **Leading indicator for onboarding:** the share of new users who place a second order within 7 days (32.6% today).
- **Replenishment:** reminder-to-order conversion within 3 days, compared between personal and generic timers.

## Limits

- Only users with 4 or more orders are in the data, so nothing here speaks to first-order churn.
- Gaps longer than 30 days are recorded as 30. That affects 25% of product repurchase intervals, so the long-cycle numbers (garlic, carrots) are understated.
- There are no calendar dates, prices or marketing data, so the costs and returns of each play have to come from the tests themselves.
- Instacart didn't publish which weekday is day 0.
