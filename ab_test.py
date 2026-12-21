"""
A/B Test: Maximum Bidding vs Average Bidding
============================================

Compares the number of purchases under two Facebook bidding strategies:
    control group: maximum bidding
    test group:    average bidding

The test is chosen from the assumption checks:
    both groups normal, equal variances    -> independent two-sample t-test
    both groups normal, unequal variances  -> Welch's t-test
    at least one group not normal          -> Mann-Whitney U test

Usage:
    python ab_test.py --data data/ab_testing.xlsx
"""

import argparse

import pandas as pd
from scipy import stats

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 150)

ALPHA = 0.05
METRIC = "Purchase"


def load_data(path):
    control = pd.read_excel(path, sheet_name="Control Group").assign(group="control")
    test = pd.read_excel(path, sheet_name="Test Group").assign(group="test")
    return pd.concat([control, test], ignore_index=True)


def describe(df):
    """Group means of all metrics, plus click-through and conversion rates."""
    summary = df.groupby("group")[["Impression", "Click", "Purchase", "Earning"]].mean()
    summary["click_through_rate"] = summary["Click"] / summary["Impression"]
    summary["conversion_rate"] = summary["Purchase"] / summary["Click"]
    return summary


def ab_test(control, test, alpha=ALPHA):
    """Check the assumptions, choose the test and return all results."""
    p_normal_control = stats.shapiro(control).pvalue
    p_normal_test = stats.shapiro(test).pvalue
    p_levene = stats.levene(control, test).pvalue
    normal = p_normal_control > alpha and p_normal_test > alpha

    if normal:
        equal_var = p_levene > alpha
        name = "Independent t-test" if equal_var else "Welch's t-test"
        p_value = stats.ttest_ind(control, test, equal_var=equal_var).pvalue
    else:
        name = "Mann-Whitney U test"
        p_value = stats.mannwhitneyu(control, test).pvalue

    # 95% confidence interval of the difference in means (Welch)
    ci = stats.ttest_ind(test, control, equal_var=False).confidence_interval(0.95)

    return {
        "Shapiro-Wilk p (control)": p_normal_control,
        "Shapiro-Wilk p (test)": p_normal_test,
        "Levene p": p_levene,
        "Test used": name,
        "p-value": p_value,
        "Mean difference (test - control)": test.mean() - control.mean(),
        "95% CI of the difference": (ci.low, ci.high),
    }


def main():
    parser = argparse.ArgumentParser(description="A/B test of two bidding strategies")
    parser.add_argument("--data", default="data/ab_testing.xlsx", help="Path to the Excel file")
    args = parser.parse_args()

    df = load_data(args.data)
    print(f"Days per group: {df['group'].value_counts().to_dict()}\n")
    print("Group means:")
    print(describe(df).round(3), "\n")

    control = df.loc[df["group"] == "control", METRIC]
    test = df.loc[df["group"] == "test", METRIC]
    results = ab_test(control, test)

    print(f"Hypotheses for {METRIC}:")
    print("  H0: the mean number of purchases is the same in both groups")
    print("  H1: the means are different\n")
    for key, value in results.items():
        if isinstance(value, float):
            value = f"{value:.4f}"
        elif isinstance(value, tuple):
            value = f"({value[0]:.1f}, {value[1]:.1f})"
        print(f"  {key:<34} {value}")

    if results["p-value"] < ALPHA:
        print(f"\nH0 is rejected (p < {ALPHA}): the two bidding strategies lead to different purchase numbers.")
    else:
        print(f"\nH0 cannot be rejected (p >= {ALPHA}): there is no statistically significant "
              f"difference in purchases between the two bidding strategies.")


if __name__ == "__main__":
    main()
