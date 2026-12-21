# A/B Testing: Maximum Bidding vs Average Bidding

Testing whether Facebook's new **average bidding** strategy brings more purchases than the existing **maximum bidding** strategy.

## Business problem

Facebook introduced *average bidding* as an alternative to *maximum bidding*. A client ran a one-month A/B test to find out whether average bidding leads to more conversions. The main success metric is the number of **purchases**.

## Data

Daily advertising results for 40 days per group, stored in two sheets of an Excel file:

| Group | Bidding strategy | Sheet |
|---|---|---|
| Control | Maximum bidding | `Control Group` |
| Test | Average bidding | `Test Group` |

| Column | Description |
|---|---|
| `Impression` | Number of ad views |
| `Click` | Number of clicks on the ad |
| `Purchase` | Number of products bought after clicking |
| `Earning` | Revenue from these purchases |

> The dataset is not included in this repository. Save it as `data/ab_testing.xlsx`.

## Method

**Hypotheses** for the mean number of purchases per day:

- H0: there is no difference between the control and test groups
- H1: the means are different

**Choosing the test.** The assumptions are checked first, at a significance level of 0.05:

| Check | Test |
|---|---|
| Normality of each group | Shapiro–Wilk |
| Equal variances | Levene |

| Assumptions | Test used |
|---|---|
| Both groups normal, equal variances | Independent two-sample t-test |
| Both groups normal, unequal variances | Welch's t-test |
| At least one group not normal | Mann–Whitney U test |

The script also reports the difference in means with a 95% confidence interval, and the click-through and conversion rates of both groups.

## Results

In the analysis of the original data, the control group passed the normality check (Shapiro–Wilk p = 0.589) and the variances were equal (Levene p = 0.108). The independent t-test gave **p = 0.349**.

**Conclusion:** there is no statistically significant difference in purchases between the two bidding strategies. Based on this test, average bidding does not bring more purchases than maximum bidding. The client could run the test for longer, or compare other metrics such as earnings or conversion rate, before switching.

## How to run

```bash
pip install -r requirements.txt
python ab_test.py --data data/ab_testing.xlsx
```

## Tech stack

Python, pandas, SciPy
