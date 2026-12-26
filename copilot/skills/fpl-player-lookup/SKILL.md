---
name: fpl-player-lookup
description: Find FPL player records in MongoDB by ID, name, team, position, performance, availability, and selection, and join them to detailed stats.
---

# FPL player lookup

Use this skill for lookups against the `fpl_data.players` collection. The canonical reference [players_guide.md](../../guides/players_guide.md) contains the complete field inventory and query examples; consult it for exact query syntax and edge cases.

**MongoDB access is read-only.** Query existing records only. Never insert, update, replace, delete, or otherwise mutate MongoDB data, and do not invoke loaders or reload routes.

## Lookup procedure

1. Access the collection with `get_fpl_db().players` from `utils.mongodb_conn`.
2. Identify players by FPL element `id` or exact first/second name. A carefully scoped name-fragment query may be used only to present candidates for user confirmation; never select a player solely from a fragment match. Keep API `id` distinct from MongoDB `_id`.
3. Filter clubs using numeric `team` IDs or `team_code`; resolve team names and codes from `teams` rather than assuming a code. Filter positions using `element_type`: 1 GKP, 2 DEF, 3 MID, 4 FWD.
4. Use stored current-season fields for totals, form, cost, status, and selection. Numeric strings (including `form`, `selected_by_percent`, expected goals, and price-change percentages) may need conversion before comparisons or sorting.
5. Use projections and sorting/limits when returning compact or ranked results. Preserve clear output fields so the result can be interpreted.
6. For match-by-match or prior-season detail, join to `player_stats` using the shared FPL element `id`, never MongoDB `_id`.

The collection stores the complete imported `elements` API objects, so fields beyond the common examples may be present. The data source, reload behavior, query patterns, and conversion notes are detailed in the canonical guide.

## Related lookup references

- [player_stats_guide.md](../../guides/player_stats_guide.md) for current-season history, prior seasons, and remaining fixtures.
- [teams_guide.md](../../guides/teams_guide.md) for resolving club names, IDs, and codes.
- [api_guide.md](../../guides/api_guide.md) for live endpoint fields and current-state limitations.
- [mongodb_storage_guide.md](../../guides/mongodb_storage_guide.md) for collection population, replacement behavior, and caching.
