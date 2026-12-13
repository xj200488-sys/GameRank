# GameRank — US App Store Game Charts

GameRank tracks the United States iPhone App Store Games charts: Top Free and Top Paid.

## Assignment scope
- Two charts: Games / Top Free and Games / Top Paid.
- US storefront only; Games genre ID 6014.
- Requests up to 20 entries per chart; at least 10 valid entries are required.
- Daily JSON snapshots are saved in the repository.
- Website supports chart switching, date selection, rank movement, source and update timestamps.
- GitHub Actions runs the collector daily and commits new snapshots; GitHub Pages serves the static site.

## Data source and collection
Apple public RSS:
- US Top Free: https://itunes.apple.com/us/rss/topfreeapplications/limit=20/genre=6014/json
- US Top Paid: https://itunes.apple.com/us/rss/toppaidapplications/limit=20/genre=6014/json

Collector: scripts/collect.py  
Latest snapshot: data/latest-us.json  
History: data/history-us.json

The collector retries transient errors, validates app IDs, names, App Store URLs, duplicate IDs and chart size, and records source URL, fetch time, feed update time, entry count and SHA-256. JSON files are written atomically.

## Historical coverage status (audited 2026-12-13)
Both charts have 29 archived dates overall. The latest seven calendar dates (2026-12-07 through 2026-12-13) are not continuous: only 2026-12-11 and 2026-12-13 have stored observations. The assignment's continuous seven-day requirement is therefore NOT YET MET. Apple RSS has no arbitrary historical-date parameter. Missing dates are not fabricated; successful daily runs will accumulate real history prospectively. Third-party archives are not bulk-imported unless authenticity and reuse permission are verified.

## Automation
Workflow: .github/workflows/gamerank-daily.yml
- Scheduled daily at 15:30 UTC; manual workflow dispatch is also available.
- Runs unit tests before collection.
- Collects US Top Free and Top Paid.
- Commits JSON snapshots and retains up to 90 dated snapshots.

## Tests
Run: python -m unittest discover -s tests -v

## Website
https://xj200488-sys.github.io/GameRank/

## Submission materials
- Website link: above.
- Explanation: docs/ASSIGNMENT_REPORT.md and docs/SOURCE_AUDIT.md.
- One-minute recording: follow docs/DEMO_SCRIPT.md and record a walkthrough under 60 seconds.

Rank is the public store chart position, not downloads, revenue, active users or market share. GameRank is independent and is not affiliated with Apple.
