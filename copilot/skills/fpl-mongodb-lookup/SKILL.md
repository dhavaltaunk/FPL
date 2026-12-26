---
name: fpl-mongodb-lookup
description: Understand the FPL MongoDB database, collections, loaders, replacement and caching behavior, and safe lookup patterns.
---

# FPL MongoDB lookup

Use this skill when a lookup depends on the project's MongoDB layout, data loading, or collection behavior. The canonical reference [mongodb_storage_guide.md](../../guides/mongodb_storage_guide.md) is the authoritative full guide, including loader specifics and operational caveats.

**MongoDB access is read-only.** Only query existing database contents. Never insert, update, replace, delete, or otherwise mutate data, and never invoke data loaders, reload functions, or reload routes. Loader details below are descriptive reference only.

## Database and collections

- The project uses PyMongo and the local MongoDB instance `mongodb://localhost:27017/`; `utils.mongodb_conn` exposes `get_client()` and `get_fpl_db()`.
- The database is `fpl_data`. Collections are `teams`, `players`, `fixtures`, and `player_stats`.
- `teams` and `players` are sourced from the `teams` and `elements` arrays in `bootstrap-static/`. `fixtures` comes from `fixtures/`. `player_stats` is fetched from `element-summary/{player_id}/` for each stored player.
- API document IDs remain in their FPL fields (`id`); MongoDB also adds `_id: ObjectId`. Join related records on the FPL `id`, not `_id`.

## Lookup and refresh rules

1. Use `get_fpl_db()` to access collections for reads only and consult the collection-specific skill for field-level query patterns.
2. Treat stored data as snapshots: fixture and player-stat data reflects the last fetch, and current API data does not provide a historical price/ownership timeline.
3. Loaders perform full replacement by deleting the collection before insertion, not merge/upsert. For fixtures, records are inserted one by one after deletion, so a concurrent lookup or interrupted insertion can see an empty or partial collection. If a team fixture query returns nothing unexpectedly, verify the team's numeric FPL `id` and inspect the observed collection contents. Do not infer that no fixtures exist from one empty result or imply refresh is atomic; if reload status is unknown, report only the observed snapshot and do not initiate or wait for a reload.
4. Know the entry-point behavior as reference only: default `load()` does not reload players; it does reload teams when called by `data_loader/bootstrap_loader.py`'s `main()`. The `POST /reload-teams`, `POST /reload-players`, `POST /reload-fixtures`, and `POST /reload-all` routes trigger reloads and must not be called. The player-stats loader's `main()` currently runs a single-player lookup rather than a collection reload.
5. Be aware that selected utility reads are cached in-process. Team and player loader functions clear all six cached lookup helpers after a reload attempt; the fixture-only loader does not clear them because it does not change the data those helpers cache. See the storage guide for the helper list.
6. Do not assume authentication, TLS, Atlas configuration, environment-variable overrides, schema validation, retry handling, or index management; they are not implemented in the reviewed project.

## Collection references

- [teams_guide.md](../../guides/teams_guide.md)
- [players_guide.md](../../guides/players_guide.md)
- [fixtures_guide.md](../../guides/fixtures_guide.md)
- [player_stats_guide.md](../../guides/player_stats_guide.md)
- [api_guide.md](../../guides/api_guide.md) for source API endpoints, response shapes, and status handling.
