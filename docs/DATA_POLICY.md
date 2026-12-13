# GameRank Data Policy

## Approved collection scope

| Market | Platform | Category | Charts | Source |
|---|---|---|---|---|
| United States (us) | iPhone / iOS | Games (genre 6014) | Top Free, Top Paid | Apple App Store RSS |

The collector requests up to 20 entries per chart and rejects a chart with fewer than 10 valid entries. Actual counts are retained; rows are never padded.

## Historical data

Apple RSS provides current chart observations and has no arbitrary historical-date parameter. GameRank saves a snapshot on each successful daily run. The PastCharts importer may add dates only when archive rows exist and pass validation; its recent coverage is sparse. AppWinners archive pages can be linked as references, but their terms do not clearly grant permission to bulk-copy complete charts. Do not import full lists without written permission.

## Missing dates and comparisons

- A missing date is not a zero.
- Today's ranking is never copied into a past date.
- Daily movement requires the previous calendar day's snapshot for the same chart.
- Coverage is calculated independently for Top Free and Top Paid.
- The UI reports real snapshot coverage in the latest seven-calendar-day window.

## Integrity controls

- Retry transient network errors.
- Validate IDs, titles, App Store URLs, duplicate IDs, and chart size.
- Store SHA-256 digest and source provenance.
- Write JSON atomically.
- Retain a bounded 90-day history.

## Rights and attribution

Apple feed URLs and source timestamps are retained for auditability. Public availability is not itself a blanket redistribution license; review applicable provider terms before bulk republishing archive data. PastCharts attribution is retained for imported rows. GameRank is independent and is not affiliated with Apple.
