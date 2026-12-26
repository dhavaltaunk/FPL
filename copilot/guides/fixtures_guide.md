# Fixtures Collection Guide

**MongoDB access is read-only.** Query existing records only. Never insert, update, replace, delete, or otherwise mutate MongoDB data, and do not invoke loaders or reload routes. Loader behavior below is descriptive reference only.

## Collection

Database: `fpl_data`

Collection: `fixtures`

Data source: `fixtures/`

Loader behavior (reference only; do not invoke): `reload_fixtures()` from `data_loader/fixture_loader.py`, or running the module, deletes all existing fixtures and calls `insert_one()` for each fixture.

```python
from utils.mongodb_conn import get_fpl_db

fixtures = get_fpl_db().fixtures
```

MongoDB adds `_id: ObjectId` to every fixture document. The API fixture `id` remains the FPL fixture ID.

## Fields

- `id`: fixture ID
- `event`: gameweek number
- `kickoff_time`: ISO timestamp
- `team_h`: numeric FPL home team ID
- `team_a`: numeric FPL away team ID
- `team_h_score`, `team_a_score`: goals
- `team_h_difficulty`, `team_a_difficulty`: FPL difficulty values
- `started`, `finished`: status booleans
- `minutes`: current elapsed match minutes
- `stats`: nested match statistics

Finished fixture `stats` contains arrays for:

- `goals_scored`, `assists`, `own_goals`
- `penalties_saved`, `penalties_missed`
- `yellow_cards`, `red_cards`, `saves`, `bonus`, `bps`
- `defensive_contribution`

Each stat has `h` and `a` arrays. Each entry is `{ "value": ..., "element": player_id }`.

Example nested shape:

```json
{
  "stats": [
    {
      "identifier": "goals_scored",
      "h": [{"value": 1, "element": 123}],
      "a": []
    }
  ]
}
```

## Basic queries

Find a fixture by API ID:

```python
fixture = fixtures.find_one({"id": 1})
```

Find a fixture by MongoDB ObjectId:

```python
from bson.objectid import ObjectId

fixture = fixtures.find_one({"_id": ObjectId("...24-character-id...")})
```

Count fixtures:

```python
print(fixtures.count_documents({}))
```

Print all fixtures:

```python
for fixture in fixtures.find():
    print(fixture["id"], fixture["team_h"], fixture["team_a"])
```

## Gameweek queries

Fixtures in a gameweek:

```python
gw = 6
for fixture in fixtures.find({"event": gw}).sort("kickoff_time", 1):
    print(fixture["team_h"], fixture["team_a"], fixture["kickoff_time"])
```

Count fixtures in a gameweek:

```python
print(fixtures.count_documents({"event": gw}))
```

Fixtures not assigned to a gameweek:

```python
for fixture in fixtures.find({"event": None}):
    print(fixture)
```

In MongoDB, this query matches documents where `event` is either explicitly `null` or missing. To match only explicit `null`, also require `event` to exist; use `{"event": {"$exists": false}}` to find documents where it is missing.

Future fixtures:

```python
upcoming = list(fixtures.find({
    "$and": [
        {"started": False},
        {"finished": False},
    ]
}).sort("kickoff_time", 1))
```

Current/future API options are better expressed in the source endpoint, but MongoDB can filter stored state with `started` and `finished`.

These status flags define fixture eligibility here; the query does not require `kickoff_time` to be later than the current time. If an eligible fixture has a past kickoff, report the status/time inconsistency rather than assuming it has started.

## Team queries

All fixtures involving one team:

```python
team_id = 1
for fixture in fixtures.find({"$or": [{"team_h": team_id}, {"team_a": team_id}]}).sort("event", 1):
    print(fixture)
```

`team_h` and `team_a` contain numeric FPL team IDs from `teams.id`. Resolve the ID from the team record first; do not query these fields with a team name, `short_name`, `code`, or MongoDB `_id`.

If this query returns no rows unexpectedly, verify the resolved team ID and inspect the fixture collection before concluding there are no fixtures. The fixture loader deletes all existing records and reinserts them individually, so a lookup during reload can return zero or partial results. If reload status is unknown, report only the observed snapshot; do not initiate or wait for a reload.

All home fixtures:

```python
home = list(fixtures.find({"team_h": team_id}).sort("event", 1))
```

All away fixtures:

```python
away = list(fixtures.find({"team_a": team_id}).sort("event", 1))
```

Resolve team names by joining the collection in application code:

```python
db = get_fpl_db()
team_names = {team["id"]: team["name"] for team in db.teams.find({}, {"id": 1, "name": 1})}

for fixture in fixtures.find({"event": gw}):
    print(team_names[fixture["team_h"]], "-", team_names[fixture["team_a"]])
```

## Fixture status and scores

Finished fixtures:

```python
for fixture in fixtures.find({"finished": True}).sort("kickoff_time", -1):
    print(
        fixture["team_h"],
        fixture["team_h_score"],
        "-",
        fixture["team_a_score"],
        fixture["team_a"],
    )
```

Started but unfinished fixtures:

```python
live = list(fixtures.find({"started": True, "finished": False}))
```

Fixtures with a particular home-score threshold:

```python
high_scoring_home = list(fixtures.find({"team_h_score": {"$gte": 3}}))
```

Home wins:

```python
home_wins = list(fixtures.find({
    "$expr": {"$gt": ["$team_h_score", "$team_a_score"]}
}))
```

## Difficulty queries

Find fixtures with difficult away/host ratings:

```python
hard_away = list(fixtures.find({"team_a_difficulty": {"$gte": 4}}).sort("event", 1))
```

Find a team's upcoming stored fixtures and sort by kickoff time:

```python
team_id = 1
next_for_team = list(fixtures.find({
    "$and": [
        {"$or": [{"team_h": team_id}, {"team_a": team_id}]},
        {"started": False},
        {"finished": False},
    ]
}).sort("kickoff_time", 1))
```

## Nested stat queries

Find fixtures containing goals scored:

```python
for fixture in fixtures.find({"stats.identifier": "goals_scored"}):
    print(fixture["id"])
```

This returns fixtures that contain the nested identifier. MongoDB's exact nested array layout means metric names and `h`/`a` entries may need further Python traversal.

Example to extract goal scorers:

```python
for fixture in fixtures.find({"stats.identifier": "goals_scored"}):
    for stat in fixture.get("stats", []):
        if stat.get("identifier") == "goals_scored":
            print("Fixture", fixture["id"], "home", stat.get("h", []), "away", stat.get("a", []))
```
