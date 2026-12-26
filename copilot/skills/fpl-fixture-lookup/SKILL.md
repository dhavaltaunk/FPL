---
name: fpl-fixture-lookup
description: Find FPL fixtures by gameweek, team, status, score, difficulty, and nested match statistics.
---

# FPL fixture lookup

Use this skill for stored match data in `fpl_data.fixtures`. The canonical reference [fixtures_guide.md](../../guides/fixtures_guide.md) documents all stored fields and query examples; consult it for exact nested-stat query shapes.

**MongoDB access is read-only.** Query existing records only. Never insert, update, replace, delete, or otherwise mutate MongoDB data, and do not invoke a fixture loader or reload route.

## Lookup procedure

1. Access the collection with `get_fpl_db().fixtures` from `utils.mongodb_conn`.
2. Identify a fixture by FPL fixture `id`; MongoDB `_id` is a different identifier.
3. Filter by `event` for a gameweek, or by `team_h`/`team_a` for a club's matches. Resolve the team's numeric FPL `id` from `teams`; `team_h` and `team_a` store those IDs, not names, short names, team codes, or MongoDB `_id` values. For all matches involving the team, query `{"$or": [{"team_h": team_id}, {"team_a": team_id}]}`.
4. Interpret `team_h` and `team_a` as home and away FPL team IDs. Use `kickoff_time` to order fixtures chronologically; `event` can be `None` for unassigned matches.
5. Determine fixture state from `started` and `finished`; use those flags, not a separate current-time cutoff, to decide whether a fixture is upcoming, live, or finished. If an unstarted, unfinished fixture has a past `kickoff_time`, report the inconsistent status/time rather than assuming it has started. Scores and elapsed `minutes` may be absent or incomplete before completion. Stored state is only as current as the last fixture reload.
6. Use `team_h_difficulty` and `team_a_difficulty` for the API's side-specific difficulty ratings.
7. Match stats are nested under `stats`: each metric object has `identifier`, plus `h` and `a` lists of `{value, element}` records. Traverse the nested data to extract player contributions; a dotted identifier query alone only establishes that the metric is present.

Fixtures are loaded from `fixtures/` and fully replaced on reload. The loader deletes the collection and reinserts records one at a time, so a lookup during reload can see zero or only some records. If a team lookup is empty or unexpectedly incomplete, verify the resolved FPL team ID and inspect the observed collection contents. A single empty result cannot establish that the team has no fixtures. If reload status is unknown, report only the observed snapshot; do not initiate or wait for a reload. The complete loader behavior and examples are in the canonical guide.

## Related lookup references

- [teams_guide.md](../../guides/teams_guide.md) for team ID/name mapping.
- [player_stats_guide.md](../../guides/player_stats_guide.md) for a player's remaining fixtures and match-by-match history.
- [api_guide.md](../../guides/api_guide.md) for live fixture endpoint options and response fields.
- [mongodb_storage_guide.md](../../guides/mongodb_storage_guide.md) for fixture loading and replacement caveats.
