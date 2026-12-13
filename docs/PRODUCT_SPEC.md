# GameRank — Product Specification

## Product purpose
GameRank is an evidence-led dashboard for the United States iPhone App Store Games charts: Top Free and Top Paid. Each chart displays up to 20 ranked games.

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
- Sort and filter by rank movement.
- Expand a game to inspect observed rank history.
- Inspect recent seven-calendar-day coverage and source provenance.
- Export the selected snapshot to CSV.

## Data model
A daily snapshot contains date, timezone-aware update time, US market metadata, free and paid arrays, and separate provenance for each chart. Each app entry includes stable App Store ID, rank, display name, developer, App Store URL, artwork URL when available, and category.

## Architecture
Apple App Store RSS -> Python collector -> validation / retry / SHA-256 -> daily JSON snapshots -> GitHub Actions commit -> GitHub Pages static UI.

## Success criteria
- Two chart views: Top Free and Top Paid.
- Each accepted chart has at least 10 valid games.
- Date selector lists only real snapshot dates.
- Previous-day movement appears only when the previous calendar day's snapshot exists.
- Data date, update time, and source are visible.
- Missing dates are identified; no synthetic history is used.
- Workflow runs tests, collects both charts, and commits snapshots.
- Documentation explains source, method, date range, update process, AI assistance, and unfinished items.

## Known gap
At the 2026-12-13 audit, the latest seven calendar dates are not continuous. The seven-day requirement remains open until seven consecutive genuine daily snapshots exist or a historical source with suitable reuse permission and verifiable records is approved.
