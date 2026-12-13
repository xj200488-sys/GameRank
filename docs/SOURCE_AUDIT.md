# GameRank data-source audit

Audit date: 2026-12-13  
Scope: US iPhone App Store Games — Top Free and Top Paid  
Budget: zero-cost collection

## Approved collection design

| Data need | Method | Automation | Policy |
|---|---|---|---|
| Current daily rankings | Official Apple App Store RSS, US storefront, Games genre 6014 | GitHub Actions daily | Primary source; store endpoint and timestamps |
| Missing historical dates | Manually transcribe a small number of entries from an individual public chart page into JSON | Manual only | No third-party bulk crawler, no archive downloader |
| Existing historical records | Preserve original per-record provenance | No new import | Never relabel old data as Apple RSS or manual |

## Apple official RSS

- Top Free: https://itunes.apple.com/us/rss/topfreeapplications/limit=20/genre=6014/json
- Top Paid: https://itunes.apple.com/us/rss/toppaidapplications/limit=20/genre=6014/json

The endpoints provide the current chart and do not provide an arbitrary historical-date parameter. The collector requests exactly 10 entries per chart and validates identifiers, names, links, duplicate IDs and row counts. Each new chart records its endpoint, retrieval time, feed update time, entry count and SHA-256. Older archived snapshots are preserved as originally recorded; the website displays only the Top 10.

## Manual historical entry

For a missing day, the operator may inspect the original page for that specific date and chart, then manually transcribe the required Top 10 into `data/history-us.json`. This is deliberately a small, human-reviewed process. No automated script downloads third-party archives or scrapes chart pages in bulk.

Each manually entered chart must include:
- `provider`: the page/source name;
- `source_type`: `manual_single_page_entry`;
- `endpoint`: exact original page URL;
- `chart`: Top Free or Top Paid;
- `fetched_at`: when the operator transcribed the page;
- `entry_count` and `sha256`;
- a note that the values were manually transcribed from one dated page.

The represented chart date must be the page's actual date, not the transcription date. Do not fabricate missing rows, dates, app IDs or ranks. See `docs/MANUAL_HISTORY_GUIDE.md`.

## Third-party source policy

AppWinners and other public chart pages can help a human verify a particular dated page. Public visibility does not automatically grant permission to mirror an entire dataset. AppWinners' terms allow linking and quoting individual ranks but do not clearly grant permission to republish bulk chart data; its FAQ also indicates that bulk research access requires contacting the operator. GameRank therefore does not implement an automated AppWinners scraper.

PastCharts had previously been used for some historical snapshots. Its automated monthly archive backfill has now been removed from the workflow and repository. Existing PastCharts records retain their original provider labels and are not represented as Apple RSS data.

## Acceptance checks

1. Every daily automated record points to an Apple RSS endpoint.
2. Every manual record points to a dated source page and is labeled `manual_single_page_entry`.
3. Each chart has at least 10 unique App IDs and unique ranks.
4. Seven-day completion is counted only when both charts are present for all seven dates.
5. If a date cannot be verified, it remains missing and is disclosed in the report.
