# GameRank Data Policy

## Approved current collection scope

| Storefront | Platform | Category | Charts | Primary source |
|---|---|---|---|---|
| United States (us) | iPhone / iOS | Games (genre 6014) | Top Free, Top Paid | Apple App Store RSS |
| China mainland (cn) | iPhone / iOS | Games (genre 6014) | Top Free, Top Paid | Apple App Store RSS |

The collector requests up to 20 entries per chart. The feed may return fewer than 20; the actual count is retained and shown rather than padded. Existing historical archives may contain more rows, but GameRank displays and exports only the first 20 ranked entries.

## Historical archive

The US Top Free backfill script uses the PastCharts daily archive when an archive exists and passes validation. Such records retain provider, source_type, endpoint, timestamp, digest, and an attribution note. This does not establish a general license to redistribute every underlying Apple field.

No equivalent historical source is currently listed for China Top Free / Top Paid. Those series accumulate from successful daily collection unless a source is separately evaluated and approved. PastCharts' published App Store country list currently includes the US but not mainland China. Even in the US, the monthly archive is sparse for the most recent Games dates, so the seven-day target may not be met by backfill.

## Missing dates

- A missing date is not a zero.
- A current chart is never copied into an earlier date.
- A day-over-day movement is calculated only when the previous calendar date exists for the same storefront and chart.
- A chart date selector lists only dates containing actual entries for that chart.
- Coverage is counted independently for each storefront and chart type.

## Integrity controls

- Retry transient source errors.
- Validate app IDs, names, URLs, duplicate IDs, and chart size.
- Store a SHA-256 digest of normalized chart entries.
- Write JSON atomically to avoid partial snapshots.
- Keep a bounded history window.
- Preserve source provenance alongside observations.

## Interpretation limits

App Store charts are relative storefront rankings. They do not reveal exact downloads, revenue, active players, conversion, or market share. A rank in one storefront is not directly equivalent to the same rank in another storefront.

## Rights and attribution

Before adding a new source or republishing historical records, review that provider's terms, attribution requirements, redistribution permissions, rate limits, and retention rules. Public accessibility alone is not proof of permission for commercial reuse. GameRank is independent and is not affiliated with Apple or PastCharts.


## External historical archive verification

AppWinners exposes daily iPhone Games Top Free and Top Paid archives for both US and China mainland. Its terms welcome screenshots and individual rank quotations with a link, but do not clearly grant permission to mirror full 100-row charts. GameRank therefore provides links to the original archives and does not bulk-import those records unless written permission is obtained.

- [US Top Free archive](https://appwinners.eu/charts/ios/us/free/games/archive)
- [US Top Paid archive](https://appwinners.eu/charts/ios/us/paid/games/archive)
- [China Top Free archive](https://appwinners.eu/charts/ios/cn/free/games/archive)
- [China Top Paid archive](https://appwinners.eu/charts/ios/cn/paid/games/archive)

See [SOURCE_AUDIT.md](SOURCE_AUDIT.md) for the 2026-12-13 coverage audit.
