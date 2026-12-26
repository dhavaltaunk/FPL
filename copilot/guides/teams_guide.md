# Teams Collection Guide

**MongoDB access is read-only.** Query existing records only. Never insert, update, replace, delete, or otherwise mutate MongoDB data, and do not invoke loaders or reload routes. Loader behavior below is descriptive reference only.

## Collection

Database: `fpl_data`

Collection: `teams`

Data source: `teams` array from `bootstrap-static/`

Loader behavior (reference only; do not invoke): `POST /reload-teams` and `load_bootstrap_data(reload_teams_data=True)` delete all existing documents and insert every returned team.

```python
from utils.mongodb_conn import get_fpl_db

teams = get_fpl_db().teams
```

MongoDB adds `_id: ObjectId` to each imported document. API fields remain unchanged.

## Fields

Common fields include:

- `id`: FPL numeric team ID
- `name`: full club name, for example `Arsenal`
- `short_name`: short club name
- `code`: club code used to join player records through `player.team_code`
- `played`, `win`, `draw`, `loss`, `points`, `position`
- `strength_overall_home`, `strength_overall_away`
- `strength_attack_home`, `strength_attack_away`
- `strength_defence_home`, `strength_defence_away`
- Other API team fields present in the bootstrap response are also stored unchanged

Fixtures refer to teams by this numeric `id` in `fixtures.team_h` and `fixtures.team_a`. Resolve the team ID from this collection before querying fixtures; the team `code`, `short_name`, and MongoDB `_id` are not interchangeable with it.

The project display projection is:

```python
TEAMS_DISPLAY_PROJECTION = {
    "_id": 0,
    "name": 1,
    "points": 1,
    "position": 1,
    "strength_overall_home": 1,
    "strength_overall_away": 1,
    "strength_attack_home": 1,
    "strength_attack_away": 1,
    "strength_defence_home": 1,
    "strength_defence_away": 1,
}
```

## Basic queries

Print every team:

```python
for team in teams.find():
    print(team)
```

Find one team by full name:

```python
arsenal = teams.find_one({"name": "Arsenal"})
```

Find teams by exact short name:

```python
for team in teams.find({"short_name": "ARS"}):
    print(team)
```

Find teams on zero points:

```python
for team in teams.find({"points": 0}):
    print(team["name"])
```

Count teams:

```python
print(teams.count_documents({}))
```

Get a team by numeric FPL ID:

```python
team = teams.find_one({"id": 1})
```

Get a team by MongoDB ObjectId:

```python
from bson.objectid import ObjectId

team = teams.find_one({"_id": ObjectId("...24-character-id...")})
```

## Sorting and filtering

League table, highest points first:

```python
for team in teams.find().sort("position", 1):
    print(team["position"], team["name"], team["points"])
```

Top 10 by points:

```python
for team in teams.find({}, {"name": 1, "points": 1, "position": 1, "_id": 0}).sort("points", -1).limit(10):
    print(team)
```

Teams with at least 10 points:

```python
for team in teams.find({"points": {"$gte": 10}}):
    print(team["name"], team["points"])
```

Teams with a position below/above the table:

```python
top_four = list(teams.find({"position": {"$lte": 4}}).sort("position", 1))
bottom_three = list(teams.find({"position": {"$gte": 18}}).sort("position", 1))
```

## Projection for compact display

```python
from utils.projections import TEAMS_DISPLAY_PROJECTION

teams_list = list(teams.find({}, TEAMS_DISPLAY_PROJECTION))
```

This omits `_id` and returns only the fields in the projection.

## Join-like lookup by club

Map team name to FPL team code:

```python
team = teams.find_one({"name": "Arsenal"})
team_code = team["code"] if team else None
```

Use that code to find the players on the team:

```python
from utils.mongodb_conn import get_fpl_db

db = get_fpl_db()
if team_code:
    for player in db.players.find({"team_code": team_code}):
        print(player["first_name"], player["second_name"])
```

The project utilities implement this with `get_team_codes()` and `get_team_code_for("Man Utd")`; note that utility and API names must match, for example `Man Utd`.

## Existing project queries

```python
teams.find()
teams.find_one({"name": "Arsenal"})
teams.find({"points": 0})
teams.count_documents({})
teams.find_one({"_id": ObjectId("6ad3f9b98f3f5064aa8ec812")})
```

The hard-coded ObjectId above is only an example from `api_testing/queries.py`; it must be replaced with an actual `_id` from this collection.
