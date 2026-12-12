# GameRank — iPhone Game Chart Intelligence

GameRank tracks public iPhone game charts in two App Store markets:

1. United States — Games / Top Free and Top Paid
2. China mainland — Games / Top Free and Top Paid

Google Play is intentionally out of scope. Both markets use the same storefront family, device class, category, and chart types, making the comparison methodology more consistent.

## What the project measures

- App Store chart position (rank), not downloads, active players, revenue, or market share.
- Daily snapshots for Top Free and Top Paid charts.
- Day-over-day movement only when the previous calendar day's real snapshot exists. If that day is missing, the UI says so instead of comparing against an older date.
- Search, rank sorting, market/date/chart selection, game details, and rank history sparklines.
- Seven-day coverage is counted from actual calendar dates. Missing dates are not interpolated, backfilled from today's ranking, or represented as zero.

## Data source and collection

### Apple App Store RSS

- Public Apple RSS feed, country storefront `us` or `cn`.
- Games category (genre ID `6014`), Top Free and Top Paid, limit 100.
- Collector: `scripts/collect.py`.
- Current snapshots: `data/latest-us.json`, `data/latest.json`.
- Historical snapshots: `data/history-us.json`, `data/history.json`.
- Each current snapshot records the endpoint, storefront, device, category, chart type, fetch time, feed update time, entry count, and SHA-256 digest.
- US historical Top Free and Top Paid backfill: `scripts/backfill_us_app_store_history.py`, using PastCharts monthly archives. Only dates with verified rows are imported; recent coverage in the source is sparse, so this does not guarantee a complete seven-day series. Those dates are explicitly labelled with PastCharts provenance; new daily observations are collected from Apple RSS.
- Reuse of Apple data remains subject to Apple's applicable terms. PastCharts attribution is included when its archive is used.

## Historical source audit

- See [docs/SOURCE_AUDIT.md](docs/SOURCE_AUDIT.md) for the free-source, coverage and reuse-rights audit.
- AppWinners publishes daily archives for all four requested iPhone Games charts and currently lists 2026-12-07 through 2026-12-12. Combined with GameRank's own Apple RSS snapshot for 2026-12-13, source-level observations exist for all seven dates from 2026-12-07 through 2026-12-13. AppWinners' terms allow quoting individual ranks with a link but do not clearly authorize bulk republication, so GameRank links to the original archive pages rather than mirroring the full charts; its internal data files still show only 2/7 days for each chart.
- Original archives: [US Top Free](https://appwinners.eu/charts/ios/us/free/games/archive) · [US Top Paid](https://appwinners.eu/charts/ios/us/paid/games/archive) · [China Top Free](https://appwinners.eu/charts/ios/cn/free/games/archive) · [China Top Paid](https://appwinners.eu/charts/ios/cn/paid/games/archive).

## Automation

GitHub Actions workflow: `.github/workflows/gamerank-daily.yml`.
- Scheduled daily at 15:30 UTC; can also be started manually.
- Runs unit and frontend syntax tests.
- Collects both chart types for both markets.
- Backfills recent US App Store Top Free archive dates where available.
- Keeps up to 90 dated snapshots per market.
- A missing/invalid source date is skipped; it is never fabricated.

## Validation

```bash
python -m unittest discover -s tests -v
python scripts/collect.py
python scripts/backfill_us_app_store_history.py
```

## Website

https://xj200488-sys.github.io/GameRank/

## Limitations

- China mainland history starts accumulating from the first successful automated collection; no missing past dates are invented.
- US Top Free and Top Paid history can be backfilled from PastCharts monthly archives where rows are available. China mainland history accumulates from the project's own daily Apple RSS collection.
- Storefront charts are relative rankings, not direct measures of demand. Rank #1 in one market does not imply the same number of downloads as rank #1 in another.
- App metadata and artwork are displayed as references to App Store entries. GameRank is independent and is not affiliated with Apple.


## Product features

- Movement filters for rising, falling, new entries, and unchanged games.
- Per-game best / worst observed rank and real sample count.
- Seven-day coverage calendar for the selected market and chart.
- Source timestamps and SHA-256 digest shown with the selected snapshot.
- CSV export for the selected chart date.
- Manual refresh for the static JSON snapshots.

## Project documentation

- [Product specification and roadmap](docs/PRODUCT_SPEC.md)
- [Data source, integrity, and rights policy](docs/DATA_POLICY.md)
- [One-minute evaluation demo script](docs/DEMO_SCRIPT.md)

## Quality checks

The project includes Python unit tests, front-end JavaScript syntax checks, static data-integrity checks, and Playwright browser smoke tests for the US / China storefront and free / paid chart flows.

Run locally:

\`\`\`bash
python -m unittest discover -s tests -v
python scripts/quality_test.py
python -m pip install playwright
python -m playwright install chromium
python scripts/browser_test.py
\`\`\`
