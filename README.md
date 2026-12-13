# GameRank — US App Store Game Charts

GameRank tracks the United States iPhone App Store Games charts: Top Free and Top Paid.

## Assignment scope
- Two charts: Games / Top Free and Games / Top Paid.
- US storefront only; Games genre ID 6014.
- The page displays the first 10 entries from each chart.
- Daily JSON snapshots are saved in the repository.
- Website supports chart switching, date selection, rank movement versus the previous calendar day, and visible data/update timestamps.
- A game marked as newly appearing means it entered the observed Top 10 sample; it does not prove the game was absent from lower ranks.
- GitHub Actions runs the official Apple RSS collector daily; GitHub Pages serves the static site.

## Data sources and collection policy

### Primary source: official Apple RSS (automated)
- US Top Free: https://itunes.apple.com/us/rss/topfreeapplications/limit=10/genre=6014/json
- US Top Paid: https://itunes.apple.com/us/rss/toppaidapplications/limit=10/genre=6014/json

Collector: `scripts/collect.py`  
Latest snapshot: `data/latest-us.json`  
History: `data/history-us.json`

The collector requests exactly 10 entries per chart, retries transient errors, validates app IDs, names, App Store URLs and duplicate IDs, and records source URL, fetch time, feed update time, entry count and SHA-256. JSON files are written atomically. Older archived snapshots are preserved with their original provenance; the page displays only the Top 10.

### Historical records and provenance
Apple RSS provides the current chart, not arbitrary past dates. Historical dates were therefore assembled from explicitly labeled records:
- 2026-12-07 to 2026-12-10: Top Free was manually transcribed from dated AppWinners pages. Top Paid was manually transcribed from ranking lists supplied by the project owner; the AppWinners archive entry point is retained, but those entries do not have date-specific deep links.
- 2026-12-11 to 2026-12-12: previously imported PastCharts daily/monthly archive snapshots. Their original source labels are preserved; they are not Apple RSS data and were not collected by the current daily workflow.
- 2026-12-13: Apple official US RSS for both charts.

No third-party bulk crawler or automated archive downloader is used for ongoing collection. Do not infer missing ranks or reuse today's chart as historical data. If a reliable record cannot be verified, leave the date missing and disclose the gap.

See `docs/MANUAL_HISTORY_GUIDE.md` for the JSON format and safe entry procedure.

## Verified seven-day coverage
The current history file contains both charts with at least 10 rows on every calendar date from **2026-12-07 through 2026-12-13** (7 consecutive days). Coverage is validated by the test suite and recalculated by the page. The seven-day window contains multiple source types; source labels remain visible and are not presented as one uniform Apple-origin dataset.

## Automation
Workflow: `.github/workflows/gamerank-daily.yml`
- Scheduled daily at 15:30 UTC; manual workflow dispatch is also available.
- Runs unit, data-integrity, frontend-contract and browser checks before collection.
- Collects only US Top Free and Top Paid from Apple's official RSS.
- Commits JSON snapshots and retains up to 90 dated snapshots.
- Does not access third-party historical archives.

## Four-view product experience
The interface is organized around four focused views:
1. **Daily Overview** — a date-aware brief with biggest climber/drop, new Top 10 entries, snapshot coverage, the selected-date podium, and a seven-day rank-race chart.
2. **Rankings** — Free/Paid switching, real snapshot-date selection, Top 10 artwork, searchable titles/developers, expandable rank history, source provenance, and CSV export.
3. **Ranking Race** — a seven-calendar-day bump chart with game highlighting, date scrubbing, and replay through actual saved snapshot dates. Missing snapshot dates and out-of-Top-10 observations create gaps; replay is not live or intraday data.
4. **Game Lab** — single-game seven-day trend, observed lifecycle, same-chart two-game comparison, genre observations, and seven-day Top 10 seat summaries.

## Market intelligence modules
The movement and research views also include:
1. **Market movement radar** — compares the selected chart with the previous calendar day's same-chart snapshot; missing dates suspend movement claims.
2. **Competitor comparison** — compares two games from the same selected chart using observed rank, best observed rank, sample count and seven-calendar-day rank traces.
3. **Market opportunity discovery** — compares genre seat counts between available snapshots in the seven-calendar-day window.

These are descriptive Top 10 sample indicators, not estimates of downloads, revenue, user activity or market share. Genre labels are project classifications, not Apple's official taxonomy. Missing snapshots and games outside the Top 10 are shown as gaps, never imputed.

## Tests
Run:
```bash
python -m unittest discover -s tests -v
python scripts/quality_test.py
python scripts/browser_test.py
```

## Website and submission materials
- Website: https://xj200488-sys.github.io/GameRank/
- Assignment report: `docs/ASSIGNMENT_REPORT.md`
- Source audit: `docs/SOURCE_AUDIT.md`
- Chinese one-minute demo script: `docs/DEMO_SCRIPT.md`

Rank is the public store chart position, not downloads, revenue, active users or market share. GameRank is independent and is not affiliated with Apple.
