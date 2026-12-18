# CFPB Credit Card Complaints, 2023-2026

An exploratory analysis of consumer credit card complaints from the U.S. Consumer Financial Protection Bureau (CFPB). The project looks at what people complain about, which companies get the most complaints, how often a complaint ends in relief, and how results differ by issue, channel, and consumer group.

**Tools:** Python 3.12, pandas, matplotlib, seaborn

## Key findings

- **Billing disputes dominate.** About 30% of card-issuer complaints are about a problem with a purchase shown on the statement, far ahead of any other issue. Its share was steady at 27-29% in 2023-2025 and rose to 35.7% in 2026.
- **Complaints about getting a credit card are falling.** They went from 17.3% of complaints in 2023 to 8.8% in 2026.
- **About 29% of complaints end in relief.** Relief means the company gave monetary or non-monetary relief. The rest are closed with an explanation only.
- **Relief depends on the issue.** Fees or interest (37%) and purchase problems (33%) end in relief most often. Closing an account (20%) and trouble using a card (16%) end in relief least often.
- **Relief also depends on the company.** Among the ten largest card issuers, the relief rate ranges from 9% (Barclays) to 52% (Bread Financial). Citi (49%) is about double the 22-24% cluster of Capital One, Synchrony, Chase and American Express.
- **Almost every complaint gets a timely response,** with a timely rate of about 99%.
- **Web is the dominant channel,** at about 91% of complaints, and outcomes barely differ by channel. Relief rates are 27-29% and timely rates 99%+ across Web, Referral and Phone.
- **Older Americans and servicemembers** (tagged complaints) end in relief slightly more often than everyone else: 30.7% vs 28.2%, a gap of 2.5 points. The gap comes from older Americans (33.0%), while servicemembers (27.9%) look like everyone else. Their complaints are also more often about fees or interest (14.6% vs 10.4%) and less often about getting a credit card (9.2% vs 12.2%) or incorrect report information (3.0% vs 5.9%).

## Data

- **Source:** [CFPB Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/)
- **Filter:** product = Credit card, date received 2023-2026
- **Availability:** the data files are not included in this repository because of their size. Request them if needed, or re-create them from the CFPB site using the filters below.
- **Size:** 283,748 complaints after removing duplicates. Of these, 230,308 are card-issuer complaints (the focus of the analysis) and 53,440 (18.8%) are credit bureau complaints, which are excluded (see below).
- **How it was collected:** the search tool caps exports at 100,000 rows, so each year was exported separately (`credit_card_2023.csv` to `credit_card_2026.csv`) and combined. Exports for 2021 and 2022 returned no data, so the analysis starts in 2023.
- **2026 is nearly complete.** The latest complaint in the data is dated December 16, 2026. Trends still use each year's share of complaints, not raw counts, so years of different length stay comparable.

## Cleaning and scope decisions

- **Duplicates** were removed on `Complaint ID`.
- **Unused columns** (`Product`, which is always "Credit card", and `ZIP code`) were dropped.
- **Company names** were trimmed and title-cased, then a short fix list repaired names that title-casing mangles (for example "JPMorgan").
- **Missing values with meaning** were filled: no tag became "None", and no public response became "None provided".
- **Credit bureaus were excluded from the card analysis.** Equifax, TransUnion and Experian account for 53,440 complaints (18.8%). These are filed under credit cards, but about 82% of them are credit report problems (incorrect information, investigation of a dispute, improper use of a report). Their relief rates are also not comparable with card issuers, so including them would distort both the issue and company rankings. Bureau complaints were 23.3% of all complaints in 2023, 29.0% in 2024 and 23.6% in 2025, then fell to 5.3% in 2026, so leaving them in would also create trends that reflect this shift and not card issuer behavior. The data does not explain the 2026 drop.
- **Relief rate** is the share of complaints with a final outcome that ended in monetary or non-monetary relief. "Closed with explanation" counts as no relief. Complaints marked "In progress" or "Untimely response" have no final outcome and are excluded from relief rates.
- **Issues** with fewer than 1,000 closed complaints are left out of the issue comparisons, and **channels** under 2% of complaints are grouped as "Other".

## Questions and results

### 1. What are the most common issues, and are they changing?

![Top issues](figures/q1_top_issues.png)

The most common issues among card issuers are problems with a purchase on the statement (about 30%), other features, terms or problems (about 12%), getting a credit card (about 12%), fees or interest (about 10%) and closing an account (about 8%).

![Issue trends](figures/q1_issue_trends.png)

Problems with a purchase on the statement were steady at 27-29% of each year's complaints in 2023-2025, then rose to 35.7% in 2026. Over the same period, complaints about getting a credit card fell from 17.3% to 8.8%, roughly halving. Fees or interest rose from 9.6% in 2023 to 11-12% in 2024-2026, closing an account stayed between 7% and 9%, and other features, terms or problems drifted down slightly from 13.9% to 12.5%. These five issues together make up 73-75% of complaints every year, so much of the 2026 rise in purchase problems is a shift in mix from getting-a-card complaints. The data does not show why.

### 2. Which companies get the most complaints, and how do they handle them?

![Company outcomes](figures/q2_company_outcomes_stacked.png)

The chart shows how many complaints each company closed and how many ended in relief. Relief rates are Bread Financial 52%, Citi 49%, Bank of America 42%, Goldman Sachs 34%, Wells Fargo 28%, Capital One 24%, Synchrony 23%, American Express 23%, Chase 22% and Barclays 9%.

Capital One, Synchrony, Chase and American Express are close to each other at 22-24%, so small gaps among them should not be read as a ranking. Citi, Bank of America and Bread Financial resolve far more complaints with relief, and Barclays far fewer. Timely response rates are 98-100% for every company.

### 3. How often does a complaint end in relief, and does it depend on the issue?

![Outcomes by issue](figures/q3_outcomes_by_issue.png)

Money-related issues end in relief most often: fees or interest (37%) and problems with a purchase (33%), where most relief is monetary. Account and usability issues end in relief least often: closing an account (20%), struggling to pay the bill (18%) and trouble using a card (16%). Credit-report issues and applications (getting a credit card) end in relief mostly in non-monetary form.

### 4. Which channel is most common, and which gets the best outcomes?

![Channel mix](figures/q4_channel_mix_by_year.png)

Web accounts for about 90% of card-issuer complaints in every year (90% in 2023, 89% in 2024, 91% in 2025, 92% in 2026). Referral (complaints routed from other agencies) and phone are the next largest channels, each at roughly 2-6% depending on the year, with phone shrinking from 6% in 2023 to under 4% in 2025 and 2026. The remaining channels are each under 2% of complaints and are grouped as "Other". The chart shows each channel's share of that year's complaints.

No channel stands out on outcomes. Relief rates are Web 28.7%, Referral 27.0%, Phone 29.2% and Other 28.9%, within about two points of each other, and timely rates are 99.3% to 99.6% for all of them. The channel a person uses does not seem to matter much for how a complaint ends. Referral has the lowest relief rate, which may reflect how those complaints are handled, but the gap is small.

### 5. What do complaints from older Americans and servicemembers look like?

![Issue shares by group](figures/q5_issue_share_by_group.png)

Complaints tagged as coming from an older American, a servicemember or both are compared with "Everyone else", meaning complaints with no tag (`Tag` is "None"). Each bar is a share of that group's own complaints, so the groups are comparable even though the tagged group is smaller (about 18% of card-issuer complaints). Tagged complaints are more concentrated in fees or interest and purchase problems, and less in getting a credit card and incorrect report information.

Relief rates by tag are Older American 33.0% (19,587 complaints), Both 31.2% (4,784), Servicemember 27.9% (17,573) and no tag 28.2% (188,364). Timely rates are 99.1% to 99.3% for every group.

Combining the three tags, 41,944 complaints (18.2%) are tagged. Their relief rate is 30.7% against 28.2% for everyone else, a gap of 2.5 points (approximate 95% interval: +2.0 to +3.0). The difference is mostly in monetary relief (20.4% vs 16.8%), and explanation-only outcomes are slightly lower (69.3% vs 71.8%).

The gap is not just a result of the different issue mix. Within the top eight issues, tagged complaints have a higher relief rate in five of them, by 2.6 to 5.1 points (purchase problems, fees or interest, closing an account, payment problems and incorrect report information), and are within one point of everyone else in the other three. The overall gap comes from older Americans: servicemember complaints end in relief about as often as untagged ones.

The gap is small, so it should be read as a modest difference in outcomes and not as evidence of how either group is treated. The data shows what happened, not why, and the interval treats complaints as independent, which they are not quite, so it is a rough guide.

## Recommendations

These are suggested actions based on the patterns above. The data shows outcomes, not causes, so each one is a starting point to investigate and not a proven fix.

1. **Make billing disputes the first priority.** Problems with a purchase on the statement are about 30% of card-issuer complaints and reached 35.7% in 2026, and only about a third of them end in relief. Issuers and regulators should look first at how disputes are investigated and how clearly their status is communicated.
2. **Treat fees and interest complaints as a prevention opportunity.** They have the highest relief rate (37%), mostly monetary, which suggests many are settled by reversing a charge. Clearer fee disclosure and proactive refunds for common errors could stop these complaints before they are filed. Complaints from older Americans and servicemembers are more often about fees or interest (14.6% vs 10.4%), so notices to those customers deserve extra attention.
3. **Explain more up front where complaints end with an explanation only.** For trouble using your card, struggling to pay your bill and closing an account, 80-84% of complaints end with no relief. Clearer in-app guidance, hardship options and account-closing information could resolve these before they become complaints.
4. **Benchmark the companies at both ends of the relief range.** Bread Financial (52%), Citi (49%) and Bank of America (42%) resolve far more complaints with relief than Barclays (9%) or the 22-24% group of Capital One, Synchrony, Chase and American Express. Companies at the low end should check whether the gap comes from how they handle complaints or from the kind of complaints they receive, which this analysis cannot separate.
5. **Consumers can pick any channel.** Relief rates are 27-29% whether a complaint comes in through the web, a referral or the phone, so the most convenient channel is fine. Complaints about fees, interest and purchases are the most likely to end in relief, so include the specific charge and date.
6. **Check how complaints are classified.** About 53,000 complaints (18.8%) against credit bureaus are filed under credit cards but concern credit reports, and their share fell from 29.0% in 2024 to 5.3% in 2026. Analysts should separate them, and the 2026 change should be checked (a real decline or a change in how complaints are recorded) before reading trends.

### Next steps for the analysis

- Adjust company complaint volume for size, using customer counts or card balances.
- Check whether the gaps between companies hold within each issue.
- Break the 2026 rise in purchase problems down by sub-issue and company.
- Add complaint narratives, if available, for text analysis.

## Limitations

- **Outcomes show results, not causes.** "Closed with explanation" often means the company investigated and found the charge was valid, so a low relief rate does not mean a complaint was ignored.
- **Volume is not adjusted for company size.** Larger issuers have more cardholders and so get more complaints. The data has no customer counts.
- **The data has no resolution date.** Days between receipt and being sent to the company only measure routing time, so time to resolve a complaint could not be analyzed.
- **Tags are incomplete.** A complaint is only tagged when it can be identified as coming from an older American or servicemember, so some untagged complaints come from people who qualify. This makes the comparison with "Everyone else" conservative.
- **Channel and company differences may partly reflect issue mix.** Differences are described as associations.
- **Complaints are self-reported** and are not a random sample of all consumer experiences.

## How to run

1. Request the yearly CSV exports, or re-create them from the CFPB site, and save them in `data/` as `credit_card_2023.csv`, `credit_card_2024.csv`, `credit_card_2025.csv` and `credit_card_2026.csv`.
2. Create an environment and install the packages:

   ```
   python3.12 -m venv .venv
   source .venv/bin/activate
   pip install pandas matplotlib seaborn
   ```

3. Run the analysis. Figures are saved to `figures/`:

   ```
   python main.py
   ```

## Project structure

```
.
├── data/        yearly CFPB exports (not included, available on request)
├── figures/     charts saved by main.py (included)
├── main.py      cleaning and analysis
└── README.md
```
