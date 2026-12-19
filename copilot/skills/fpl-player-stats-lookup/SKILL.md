---
name: fpl-player-stats-lookup
description: Retrieve and interpret an FPL player's current-season match history, earlier-season totals, and remaining fixtures from MongoDB.
---

# FPL player stats lookup

Use this skill for detailed player match history, prior-season summaries, or remaining fixtures from `fpl_data.player_stats`. The canonical reference [player_stats_guide.md](../../guides/player_stats_guide.md) contains the full document shape, field lists, and query examples; consult it for complete details.

## Lookup procedure

1. Access the collection with `get_fpl_db().player_stats` from `utils.mongodb_conn`.
2. Find a document by FPL player element `id`. MongoDB `_id` is a separate ObjectId and must not be used to join player records.
3. Interpret the nested arrays without assuming they are flattened: `fixtures` contains remaining matches from that player's perspective, `history` contains this-season match rows, and `history_past` contains previous-season summaries.
4. Filter `history` by `round` for a gameweek, and inspect fields such as minutes, points, opponent, and performance metrics. For per-player calculations, retrieve the document and aggregate its rows accurately.
5. For searches across documents, remember that a dotted nested-array condition matches when at least one array element satisfies the condition. Apply additional filtering in Python or use an appropriately scoped MongoDB array query when multiple conditions must match the same row.
6. Filter remaining fixtures using `is_home`, `event`, or `difficulty`; retain the player's perspective when describing home/away and difficulty.
7. Join with `players` via the same FPL `id`; resolve names there when needed.

The collection is loaded from `element-summary/{player_id}/`. Its reload deletes the existing stats before fetching and inserting one complete response per stored player; see the storage guide for operational details.

## Related lookup references

- [players_guide.md](../../guides/players_guide.md) for player identity and current aggregate fields.
- [fixtures_guide.md](../../guides/fixtures_guide.md) for match-level records and fixture stats.
- [api_guide.md](../../guides/api_guide.md) for the source endpoint's response and status behavior.
- [mongodb_storage_guide.md](../../guides/mongodb_storage_guide.md) for loader behavior and storage caveats.
