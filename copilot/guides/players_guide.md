# Players Collection Guide

**MongoDB access is read-only.** Query existing records only. Never insert, update, replace, delete, or otherwise mutate MongoDB data, and do not invoke loaders or reload routes. Loader behavior below is descriptive reference only.

## Collection

Database: `fpl_data`

Collection: `players`

Data source: `elements` array from `bootstrap-static/`

Loader behavior (reference only; do not invoke): `POST /reload-players` and `load_bootstrap_data(reload_players_data=True)` delete all existing documents and insert every element.

```python
from utils.mongodb_conn import get_fpl_db

players = get_fpl_db().players
```

MongoDB adds `_id: ObjectId` to each imported API element. The original FPL element ID remains in `id`.

## Fields

Identity and team:

- `id`: FPL player element ID
- `first_name`, `second_name`, `web_name`
- `team`: numeric FPL team ID
- `team_code`: team code
- `element_type`: `1` GKP, `2` DEF, `3` MID, `4` FWD

Selection and cost:

- `now_cost`: cost in tenths of GBP millions
- `selected_by_percent`, `transfers_in_event`, `price_change_percent`
- `status`, `chance_of_playing_next_round`, `news`

Current score and performance:

- `total_points`, `event_points`, `form`
- `minutes`, `goals_scored`, `assists`, `goals_conceded`
- `clean_sheets`, `yellow_cards`, `red_cards`, `bonus`, `bps`
- `starts`, `influence`, `creativity`, `threat`, `ict_index`
- `expected_goals`, `expected_assists`, `expected_goal_involvement`
- `defensive_contribution`

The complete imported document is the API element object and may contain additional fields. Numeric strings such as `form`, `selected_by_percent`, `expected_goals`, and `price_change_percent` may require explicit conversion before numeric comparisons.

## Basic queries

Find a player by FPL element ID:

```python
player = players.find_one({"id": 115})
```

Find a player by exact first and second name:

```python
query = {
    "$and": [
        {"first_name": "Bryan"},
        {"second_name": "Mbeumo"},
    ]
}
player = players.find_one(query)
```

Find a player by common name fragments:

```python
matches = list(players.find({"second_name": {"$regex": "^Mbe", "$options": "i"}}))
```

Use fragment matches only to present candidates and ask the user to confirm; do not select a player based only on a partial match.

Print all players:

```python
for player in players.find():
    print(player["first_name"], player["second_name"])
```

Count players:

```python
print(players.count_documents({}))
```

## Team filters

Find by numeric team ID:

```python
arsenal_players = list(players.find({"team": 1}))
```

Find by an FPL team code (use an actual code from `teams`):

```python
team_code = 1
for player in players.find({"team_code": team_code}):
    print(player["first_name"], player["second_name"])
```

Resolve the team code from `teams` first:

```python
from utils.mongodb_conn import get_fpl_db

db = get_fpl_db()
team = db.teams.find_one({"name": "Arsenal"})
for player in db.players.find({"team_code": team["code"]}):
    print(player["first_name"], player["second_name"])
```

The project utility `get_all_players_for_team(team_name)` does this lookup through `get_team_code_for()`.

## Position filters

Players by FPL element type:

```python
goalkeepers = list(players.find({"element_type": 1}))
defenders = list(players.find({"element_type": 2}))
midfielders = list(players.find({"element_type": 3}))
forwards = list(players.find({"element_type": 4}))
```

One query for outfield players:

```python
outfield = list(players.find({"element_type": {"$in": [2, 3, 4]}}))
```

## Performance and points

Highest total-points players:

```python
for player in players.find().sort("total_points", -1).limit(20):
    print(player["web_name"], player["total_points"])
```

Players with at least 100 points:

```python
for player in players.find({"total_points": {"$gte": 100}}):
    print(player["web_name"], player["total_points"])
```

Combine point and goals-conceded filters, matching the test code:

```python
query = {
    "$and": [
        {"total_points": {"$gte": 20}},
        {"goals_conceded": {"$lte": 10}},
    ]
}
for player in players.find(query):
    print(player["first_name"], player["second_name"])
```

Players with at least 10 goals and 5 assists:

```python
for player in players.find({
    "$and": [
        {"goals_scored": {"$gte": 10}},
        {"assists": {"$gte": 5}},
    ]
}):
    print(player["web_name"])
```

## Availability and selection

Available/likely to play:

```python
available = list(players.find({"status": "a"}))
```

Unavailable or doubtful players:

```python
doubtful = list(players.find({"status": {"$in": ["d", "i", "u", "n"]}}))
```

Players with selected-by percentage above 20 (convert in memory; omit missing or malformed values):

```python
for player in players.find():
    try:
        selected_by_percent = float(player.get("selected_by_percent"))
    except (TypeError, ValueError):
        continue

    if selected_by_percent > 20:
        print(player["web_name"], selected_by_percent)
```

For reliable numeric sorting/comparison of `form`, `selected_by_percent`, `expected_goals`, or `price_change_percent`, convert those strings to float/int in Python in memory; do not write normalized values back to MongoDB.

## Projection and sorting

Compact player summary:

```python
cursor = players.find(
    {},
    {
        "_id": 0,
        "id": 1,
        "first_name": 1,
        "second_name": 1,
        "team": 1,
        "element_type": 1,
        "now_cost": 1,
        "total_points": 1,
    },
).sort("total_points", -1)

print(list(cursor))
```

Most expensive available players:

```python
for player in players.find({"status": "a"}, {"web_name": 1, "now_cost": 1, "_id": 0}).sort("now_cost", -1).limit(20):
    print(player)
```

## Join to player stats

FPL player element ID links `players.id` to `player_stats.id`:

```python
player = players.find_one({"id": 115})
stats = (
    get_fpl_db().player_stats.find_one({"id": player["id"]})
    if player
    else None
)
```

Do not join using MongoDB `_id`; both collections generate independent ObjectIds.
