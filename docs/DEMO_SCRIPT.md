# GameRank — 1-minute Demo Script

## Suggested screen recording

**0–8 seconds — Product overview**
"GameRank tracks iPhone game chart positions in the US and China mainland, with separate free and paid charts."

**8–20 seconds — Market and chart navigation**
Switch US / China mainland, then Top Free / Top Paid. Point out that the selected date list only contains real snapshots for that chart.

**20–32 seconds — Ranking analysis**
Search for a game, sort by upward or downward movement, and filter new entries. Explain that daily movement is calculated only when the previous calendar day's snapshot exists.

**32–43 seconds — Game detail**
Open a game card. Show its observed historical ranks, best and worst observed positions, sample count, and App Store link.

**43–52 seconds — Cross-market comparison**
Show the same-day comparison. Explain that matching uses the Apple app ID, not translated game names.

**52–60 seconds — Data transparency**
Show the seven-day coverage indicators, provenance, and CSV export. State clearly that missing dates are not fabricated and rankings are not download or revenue estimates.

## Evaluation talking points

- Static front end served by GitHub Pages.
- Scheduled data pipeline implemented with GitHub Actions.
- Python collector validates source payloads and writes atomic JSON snapshots.
- Tests cover data integrity, chart validation, and front-end contract.
- Provenance and SHA-256 digests make snapshots auditable.
- Historical coverage is reported honestly and improves as verified daily snapshots accumulate.

## Before recording

1. Open the live site and confirm the latest build is deployed.
2. Select a chart with enough real dates to show a trend; do not imply a full week if coverage is incomplete.
3. Check that the source timestamp and storefront match the selected view.
4. Test CSV export once.
5. Avoid showing a blank comparison as an error: it means there is no same-day snapshot or matching app ID.
