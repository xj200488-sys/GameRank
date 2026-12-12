# GameRank 2.0 — Product Specification

## Product purpose

GameRank is an independent, evidence-led dashboard for observing public iPhone game chart positions in two App Store storefronts:

- United States (us)
- China mainland (cn)

It covers four comparable chart views: Games / Top Free and Games / Top Paid in each storefront, each limited to the top 20 ranked games. The product reports chart position, not downloads, revenue, active users, or market share.

## Product principles

1. **Evidence before completeness.** Missing dates remain missing. Never interpolate, copy current ranks backward, or present estimates as observations.
2. **Comparable scope.** Keep storefront, device class, category, and chart type explicit.
3. **Traceability.** Every snapshot carries its source, endpoint, fetch timestamp, entry count, and SHA-256 digest where supplied.
4. **Honest comparisons.** Day-over-day changes require the previous calendar day's real snapshot. Cross-market comparisons require the same date, chart type, and Apple app ID.
5. **Accessible interaction.** Core functions work on mobile and desktop without a login.

## Current capabilities

- Switch between US and China mainland storefronts.
- Switch between Top Free and Top Paid.
- Browse only dates with actual entries for the selected chart.
- Search by game title or developer.
- Sort by rank, upward movement, or downward movement.
- Filter upward, downward, new-entry, and unchanged games.
- Expand a game to inspect its observed rank history.
- Compare matching app IDs across storefronts on the same date.
- Inspect recent seven-calendar-day coverage and source provenance.
- Export the selected snapshot to CSV.

## Data model

A daily market snapshot contains:

- date: storefront-local collection date (YYYY-MM-DD).
- updated_at: snapshot creation timestamp with timezone.
- market: country, storefront, platform, device, category, and genre ID.
- free: ordered Top Free app entries.
- paid: ordered Top Paid app entries.
- provenance.free / provenance.paid: source metadata for each chart.

An app entry includes its stable App Store ID, display name, developer, App Store URL, artwork URL when available, and category.

## Architecture

    Apple App Store RSS
            |
            v
    Python collector -> validation / retry / SHA-256 -> daily JSON snapshots
            |
            v
    GitHub Actions -> tests -> collection -> backfill attempt -> commit data
            |
            v
    GitHub Pages <- static HTML + JSON data files

The US Top Free and Top Paid monthly archive backfill is a separate, explicitly attributed path. It imports only verified dates actually present in the archive; the archive is not continuous for every chart/date. It does not imply that equivalent historical data is available for the China storefront.

## Success criteria

- Four chart views are available and clearly labelled.
- Every displayed date is backed by a stored source snapshot.
- Invalid, duplicate, or incomplete chart payloads are rejected.
- A failed storefront does not prevent attempting the other storefront.
- The UI never describes a non-consecutive comparison as a one-day change.
- The UI identifies incomplete history and does not fabricate a seven-day series.
- CSV exports include date, market, chart, rank, app ID, title, developer, movement, and source.

## Roadmap

### P0 — Trust and reliability
- Keep daily collection green and inspectable.
- Verify source terms and attribution before expanding historical backfill.
- Improve validation for market metadata, chart size, and provenance.
- Monitor gaps separately for each of the four chart series.

### P1 — Product analytics
- Add longer-window trend summaries after enough real observations exist.
- Add top movers and new-entry views with sample-size caveats.
- Add downloadable data and reproducible methodology.

### P2 — Operational maturity
- Add automated data-quality reports and alerting.
- Add browser-level smoke tests and performance budgets.
- Consider a backend only if static JSON and scheduled collection no longer meet product needs.

## Explicit non-goals

- Google Play, Android, or non-game categories.
- Claims about installs, revenue, player counts, or popularity beyond chart position.
- Synthetic history or rank interpolation.
- Paid data subscriptions before source rights, costs, and user demand are validated.
