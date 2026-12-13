# GameRank Data Policy

## Approved automated collection scope

| Market | Platform | Category | Charts | Source |
|---|---|---|---|---|
| United States (us) | iPhone / iOS | Games (genre 6014) | Top Free, Top Paid | Apple App Store RSS |

The collector requests exactly 10 entries per chart. It rejects incomplete or oversized responses, validates IDs, titles, App Store URLs and duplicate IDs, and never pads missing rows.

## Historical data and provenance

Apple RSS provides current chart observations and has no arbitrary historical-date parameter. Historical records already stored in the repository retain their original provenance:
- Dec 7–10, 2026: manually entered AppWinners / project-owner-supplied historical lists. Top Paid entries have an archive entry-point URL rather than a date-specific deep link; this limitation is disclosed.
- Dec 11–12, 2026: retained PastCharts daily/monthly archive records.
- Dec 13, 2026: Apple official RSS snapshots.

The current daily workflow does not scrape third-party historical archives and does not run a PastCharts importer. Ongoing automated collection uses Apple RSS only. Manual additions must be limited, human-reviewed, and clearly labeled with the actual provider, source URL or supplied-list note, represented chart date, and entry time.

## Missing dates and comparisons

- A missing date is not a zero.
- Today's ranking is never copied into a past date.
- Daily movement requires the previous calendar day's snapshot for the same chart.
- Coverage is counted separately for Top Free and Top Paid.
- The UI reports real snapshot coverage in the latest seven-calendar-day window.
- A date counts as complete only when both charts contain at least 10 valid entries.

## Integrity controls

- Retry transient network errors.
- Validate IDs, titles, App Store URLs, duplicate IDs, unique ranks, and chart size.
- Store SHA-256 digest and source provenance where available.
- Write JSON atomically.
- Retain a bounded 90-day history.
- CI tests enforce the latest seven calendar dates' dual-chart coverage and unique ranks.

## Rights and attribution

Apple feed URLs and source timestamps are retained for auditability. Public availability is not itself a blanket redistribution license; review applicable provider terms before bulk republishing archive data. PastCharts attribution is retained for imported rows. GameRank is independent and is not affiliated with Apple.
