# Zippto Night Owl — Night Delivery Analytics

**End-to-end Data Analytics | Business Intelligence | Unit Economics | A/B Testing**

An end-to-end analytics project evaluating Zippto's midnight-to-4 AM grocery delivery service across Bengaluru, Mumbai, Gurugram and Hyderabad.

The project analyses 16 weeks of order data, evaluates the impact of free delivery through a randomised experiment, measures fully loaded contribution margins, and provides recommendations for profitable night-time growth.

## Live Project

- **Interactive dashboard:** https://zippto-night-owl-rkkrzmbtxbyuz3rgpzb2ap.streamlit.app/
- **GitHub repository:** https://github.com/ruthvik-vr/zippto-night-owl

## Business Problem

Zippto introduced night-time grocery delivery between 00:00 and 04:00 IST and tested free delivery for a randomly assigned group of users.

The business needed to understand:

- Whether night delivery generates sustainable demand.
- How night performance compares with daytime operations.
- Which cities have the weakest night-time economics.
- Whether free delivery increases order frequency.
- Whether increased order frequency translates into higher contribution.

## Project Scope

The analysis covers:

1. Data quality audit and duplicate removal.
2. Timestamp standardisation across IST and UTC sources.
3. City-wise net GMV analysis.
4. Day versus Night performance.
5. Contribution margin and fixed-cost allocation.
6. Customer repeat behaviour and refunds.
7. Randomised experiment analysis.
8. Statistical significance and confidence intervals.
9. Interactive business dashboard.
10. CFO-level business recommendations.

## Key Findings

| Metric | Result |
|---|---:|
| Delivered non-test orders, all 16 weeks | 316,981 |
| Post-launch delivered orders | 173,726 |
| Night order share | 16.89% |
| Night repeat-customer rate | 85.72% |
| Day AOV | ₹575.30 |
| Night AOV | ₹475.08 |
| Day contribution per order | ₹97.17 |
| Night contribution per order | -₹21.52 |
| Night order lift from free delivery | +14.85% |
| Contribution difference per assigned user | -₹12.48 |

## Data Quality and Processing

The raw order dataset contained 340,249 rows.

The cleaning process included:

- Removal of exact duplicate copies.
- Investigation and removal of repeated order IDs.
- Standardisation of city names.
- Conversion of UTC timestamps into IST.
- Exclusion of test orders.
- Separation of delivered, refunded and cancelled records.
- Matching refund records to original delivered orders.

**Final canonical records:** 336,547  
**Duplicate rows removed:** 3,702  
**Delivered non-test orders:** 316,981

## Unit Economics

The supplied cost-sheet assumptions were used:

- Goods gross margin: 22%.
- Packaging: ₹7 per order.
- Night store fixed cost: ₹2,300 per store per operating night.
- Rider costs: based on delivery hour.

Night fixed store costs include all 16 night-enabled stores across 56 operating nights, including zero-order store-nights.

Night variable contribution before fixed store costs was ₹1,429,286.57. After ₹2,060,800 in fixed store costs, total night contribution was -₹631,513.43.

## Free Delivery Experiment

The experiment included 42,000 assigned users:

- Control: 20,902 users.
- Free delivery treatment: 21,098 users.

Night orders per assigned user increased from 0.65013 to 0.74671, a relative lift of 14.85%.

The 95% confidence interval was +10.04% to +19.80%, with a Welch-test p-value of 1.66 × 10⁻¹⁰.

However, variable contribution per assigned user declined:

- Control: ₹40.30.
- Treatment: ₹27.82.
- Difference: -₹12.48.

The experiment therefore demonstrates that higher order frequency does not necessarily translate into higher profitability.

## Business Recommendation

Do not continue blanket free delivery under the observed economics.

Prioritise:

1. Targeted incentives instead of universal fee waivers.
2. Minimum basket thresholds and basket-size improvement.
3. City-specific night operations optimisation.
4. Investigation of night refunds.
5. Monitoring fully loaded contribution and profitable repeat behaviour.

## Technology Stack

- Python
- Pandas and NumPy
- DuckDB and SQL
- SciPy and statistical testing
- Plotly
- Streamlit
- GitHub
- Google Colab

## Dashboard Features

- Overall business performance KPIs.
- City and time-period filters.
- Day versus Night comparisons.
- Weekly trends.
- Unit economics and contribution analysis.
- Repeat customer analysis.
- Experiment impact and statistical results.
- Aggregate data exploration and downloads.

## Data Privacy

The public dashboard uses aggregated analytical datasets rather than customer-level identifiers.

## Project Author

**Vuppu Ruthvik**

Data Analytics Project — India AI Open Round 2

---

**Disclaimer:** This project is an analytical case-study exercise. Recommendations are based on the supplied dataset, cost assumptions and experiment results.
