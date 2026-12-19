# MongoDB Storage Guide

## Connection and database

The project uses PyMongo and a local MongoDB instance:

```python
from pymongo import MongoClient

CONNECTION_STRING = "mongodb://localhost:27017/"
client = MongoClient(CONNECTION_STRING)
db = client.fpl_data
```

`utils/mongodb_conn.py` exposes cached helpers:

- `get_client()` returns the shared `MongoClient`.
- `get_fpl_db()` returns `client.fpl_data`.
- `test_connection()` lists databases and collections.

No authentication, TLS, Atlas URI, database name environment variable, or MongoDB collection/index setup is implemented in the reviewed code.

MongoDB database: `fpl_data`

Collections created or used by the loaders and utilities:

| Collection | Source endpoint | Loader behavior |
|---|---|---|
| `teams` | `bootstrap-static/` `teams` array | Replace all team documents |
| `players` | `bootstrap-static/` `elements` array | Replace all player documents |
| `fixtures` | `fixtures/` response array | Replace all fixture documents |
| `player_stats` | `element-summary/{player_id}/` for every stored player | Replace all player-stat documents |

## `teams`

The `teams` loader deletes every existing team (`delete_many({})`) and inserts the `teams` array from `bootstrap-static/` with `insert_many()`.

Typical documents are the API team objects. Important fields include:

- Identity: `id`, `name`, `short_name`, `code`
- Strength: `strength_overall_home`, `strength_overall_away`, `strength_attack_home`, `strength_attack_away`, `strength_defence_home`, `strength_defence_away`
- Season totals: `played`, `win`, `draw`, `loss`, `points`, `position`
- API fields not listed above remain when they are present in the bootstrap response

MongoDB adds an `_id` ObjectId unless the API document supplies no `_id` (it normally supplies none).

## `players`

The `players` loader deletes every existing player (`delete_many({})`) and inserts the `elements` array from `bootstrap-static/` with `insert_many()`. The loader has an explicit opt-in flag:

```python
load(reload_teams_data=False, reload_players_data=False)
```

The project currently calls `load(reload_teams_data=True)` in `main()`, so the team reload is enabled but the player reload is disabled in that default entry point. The FastAPI route `POST /reload-players` calls `load(reload_players_data=True)`, and `POST /reload-teams` calls `load(reload_teams_data=True)`.

Player documents retain the FPL element fields. Key fields used by project code include:

- Identity/club/position: `id`, `first_name`, `second_name`, `team`, `team_code`, `element_type`
- UI name: `web_name`
- Cost/status: `now_cost`, `status`, `news`, `chance_of_playing_next_round`
- Selection/points: `selected_by_percent`, `total_points`, `event_points`, `form`
- Performance: `minutes`, `goals_scored`, `assists`, `goals_conceded`, `clean_sheets`, `bonus`, `bps`
- Analytics: `expected_goals`, `expected_assists`, `defensive_contribution`

The API's element type is `1` GKP, `2` DEF, `3` MID, or `4` FWD.

No player projection is applied when loading. MongoDB stores the API objects intact.

## `fixtures`

The fixtures loader calls `fixtures/`, deletes every existing fixture, and inserts each returned fixture separately with `insert_one()`. It does not use `insert_many()` and does not add a loader-specific field.

Stored fields include:

- `id`, `event`, `kickoff_time`
- `team_h`, `team_a`
- `team_h_score`, `team_a_score`
- `team_h_difficulty`, `team_a_difficulty`
- `started`, `finished`, `minutes`
- Nested `stats`

Each top-level MongoDB fixture receives an added `_id` ObjectId.

## `player_stats`

The player statistics loader:

1. Reads all player documents from `fpl_data.players`.
2. Deletes every existing `player_stats` document.
3. For every player, calls `element-summary/{player.id}/`.
4. Adds `stats["id"] = player["id"]`.
5. Inserts the complete returned object with `insert_one()`.

Each stored document contains:

- Project-added `id`: the FPL player element ID
- `fixtures`: remaining fixtures for that player
- `history`: match records for the current season
- `history_past`: records for earlier seasons

The loader's main entry function is a test:

```python
# reload_player_stats() is commented out
get_player_stats_from_name("Bryan Mbeumo")
```

So `main()` presently fetches and prints Bryan Mbeumo's stats rather than reloads the collection.

## Replacement and caching behavior

The loaders use full replacement, not merge/upsert:

| Action | Implementation |
|---|---|
| Replace teams | `delete_many({})`, then `insert_many(teams)` |
| Replace players | `delete_many({})`, then `insert_many(players)` |
| Replace fixtures | `delete_many({})`, then one `insert_one()` per fixture |
| Replace player stats | `delete_many({})`, then one `insert_one()` per player |

Utility reads are cached in-process with `functools.lru_cache`:

- `get_teams`, `get_team_names`, `get_team_codes`, and `get_team_code_for()` cache team lookups.
- `get_all_players_for_team()` is cached.
- `get_player()`, `get_player_id()`, and `get_all_players()` are not cached.
- Reloading teams through FastAPI clears the `get_teams` and `get_team_codes` caches.

## Project query usage

The team utilities show the project's MongoDB patterns:

```python
db.teams.find({}, TEAMS_DISPLAY_PROJECTION)
db.teams.find()
db.teams.find_one({"name": "Arsenal"})
db.players.find({"team_code": team_code})
db.players.find_one({
    "$and": [
        {"first_name": first_name},
        {"second_name": second_name},
    ]
})
db.players.find()
```

`TEAMS_DISPLAY_PROJECTION` includes names, points, position, and all four attack/defence overall strength fields while excluding `_id`.

## Operational caveats

- Each reload deletes old records before insertion, so insertion interruption can leave a partially/fully empty collection.
- There is no retry, duplicate-key strategy, schema validation, or index management.
- Fixture and player-stat loaders fetch and store a live snapshot at execution time.
- Stored player stats contain separate current-season and historical-season data in a nested document; they are not flattened into one row per statistic.
- Player stats are matched by FPL element `id`, while MongoDB also maintains an `_id` ObjectId.
- Tests and utilities use `localhost:27017`; no fallback or override is configured.
