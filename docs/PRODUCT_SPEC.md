# GameRank — Product Specification

## Product purpose
GameRank is an evidence-led dashboard for the United States iPhone App Store Games charts: Top Free and Top Paid. Each chart displays the Top 10.

## Product principles
1. Evidence before completeness: missing dates remain missing.
2. Comparable scope: US storefront, iPhone / iOS, Games category (genre 6014).
3. Traceability: every snapshot carries source, endpoint, fetch timestamp, feed timestamp, entry count, and SHA-256 where available.
4. Honest comparisons: day-over-day movement requires the previous calendar day's real snapshot for the same chart.
5. Accessibility: core functions work on mobile and desktop without login.

## Current capabilities
- Switch between Top Free and Top Paid.
- Browse dates containing real snapshots.
- Search by game title or developer.
- Switch among three focused views: Rankings, Rank Changes, and Seven-day Trends.
- Expand a game to inspect observed rank history.
- Inspect the daily spotlight: biggest climber, biggest drop, new Top 10 entries, and most represented game genre, when comparable snapshots exist.
- Inspect a selected game's seven-calendar-day rank path, with a compact summary of selected-date rank, seven-day best, valid rank days, and data coverage; missing snapshots and out-of-Top-10 days are shown as gaps rather than invented ranks.
- Export the selected snapshot to CSV.
- View the market movement radar and same-chart two-game comparison, both derived from saved snapshots.
- Select from games present in the saved history, not only games in today's Top 10, for seven-day trend inspection.

## Data model
A daily snapshot contains date, timezone-aware update time, US market metadata, free and paid arrays, and separate provenance for each chart. Each app entry includes stable App Store ID, rank, display name, developer, App Store URL, artwork URL when available, and category.

## Architecture
Apple App Store RSS -> Python collector -> validation / retry / SHA-256 -> daily JSON snapshots -> GitHub Actions commit -> GitHub Pages static UI.

## Current historical coverage
The verified latest seven-calendar-day window is 2026-12-07 through 2026-12-13. Both Top Free and Top Paid contain at least 10 rows on each date. The window contains multiple source types: manual AppWinners/project-owner-supplied records (Dec 7–10), retained PastCharts archive records (Dec 11–12), and Apple official RSS (Dec 13). These sources are individually labeled and are not represented as one uniform Apple-origin history.

## Success criteria
- Two chart types: Top Free and Top Paid; three focused product views: Rankings, Rank Changes, and Seven-day Trends.
- Each accepted chart has at least 10 valid games.
- Date selector lists only real snapshot dates.
- Previous-day movement appears only when the previous calendar day's snapshot exists.
- Data date, update time, and source are visible.
- Missing dates are identified; no synthetic history is used.
- Workflow runs tests, collects both charts, and commits snapshots.
- Documentation explains source, method, date range, update process, AI assistance, and unfinished items.

## Known limitations
- Apple RSS is a current-chart feed and cannot independently reconstruct arbitrary past dates.
- Dec 7–10 Top Paid records retain an AppWinners archive entry point rather than date-specific deep links; those rows were manually transcribed from ranking lists supplied by the project owner.
- Dec 11–12 snapshots are historical PastCharts records, not Apple RSS data.
- Rankings do not measure downloads, revenue, active users, or market share.
