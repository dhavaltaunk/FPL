---
name: fpl-api-lookup
description: Look up Fantasy Premier League data from the official API, select the appropriate endpoint, and interpret its response and status.
---

# FPL API lookup

Use this skill when a data lookup needs current FPL API data, endpoint selection, or interpretation of API responses. The complete endpoint inventory, response fields, examples, errors, and reference-check context are in [api_guide.md](../../guides/api_guide.md); treat that guide as the canonical detailed reference and consult it rather than guessing undocumented shapes.

**MongoDB access is read-only.** Never insert, update, replace, delete, or otherwise mutate MongoDB data, or invoke a loader/reload route. Use API responses in memory and report when historical data is unavailable rather than persisting snapshots.

## Lookup procedure

1. Select the endpoint that matches the requested data. Use `bootstrap-static/` for the current player, team, and gameweek catalogs; `fixtures/` for matches; `element-summary/{player_id}/` for an individual player's fixtures and season histories; `event/{gw}/live/` for live gameweek stats; `entry/{manager_id}/...` for manager data; and `leagues-classic/{league_id}/standings/` for classic league rankings.
2. Resolve player, team, gameweek, manager, and league identifiers from API data where possible. Do not confuse an FPL numeric ID with a MongoDB ObjectId.
3. Make requests server-side with the project HTTP helper in `utils/official_fpl_endpoint.py`, or an equivalent HTTP client. Browser `fetch()` is not supported by the API's CORS configuration. Include a User-Agent, use a timeout, and cache/pause requests courteously. Cache `bootstrap-static/` for no more than its five-minute cache lifetime.
4. Check HTTP status and response shape before interpreting data. An HTTP 200 response can still mean unauthenticated identity (`me/` returns a null player); authenticated-only endpoints return 403 without login, and unknown or not-yet-available resources can return 404.
5. Treat API values using their documented units and types: prices are tenths of a million GBP, and fields such as `form`, `selected_by_percent`, and expected-goal metrics can be numeric strings. Convert before numeric operations.
6. Treat API data as current state, not historical snapshots. Historical prices, ownership, or price-change progression are unavailable unless already present in a read-only source. Check `event-status/` before calling a gameweek final; bonus and league updates may still be pending.

## Related lookup references

- [players_guide.md](../../guides/players_guide.md) for querying cached player documents.
- [player_stats_guide.md](../../guides/player_stats_guide.md) for player match history and remaining fixtures.
- [fixtures_guide.md](../../guides/fixtures_guide.md) for stored match data and team/gameweek filters.
- [teams_guide.md](../../guides/teams_guide.md) for team records and player-to-team joins.
- [mongodb_storage_guide.md](../../guides/mongodb_storage_guide.md) for data loading, storage behavior, and operational caveats.
