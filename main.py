"""CFPB credit card complaints, 2023-2026."""
import textwrap
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

DATA_DIR = Path("data")
FIG_DIR = Path("figures")
FIG_DIR.mkdir(exist_ok=True)

YEARS = [2023, 2024, 2025, 2026]
BUREAU_PATTERN = "Equifax|Transunion|Experian"
RELIEF_LABELS = ["Closed with monetary relief", "Closed with non-monetary relief"]
NOT_FINAL = ["In progress", "Untimely response"]
MIN_ISSUE_COMPLAINTS = 1000
MIN_CHANNEL_SHARE = 2

COMPANY_FIXES = {
    "Jpmorgan Chase & Co.": "JPMorgan Chase & Co.",
    "Td Bank Us Holding Company": "TD Bank US Holding Company",
    "Us Bancorp": "U.S. Bancorp",
}
SHORT_NAMES = {
    "Capital One Financial Corporation": "Capital One",
    "Citibank, N.A.": "Citi",
    "Synchrony Financial": "Synchrony",
    "American Express Company": "American Express",
    "Bank Of America, National Association": "Bank of America",
    "Bread Financial Holdings, Inc.": "Bread Financial",
}


def wrap(labels, width=35):
    return [textwrap.fill(str(label), width) for label in labels]


def finish(fig, name):
    fig.tight_layout()
    fig.savefig(FIG_DIR / f"{name}.png", dpi=150, bbox_inches="tight")
    plt.show()


frames = [pd.read_csv(DATA_DIR / f"credit_card_{year}.csv") for year in YEARS]
cc = pd.concat(frames, ignore_index=True)
cc = cc.drop_duplicates(subset="Complaint ID", keep="first")
cc = cc.drop(columns=["Product", "ZIP code"], errors="ignore")

cc = cc.rename(columns={
    "Submitted via": "Channel",
    "Tags": "Tag",
    "Timely response?": "Timely response",
})

cc["Company"] = cc["Company"].str.strip().str.title().replace(COMPANY_FIXES)

for col in ["Date received", "Date sent to company"]:
    cc[col] = pd.to_datetime(cc[col], format="ISO8601")
cc["Year"] = cc["Date received"].dt.year

cc["Tag"] = cc["Tag"].replace("Older American, Servicemember", "Both").fillna("None")
cc["Company public response"] = cc["Company public response"].fillna("None provided")

cc["Is_bureau"] = cc["Company"].str.contains(BUREAU_PATTERN, case=False, na=False)
cc["Timely"] = cc["Timely response"].eq("Yes")
cc["Is_closed"] = ~cc["Company response to consumer"].isin(NOT_FINAL)
cc["Relief"] = cc["Company response to consumer"].isin(RELIEF_LABELS)

cat_cols = ["Company", "Sub-product", "Issue", "Sub-issue", "State", "Channel",
            "Company public response", "Company response to consumer", "Tag"]
cc[cat_cols] = cc[cat_cols].astype("category")

cc.info()
print(cc.head(10))

bureaus = cc[cc["Is_bureau"]]
cards = cc[~cc["Is_bureau"]].copy()
cards_closed = cards[cards["Is_closed"]]

print(f"\nTotal complaints: {len(cc):,}")
print(f"Credit bureau complaints (excluded from card analysis): {len(bureaus):,} "
      f"({len(bureaus) / len(cc):.1%})")
print(f"Card issuer complaints analysed: {len(cards):,}")
print("\nBureau share of complaints by year (%):")
print(cc.groupby("Year")["Is_bureau"].mean().mul(100).round(1))
print("\nTop bureau issues:")
print(bureaus["Issue"].value_counts().head(10))
print(f"\nLatest complaint date: {cc['Date received'].max().date()} (2026 data runs through this date)")

top_issues = cards["Issue"].value_counts().head(10)

fig, ax = plt.subplots(figsize=(10, 6))
sns.barplot(x=top_issues.values, y=wrap(top_issues.index), color="steelblue", ax=ax)
ax.set_title("Top 10 credit card complaint issues, 2023-2026 (card issuers only)")
ax.set_xlabel("Number of complaints")
ax.set_ylabel("")
finish(fig, "q1_top_issues")

top5 = top_issues.index[:5]
yearly = (
    cards[cards["Issue"].isin(top5)]
    .groupby(["Year", "Issue"], observed=True)
    .size()
    .unstack("Issue")
)
yearly_share = yearly.div(cards.groupby("Year").size(), axis=0) * 100

fig, ax = plt.subplots(figsize=(10, 6))
yearly_share.plot(marker="o", ax=ax)
ax.set_xticks(yearly_share.index)
ax.set_xlabel("Year")
ax.set_ylabel("% of that year's complaints")
ax.set_title("Top 5 issues as a share of yearly complaints (2026 is year-to-date)")
ax.legend(wrap(yearly_share.columns, 40), loc="upper center",
          bbox_to_anchor=(0.5, -0.15), ncol=2)
finish(fig, "q1_issue_trends")

top10 = cards["Company"].value_counts().head(10).index
overall_relief = cards_closed["Relief"].mean() * 100

summary = (
    cards_closed[cards_closed["Company"].isin(top10)]
    .groupby("Company", observed=True)
    .agg(closed_complaints=("Complaint ID", "size"),
         relief_rate=("Relief", "mean"))
)
summary["timely_rate"] = (
    cards[cards["Company"].isin(top10)].groupby("Company", observed=True)["Timely"].mean()
)
summary[["relief_rate", "timely_rate"]] = (summary[["relief_rate", "timely_rate"]] * 100).round(1)
summary = summary.sort_values("closed_complaints", ascending=False)
print("\n", summary)

counts = (
    cards_closed[cards_closed["Company"].isin(top10)]
    .groupby("Company", observed=True)["Relief"]
    .agg(relief="sum", total="size")
)
counts["no_relief"] = counts["total"] - counts["relief"]
counts = counts.sort_values("total", ascending=True)
counts.index = counts.index.astype(str).map(lambda x: SHORT_NAMES.get(x, x))

min_width = counts["total"].max() * 0.04
relief_text = [f"{v:,}" if v >= min_width else "" for v in counts["relief"]]

fig, ax = plt.subplots(figsize=(11, 6))
relief_bars = ax.barh(counts.index, counts["relief"], color="seagreen",
                      label="Relief (monetary or non-monetary)")
no_relief_bars = ax.barh(counts.index, counts["no_relief"], left=counts["relief"],
                         color="lightgray", label="No relief (closed with explanation)")

ax.bar_label(relief_bars, labels=relief_text, label_type="center", color="white", fontsize=9)
ax.bar_label(no_relief_bars, labels=[f"{v:,}" for v in counts["no_relief"]],
             label_type="center", fontsize=9)

for i, (relief, total) in enumerate(zip(counts["relief"], counts["total"])):
    note = f"{total:,}" if relief >= min_width else f"{total:,}  ({relief:,} relief)"
    ax.text(total + 300, i, note, va="center", fontweight="bold")

ax.set_xlim(0, counts["total"].max() * 1.15)
ax.set_xlabel("Complaints with a final outcome")
ax.set_title("Top 10 card issuers: complaints by outcome, 2023-2026")
ax.legend(loc="lower right")
finish(fig, "q2_company_outcomes_stacked")

issue_stats = (
    cards_closed.groupby("Issue", observed=True)["Relief"]
    .agg(total="size", relief_rate="mean")
)
issue_stats = issue_stats[issue_stats["total"] >= MIN_ISSUE_COMPLAINTS]
issue_stats["relief_rate"] *= 100
print("\n", issue_stats.round(1).sort_values("relief_rate", ascending=False))

outcome_order = ["Closed with monetary relief", "Closed with non-monetary relief", "Closed with explanation"]
outcome_names = ["Monetary relief", "Non-monetary relief", "Explanation only"]
outcome_colors = ["darkgreen", "mediumseagreen", "lightgray"]

issue_outcomes = (
    cards_closed.groupby(["Issue", "Company response to consumer"], observed=True)
    .size()
    .unstack(fill_value=0)[outcome_order]
)
issue_outcomes = issue_outcomes[issue_outcomes.sum(axis=1) >= MIN_ISSUE_COMPLAINTS]
issue_pct = issue_outcomes.div(issue_outcomes.sum(axis=1), axis=0) * 100
issue_pct = issue_pct.sort_values("Closed with explanation", ascending=False)
issue_labels = wrap(issue_pct.index, 40)

fig, ax = plt.subplots(figsize=(10, 7))
left = pd.Series(0.0, index=issue_pct.index)
for col, name, color in zip(outcome_order, outcome_names, outcome_colors):
    bars = ax.barh(issue_labels, issue_pct[col], left=left.values, color=color, label=name)
    if color != "lightgray":
        ax.bar_label(bars, labels=[f"{v:.0f}%" if v >= 4 else "" for v in issue_pct[col]],
                     label_type="center", fontsize=9, color="white")
    left += issue_pct[col]

ax.set_xlim(0, 100)
ax.set_xlabel("% of closed complaints")
ax.set_title(f"How complaints end, by issue, 2023-2026\n(each issue has {MIN_ISSUE_COMPLAINTS:,}+ closed complaints)")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=3)
finish(fig, "q3_outcomes_by_issue")

channel_share = cards["Channel"].value_counts(normalize=True) * 100
major_channels = set(channel_share[channel_share >= MIN_CHANNEL_SHARE].index.astype(str))
channel_map = {c: (c if c in major_channels else "Other") for c in cards["Channel"].astype(str).unique()}
cards_channel = cards["Channel"].astype(str).map(channel_map)
closed_channel = cards_closed["Channel"].astype(str).map(channel_map)

channel_stats = pd.DataFrame({
    "share": cards_channel.value_counts(normalize=True) * 100,
    "closed_complaints": closed_channel.value_counts(),
    "relief_rate": cards_closed.groupby(closed_channel)["Relief"].mean() * 100,
    "timely_rate": cards.groupby(cards_channel)["Timely"].mean() * 100,
}).sort_values("share", ascending=False).round(1)
print("\n", channel_stats)

channel_order = [c for c in channel_stats.index if c != "Other"] + (["Other"] if "Other" in channel_stats.index else [])
channel_mix = pd.crosstab(cards["Year"], cards_channel, normalize="index")[channel_order] * 100

fig, ax = plt.subplots(figsize=(10, 6))
channel_mix.plot(kind="bar", stacked=True, ax=ax, width=0.7,
                 color=sns.color_palette("Set2", len(channel_order)))
for container in ax.containers:
    ax.bar_label(container, labels=[f"{v:.0f}%" if v >= 4 else "" for v in container.datavalues],
                 label_type="center", fontsize=9)
ax.set_xticklabels(channel_mix.index, rotation=0)
ax.set_ylim(0, 100)
ax.set_xlabel("")
ax.set_ylabel("% of that year's complaints")
ax.set_title("Complaint channel mix by year (2026 is year-to-date)")
ax.legend(title="Channel", loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=len(channel_order))
finish(fig, "q4_channel_mix_by_year")

TAGGED = "Older American / servicemember"
OTHER = "Everyone else"

tag_text = cards["Tag"].astype(str)
closed_tag_text = cards_closed["Tag"].astype(str)
cards_group = tag_text.ne("None").map({True: TAGGED, False: OTHER})
closed_group = closed_tag_text.ne("None").map({True: TAGGED, False: OTHER})

tag_stats = pd.DataFrame({
    "complaints": tag_text.value_counts(),
    "closed_complaints": closed_tag_text.value_counts(),
    "relief_rate": cards_closed.groupby(closed_tag_text)["Relief"].mean() * 100,
    "timely_rate": cards.groupby(tag_text)["Timely"].mean() * 100,
}).sort_values("complaints", ascending=False).round(1)
tag_stats["share"] = (tag_stats["complaints"] / tag_stats["complaints"].sum() * 100).round(1)
print("\n", tag_stats)

group_outcomes = (
    pd.crosstab(closed_group, cards_closed["Company response to consumer"], normalize="index")[outcome_order] * 100
).round(1)
group_outcomes.columns = outcome_names
print("\n", group_outcomes)

relief_by_group = cards_closed.groupby(closed_group)["Relief"].agg(rate="mean", n="size")
p1, n1 = relief_by_group.loc[TAGGED, "rate"], relief_by_group.loc[TAGGED, "n"]
p2, n2 = relief_by_group.loc[OTHER, "rate"], relief_by_group.loc[OTHER, "n"]
gap = (p1 - p2) * 100
margin = 1.96 * ((p1 * (1 - p1) / n1) + (p2 * (1 - p2) / n2)) ** 0.5 * 100
print(f"\nRelief rate, {TAGGED}: {p1 * 100:.1f}% (n={n1:,}) | {OTHER}: {p2 * 100:.1f}% (n={n2:,})")
print(f"Gap: {gap:+.1f} points (approx. 95% interval {gap - margin:+.1f} to {gap + margin:+.1f})")

top8 = top_issues.index[:8]
relief_by_issue = (
    cards_closed[cards_closed["Issue"].isin(top8)]
    .groupby(["Issue", closed_group], observed=True)["Relief"]
    .mean()
    .unstack()[[TAGGED, OTHER]] * 100
)
relief_by_issue["gap"] = relief_by_issue[TAGGED] - relief_by_issue[OTHER]
print("\n", relief_by_issue.reindex(top8).round(1))

issue_share = pd.crosstab(cards["Issue"], cards_group, normalize="columns") * 100
share_plot = issue_share.loc[top8, [TAGGED, OTHER]]
share_plot.index = wrap(share_plot.index, 40)

fig, ax = plt.subplots(figsize=(11, 7))
share_plot.plot(kind="barh", ax=ax, width=0.75, color=["darkorange", "steelblue"])
for container in ax.containers:
    ax.bar_label(container, fmt="%.1f%%", padding=3, fontsize=9)
ax.invert_yaxis()
ax.set_xlabel("% of the group's complaints")
ax.set_ylabel("")
ax.set_title("Top issues: older Americans and servicemembers vs everyone else, 2023-2026")
ax.set_xlim(0, share_plot.to_numpy().max() * 1.15)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2)
finish(fig, "q5_issue_share_by_group")

print(yearly_share.round(1).to_string())