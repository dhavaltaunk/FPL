# Player Stats Collection Guide

**MongoDB access is read-only.** Query existing records only. Never insert, update, replace, delete, or otherwise mutate MongoDB data, and do not invoke loaders or reload routes. Loader behavior below is descriptive reference only.

## Collection

Database: `fpl_data`

Collection: `player_stats`

Data source: `element-summary/{player_id}/`

Loader behavior (reference only; do not invoke) for `reload_player_stats()` from `data_loader/player_stats_loader.py`:

1. Reads all documents from `players`.
2. Deletes all existing `player_stats` documents.
3. Calls `element-summary/{id}/` for each player.
4. Adds `id` to the response.
5. Calls `insert_one()` for each complete response.

```python
from utils.mongodb_conn import get_fpl_db

player_stats = get_fpl_db().player_stats
```

MongoDB adds `_id: ObjectId` to each document. The FPL player element ID is stored in `id`.

## Document shape

Each document has three API arrays plus the project-added ID:

- `id`: FPL element ID; links to `players.id`
- `fixtures`: remaining matches for this player
- `history`: this-season match history
- `history_past`: earlier-season history

The module does not flatten or normalize the API response. It stores `fixtures`, `history`, and `history_past` as nested arrays on the player document.

## `fixtures` array

Each remaining-fixture record commonly includes:

- `id`, `event`, `kickoff_time`
- `team_h`, `team_a`
- `team_h_score`, `team_a_score`
- `is_home`
- `difficulty`
- `finished`, `started`, `minutes`

It represents remaining matches from the player's perspective, including whether the player's club is home and the fixture difficulty for that side.

## `history` array

Each row is a match in the current season. Common fields include:

- `element`, `fixture`, `opponent_team`, `total_points`, `was_home`, `kickoff_time`
- `team_h_score`, `team_a_score`, `round`
- `minutes`, `goals_scored`, `assists`, `clean_sheets`, `goals_conceded`
- `own_goals`, `penalties_saved`, `penalties_missed`, `yellow_cards`, `red_cards`
- `saves`, `bonus`, `bps`, `influence`, `creativity`, `threat`, `ict_index`
- `starts`, `expected_goals`, `expected_assists`, `expected_goal_involvement`
- `value`, `transfers_balance`, `selected`
- `defensive_contribution`

## `history_past` array

Each row is a previous-season summary. Common fields include:

- `season_name`
- `element_code`
- `start_cost`, `end_cost`
- `total_points`, `minutes`
- `goals_scored`, `assists`, `clean_sheets`, `goals_conceded`
- `own_goals`, `penalties_saved`, `penalties_missed`, `yellow_cards`, `red_cards`
- `saves`, `bonus`, `bps`, `influence`, `creativity`, `threat`, `ict_index`
- `starts`, `expected_goals`, `expected_assists`, `expected_goal_involvement`

## Basic queries

Find stats for one FPL player ID:

```python
stats = player_stats.find_one({"id": 115})
```

Find by MongoDB `_id`:

```python
from bson.objectid import ObjectId

stats = player_stats.find_one({"_id": ObjectId("...24-character-id...")})
```

Count player-stat documents:

```python
print(player_stats.count_documents({}))
```

Print all player IDs:

```python
for document in player_stats.find({}, {"id": 1, "_id": 0}).sort("id", 1):
    print(document["id"])
```

## Join with `players`

Find a player by name and then their detailed stats:

```python
db = get_fpl_db()

player = db.players.find_one({
    "$and": [
        {"first_name": "Bryan"},
        {"second_name": "Mbeumo"},
    ]
})

if player:
    details = db.player_stats.find_one({"id": player["id"]})
    print(details)
```

The project utility performs the name lookup via `get_player("Bryan Mbeumo")`, then `get_player_id()` extracts `id`.

## Current-season history

Get all current-season match rows for a player:

```python
document = player_stats.find_one({"id": 115})
history = document.get("history", []) if document else []
print(history)
```

Specific gameweek:

```python
document = player_stats.find_one({"id": 115})
gw = 6
round_rows = [
    row for row in document.get("history", [])
    if row.get("round") == gw
] if document else []
```

Matches with at least 60 minutes:

```python
matches = [
    row for row in document.get("history", [])
    if row.get("minutes", 0) >= 60
] if document else []
```

Matches with a clean sheet:

```python
clean_sheets = [
    row for row in document.get("history", [])
    if row.get("clean_sheets", 0) > 0
] if document else []
```

Aggregate current-season points in Python:

```python
total = sum(row.get("total_points", 0) for row in history)
print(total)
```

## Search across player documents

MongoDB nested-array filters can locate players with a history row meeting a condition:

```python
for document in player_stats.find({
    "history.total_points": {"$gte": 10}
}):
    print(document["id"])
```

This query asks whether the document has at least one history item with 10 or more points.

Find players with a clean-sheet row:

```python
for document in player_stats.find({"history.clean_sheets": {"$gte": 1}}):
    print(document["id"])
```

Find a specific opponent-team ID in history:

```python
opponent_team_id = 1
for document in player_stats.find({"history.opponent_team": opponent_team_id}):
    print(document["id"])
```

## Remaining fixtures

Get remaining fixtures for a player:

```python
document = player_stats.find_one({"id": 115})
remaining = document.get("fixtures", []) if document else []
print(remaining)
```

Filter in Python for home or away:

```python
home_fixtures = [row for row in remaining if row.get("is_home") is True]
away_fixtures = [row for row in remaining if row.get("is_home") is False]
```

Find by nested difficulty:

```python
for document in player_stats.find({"fixtures.difficulty": {"$gte": 4}}):
    print(document["id"])
```

Find by future fixture gameweek:

```python
for document in player_stats.find({"fixtures.event": {"$gte": 7}}):
    print(document["id"])
```

## Past-season history

Get past-season rows:

```python
document = player_stats.find_one({"id": 115})
past = document.get("history_past", []) if document else []
print(past)
```

Find a named season in Python:

```python
season = "2025/26"
row = next((r for r in past if r.get("season_name") == season), None)
print(row)
```

Find documents that have a past-season row for at least 100 points:

```python
for document in player_stats.find({"history_past.total_points": {"$gte": 100}}):
    print(document["id"])
```
