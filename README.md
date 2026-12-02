# Where should a Queensland tour operator test a premium holiday offer?

**Pilot on the Gold Coast.** For the year ending December 2025, Brisbane attracted more domestic overnight holiday visitors (3.16 million versus 2.83 million), yet the Gold Coast recorded higher holiday expenditure ($4.22 billion versus $3.74 billion). A ranking by visitor volume alone would put the pilot in a different region.

![Holiday spend per visitor](reports/holiday-yield.svg)

Gold Coast expenditure averaged $1,491 per holiday visitor, 26% above Brisbane. This includes accommodation and other trip expenses. Longer stays or different accommodation costs could explain the gap.

![Holiday share of regional spend](reports/holiday-share.svg)

The Sunshine Coast also depends heavily on leisure travel, but its average spend per holiday visitor was $985. Brisbane has a broader mix, including $1.81 billion in business travel spending. A holiday-only comparison would understate its appeal for a business-events operator.

## Decision and validation

Test a premium itinerary in a small Gold Coast campaign. Compare booking conversion, acquisition cost and gross margin against a comparable Brisbane offer, matching travel dates and channel. Regional spending establishes the case for a test. Pricing, profit and incremental demand require booking-level evidence.

## Research and reproducibility

The IFN619 assignment supplied the regional tourism question. Its ten unique news headlines cannot measure market size. This AI-assisted extension uses Tourism and Events Queensland's Domestic Tourism Statistics Snapshot, year ending December 2025, tables on pages 7–8. The CSV transcribes published estimates in AUD millions and visitor counts. Divide holiday expenditure by holiday visitors for spend per visitor, and by all overnight expenditure for holiday share. Estimates are rounded and aggregate. Comparisons cover three regions and one annual period.

[Official source](https://teq.queensland.com/content/dam/teq/corporate/corporate-searchable-assets/industry/research/dots-and-ivs-uploads/ye-dec-2025/DoTS%20Snaphot%20Year%20Ending%20Dec%202025.pdf) · [Input data](tourism-market.csv) · [Analysis code](market.py)

Run `python3 market.py` to rebuild both charts and the brief. The earlier [headline-screening demo](review-desk.html) explores a separate editorial question.
