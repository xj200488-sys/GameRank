# GameRank — Mobile Game Chart Intelligence

GameRank tracks public free-game charts across three storefronts:

1. United States — Apple App Store, Games / Top Free
2. United States — Google Play, Games / Top Free
3. China mainland — Apple App Store, Games / Top Free

## What the project measures

- Storefront chart position (rank), not downloads, active players, revenue, or market share.
- Daily snapshots and day-over-day rank movement where a previous real snapshot exists.
- Cross-store comparison for same-named games in the US. Matching is heuristic and may miss region-specific titles or naming variants.
- Seven-day coverage is reported only when seven actual dated snapshots exist. Missing dates are not interpolated, backfilled from today's ranking, or represented as zero.

## Data sources

### Apple App Store (US and China mainland)
- Apple public RSS Games feeds, Top Free, limit 100, genre 6014.
- Collector: \`scripts/collect.py\`.
- Current and history files: \`data/latest-us.json\`, \`data/history-us.json\`, \`data/latest.json\`, \`data/history.json\`.
- These snapshots are first-party public feed observations; availability and reuse remain subject to Apple's applicable terms.

### Google Play (United States)
- PastCharts daily archive, Google Play / US / Top Free / Games.
- Collector: \`scripts/collect_google_play.py\`.
- Current and history files: \`data/latest-google-play-us.json\`, \`data/history-google-play-us.json\`.
- PastCharts documents free daily JSON/CSV downloads and asks reusers to credit PastCharts with a link. Its permission covers its own collection/organization; Google Play rankings and app metadata remain subject to Google's terms and their owners' rights. This project credits PastCharts and does not claim affiliation with Google.

## Automation

GitHub Actions workflow: \`.github/workflows/gamerank-daily.yml\`.
- Scheduled daily at 15:30 UTC; can also be started manually.
- Apple RSS snapshots are collected for US and China.
- Google Play collector imports the latest seven completed UTC archive dates available from PastCharts and keeps up to 90 real dates.
- A missing or invalid source day is skipped and never replaced with a fabricated record. The workflow reports Google Play import failures after committing any successful Apple snapshots.

## Local validation

\`\`\`bash
python -m unittest discover -s tests -v
python scripts/collect.py
python scripts/collect_google_play.py
\`\`\`

## Website

https://xj200488-sys.github.io/GameRank/

## Important limitations

- Google Play has no official public Top Charts API. Historical Google Play snapshots are provided by PastCharts, not Google.
- China mainland Google Play is not included; the China board is Apple App Store only.
- Historical coverage differs by source. The UI shows the actual dates available and does not imply a full week when fewer than seven snapshots exist.
- A rank is a relative position within a specific store, country, category, chart type, and date. Ranks across stores are not directly equivalent measures of demand.
