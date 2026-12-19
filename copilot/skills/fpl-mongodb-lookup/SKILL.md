---
name: fpl-mongodb-lookup
description: Understand the FPL MongoDB database, collections, loaders, replacement and caching behavior, and safe lookup patterns.
---

# FPL MongoDB lookup

Use this skill when a lookup depends on the project's MongoDB layout, data loading, or collection behavior. The canonical reference [mongodb_storage_guide.md](../../guides/mongodb_storage_guide.md) is the authoritative full guide, including loader specifics and operational caveats.

## Database and collections

- The project uses PyMongo and the local MongoDB instance `mongodb://localhost:27017/`; `utils.mongodb_conn` exposes `get_client()` and `get_fpl_db()`.
- The database is `fpl_data`. Collections are `teams`, `players`, `fixtures`, and `player_stats`.
- `teams` and `players` are sourced from the `teams` and `elements` arrays in `bootstrap-static/`. `fixtures` comes from `fixtures/`. `player_stats` is fetched from `element-summary/{player_id}/` for each stored player.
- API document IDs remain in their FPL fields (`id`); MongoDB also adds `_id: ObjectId`. Join related records on the FPL `id`, not `_id`.

## Lookup and refresh rules

1. Use `get_fpl_db()` to access collections and consult the collection-specific skill for field-level query patterns.
2. Treat stored data as snapshots: fixture and player-stat data reflects the last fetch, and current API data does not provide a historical price/ownership timeline.
3. Loaders perform full replacement by deleting the collection before insertion, not merge/upsert. A failure during insertion can leave a partial or empty collection; do not imply refresh is atomic.
4. Know the entry-point behavior: default `load()` does not reload players; it does reload teams when called by `main()`. `POST /reload-players` and `POST /reload-teams` explicitly trigger their respective reloads. The player-stats loader's `main()` currently runs a single-player lookup rather than a collection reload.
5. Be aware that selected team utility reads are cached in-process. Reloading teams through FastAPI clears the documented team/name-code caches; not every utility is cached.
6. Do not assume authentication, TLS, Atlas configuration, environment-variable overrides, schema validation, retry handling, or index management; they are not implemented in the reviewed project.

## Collection references

- [teams_guide.md](../../guides/teams_guide.md)
- [players_guide.md](../../guides/players_guide.md)
- [fixtures_guide.md](../../guides/fixtures_guide.md)
- [player_stats_guide.md](../../guides/player_stats_guide.md)
- [api_guide.md](../../guides/api_guide.md) for source API endpoints, response shapes, and status handling.
