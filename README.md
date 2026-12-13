# GameRank — US App Store Game Charts

GameRank tracks the United States iPhone App Store Games charts: Top Free and Top Paid.

## Assignment scope
- Two charts: Games / Top Free and Games / Top Paid.
- US storefront only; Games genre ID 6014.
- Collects exactly 10 entries per chart (Top 10).
- Daily JSON snapshots are saved in the repository.
- Website supports chart switching, date selection, Top 10 rank movement, source and update timestamps.
- A game marked as newly appearing means it entered the observed Top 10 sample; it does not prove the game was absent from lower ranks.
- GitHub Actions runs the official Apple RSS collector daily; GitHub Pages serves the static site.

## Data sources and collection policy

### Primary source: official Apple RSS (automated)
- US Top Free: https://itunes.apple.com/us/rss/topfreeapplications/limit=20/genre=6014/json
- US Top Paid: https://itunes.apple.com/us/rss/toppaidapplications/limit=20/genre=6014/json

Collector: `scripts/collect.py`  
Latest snapshot: `data/latest-us.json`  
History: `data/history-us.json`

The collector requests exactly 10 entries per chart, retries transient errors, validates app IDs, names, App Store URLs and duplicate IDs, and records source URL, fetch time, feed update time, entry count and SHA-256. JSON files are written atomically. Older archived snapshots are preserved as originally recorded; the page displays only the Top 10.

### Missing historical dates: manual single-page entry
Apple RSS provides the current chart, not arbitrary past dates. For a missing date, an operator may open the relevant public historical chart page, manually transcribe only the required Top 10 entries, and add them to `data/history-us.json`. GameRank does not run a third-party bulk scraper or automated archive downloader.

Every manually entered chart must carry provenance identifying it as `manual_single_page_entry`, including the original page URL, the date represented, and the time entered. Do not infer missing ranks or reuse today's chart as historical data. If a reliable page for a date cannot be found, leave that chart missing and explain the gap.

Previously imported PastCharts snapshots remain identifiable by their original provenance; the automated PastCharts backfill has been removed. They are not used for ongoing collection.

See `docs/MANUAL_HISTORY_GUIDE.md` for the JSON format and safe entry procedure.

## Historical coverage status
Coverage is date-specific and must be recalculated from `data/history-us.json`. The latest seven calendar dates are not considered complete until both Free and Paid charts have at least 10 validated entries for every date. The page calculates coverage from both charts together. Missing dates are never fabricated.

## Automation
Workflow: `.github/workflows/gamerank-daily.yml`
- Scheduled daily at 15:30 UTC; manual workflow dispatch is also available.
- Runs unit and frontend tests before collection.
- Collects only US Top Free and Top Paid from Apple's official RSS.
- Commits JSON snapshots and retains up to 90 dated snapshots.
- Does not access third-party historical archives.

## Market intelligence modules

The homepage integrates three analysis modules using only the saved JSON snapshots:

1. **Market movement radar** — compares the selected chart with the previous calendar day's same-chart snapshot; missing dates suspend movement claims. It highlights rank changes, new Top 10 entries, and same-genre upward clusters.
2. **Competitor comparison** — choose two games from the currently selected Free or Paid Top 10 history, keeping both sides on the same chart. It compares the selected date's rank, best observed rank, observed sample count, and seven-calendar-day rank traces for the selected chart.
3. **Market opportunity discovery** — compares genre seat counts between the first available and latest snapshots in the seven-calendar-day window, separately for Free and Paid charts.

These are descriptive Top 10 sample indicators, not estimates of downloads, revenue, user activity, or market share. Genre labels are project classifications, not Apple's official taxonomy. Missing snapshots and games outside the Top 10 are shown as gaps, never imputed. Developer/publisher labels use the App Store artist field as a clue and are not verified corporate-group mappings.

## Tests
Run: `python -m unittest discover -s tests -v` and `python scripts/quality_test.py`.

## Website
https://xj200488-sys.github.io/GameRank/

## Submission materials
- Website link: above.
- Explanation: `docs/ASSIGNMENT_REPORT.md` and `docs/SOURCE_AUDIT.md`.
- One-minute recording: follow `docs/DEMO_SCRIPT.md` and record a walkthrough under 60 seconds.

Rank is the public store chart position, not downloads, revenue, active users or market share. GameRank is independent and is not affiliated with Apple.
