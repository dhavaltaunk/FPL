---
name: fpl-fixture-lookup
description: Find FPL fixtures by gameweek, team, status, score, difficulty, and nested match statistics.
---

# FPL fixture lookup

Use this skill for stored match data in `fpl_data.fixtures`. The canonical reference [fixtures_guide.md](../../guides/fixtures_guide.md) documents all stored fields and query examples; consult it for exact nested-stat query shapes.

## Lookup procedure

1. Access the collection with `get_fpl_db().fixtures` from `utils.mongodb_conn`.
2. Identify a fixture by FPL fixture `id`; MongoDB `_id` is a different identifier.
3. Filter by `event` for a gameweek, or by `team_h`/`team_a` for a club's matches. Resolve team IDs/names from `teams` rather than guessing.
4. Interpret `team_h` and `team_a` as home and away FPL team IDs. Use `kickoff_time` to order fixtures chronologically; `event` can be `None` for unassigned matches.
5. Distinguish upcoming, live, and finished fixtures using `started` and `finished`. Scores and elapsed `minutes` may be absent or incomplete before completion. Stored state is only as current as the last fixture reload.
6. Use `team_h_difficulty` and `team_a_difficulty` for the API's side-specific difficulty ratings.
7. Match stats are nested under `stats`: each metric object has `identifier`, plus `h` and `a` lists of `{value, element}` records. Traverse the nested data to extract player contributions; a dotted identifier query alone only establishes that the metric is present.

Fixtures are loaded from `fixtures/` and fully replaced on reload. The complete loader behavior and all examples are in the canonical guide.

## Related lookup references

- [teams_guide.md](../../guides/teams_guide.md) for team ID/name mapping.
- [player_stats_guide.md](../../guides/player_stats_guide.md) for a player's remaining fixtures and match-by-match history.
- [api_guide.md](../../guides/api_guide.md) for live fixture endpoint options and response fields.
- [mongodb_storage_guide.md](../../guides/mongodb_storage_guide.md) for fixture loading and replacement caveats.
