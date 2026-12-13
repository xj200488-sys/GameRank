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

## Three-view product experience
The interface is organized around three focused views:
1. **排行榜** — Free/Paid switching, real snapshot-date selection, Top 10 artwork, searchable titles/developers, expandable rank history, source provenance, and CSV export.
2. **排名变化** — biggest climber, biggest drop, new Top 10 entries, and games whose ranks stayed unchanged. Day-over-day movement appears only when the previous calendar day's real snapshot exists.
3. **七日趋势** — select a game from saved history and inspect its seven-calendar-day rank path, with daily rank states and gaps for missing snapshots or out-of-Top-10 observations.

The same Free/Paid selector applies across all three views. Subtle view transitions, staggered ranking-row entrance, cover hover feedback, and animated trend lines improve feedback without adding extra navigation. Reduced-motion preferences are respected.

Advanced market radar, two-game comparison, genre summaries, and market-opportunity modules have been removed from the main experience to keep the product focused. All metrics describe observed Top 10 chart positions only; they are not estimates of downloads, revenue, user activity or market share. Missing snapshots and games outside the Top 10 are shown as gaps, never imputed.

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
