---
name: fpl-team-lookup
description: Look up FPL club records, league position, points, strength ratings, and related players in MongoDB.
---

# FPL team lookup

Use this skill for club records in `fpl_data.teams` and team-to-player lookups. The canonical reference [teams_guide.md](../../guides/teams_guide.md) contains the full field list, projection, and examples; consult it for exact query details.

## Lookup procedure

1. Access the collection with `get_fpl_db().teams` from `utils.mongodb_conn`.
2. Identify a club by FPL numeric `id`, full `name`, or exact `short_name`. The API `code` is a separate value used by `players.team_code`.
3. For standings, sort by `position` ascending or points descending as appropriate; distinguish the official `position` field from a custom rank inferred from points.
4. Use the `strength_*` values for home/away overall, attack, and defence ratings. These are API-provided ratings, not match results.
5. To find players by club, resolve the team record first and query `players` by `team_code` using that record's `code`. Do not assume a team name is the same as its short name or code.
6. Use `TEAMS_DISPLAY_PROJECTION` from `utils.projections` for the project's compact display fields when appropriate.

Team documents preserve API fields, including fields not enumerated in the guide. The loader replaces all documents from the `teams` array in `bootstrap-static/`.

## Related lookup references

- [players_guide.md](../../guides/players_guide.md) for player queries by team and team-code resolution.
- [fixtures_guide.md](../../guides/fixtures_guide.md) for fixtures involving a team.
- [api_guide.md](../../guides/api_guide.md) for live team data and bootstrap response fields.
- [mongodb_storage_guide.md](../../guides/mongodb_storage_guide.md) for database, loader, cache, and replacement behavior.
