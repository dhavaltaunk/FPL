# FPL API Guide

**MongoDB access is read-only.** These skills and guides may query existing MongoDB records only; never insert, update, replace, delete, or otherwise mutate database data, or invoke loaders/reload routes. If data is missing or stale, report that limitation.

## Base and access

- Base API URL: `https://fantasy.premierleague.com/api/`
- Responses are JSON; paths end with `/`.
- The API has no official published documentation and no browser CORS header. Call it from Python, another server, a scheduled job, or a command-line script; browser `fetch()` calls will fail.
- No published rate limit exists. The project sends `User-Agent: fpl-endpoint-check/1.0 (personal script)`. Cache and pause as a courtesy. The `bootstrap-static/` response is large and has `Cache-Control: max-age=300`, so refresh it at most every five minutes.
- Unknown resources return 404. Future-request behavior depends on the endpoint; for example, future manager picks may return 404. Authenticated-only endpoints return 403 without login.
- Prices are in tenths of a million pounds: `now_cost: 61` means GBP 6.1m. Budget values such as `squad_total_spend` use the same unit.
- The API is current-state data. It does not retain past prices, ownership, or price-change progress. Historical values are unavailable unless already present in a read-only source.

## Project HTTP helper

The project uses `utils/official_fpl_endpoint.py`:

```python
import requests

API = "https://fantasy.premierleague.com/api/"
session = requests.Session()
session.headers["User-Agent"] = "fpl-endpoint-check/1.0 (personal script)"

def run_path(path: str) -> dict:
    response = session.get(API + path, timeout=30)
    body = (
        response.json()
        if response.headers.get("content-type", "").startswith("application/json")
        else None
    )
    return {"Status": response.status_code, "Data": body}
```

`run_path("fixtures/")`, for example, returns `{"Status": 200, "Data": [...]}`.

## Endpoint reference

| Endpoint | Purpose and key fields | HTTP behavior |
|---|---|---|
| `bootstrap-static/` | Top-level arrays: `events`, `game_settings`, `game_config`, `phases`, `teams`, `total_players`, `element_stats`, `element_types`, `elements`, `chips`. `elements` contains players; `teams` contains club records; `events` contains gameweeks. | 200; cacheable for five minutes |
| `fixtures/` | Season fixtures. Each record has `id`, `event`, `kickoff_time`, `team_h`, `team_a`, scores, difficulty fields, `started`, `finished`, `minutes`, and `stats`. | 200 |
| `fixtures/?event={gw}` | Fixtures for one gameweek. | 200 |
| `fixtures/?future=1` | Fixtures not yet played. | 200 |
| `element-summary/{player_id}/` | Player's `fixtures`, this-season `history`, and earlier-season `history_past`. | 200; unknown player ID 404 |
| `event/{gw}/live/` | Players under `elements`, each with `id`, `stats`, and fixture `explain` breakdown. | 200 |
| `event-status/` | Bonus and league-update status. | 200 |
| `dream-team/{gw}/` | `top_player` and `team` for the gameweek. | 200 |
| `entry/{manager_id}/` | Manager profile, team name, starting GW, overall/event points and rank, deadline value/bank, and leagues. | 200; unknown manager 404 |
| `entry/{manager_id}/history/` | `current`, `past`, and `chips` arrays. | 200 |
| `entry/{manager_id}/event/{gw}/picks/` | 15 picks, active chip, auto-subs, and entry history. | 200; future GW 404 |
| `entry/{manager_id}/transfers/` | All transfer records for the season. | 200 |
| `leagues-classic/{league_id}/standings/` | Classic league metadata and ranked entries. | 200 |
| `team/set-piece-notes/` | Set-piece notes per team. | 200 |
| `regions/` | Country and region records for manager profiles. | 200 |
| `stats/most-valuable-teams/` | Highest-value teams. | 200 |
| `me/` | Current session/player identity where available. | 200; unauthenticated response is `{"player":null,"watched":[]}` |
| `my-team/{manager_id}/` | The authenticated user's team before the deadline. | 403 without login |
| `entry/{manager_id}/transfers-latest/` | Latest authenticated manager transfers. | 403 without login |

The older `set-piece-notes/` and `bootstrap-dynamic/` spellings can 404; use `team/set-piece-notes/` for set-piece notes. `/api/` itself 404s.

## Important response shapes

### `bootstrap-static/`

- `elements` contains player fields such as:
  - Identity/position/team: `id`, `first_name`, `second_name`, `web_name`, `team`, `team_code`, `element_type`
  - Position: element type `1` GKP, `2` DEF, `3` MID, `4` FWD
  - Cost/selection: `now_cost`, `selected_by_percent`, `transfers_in_event`, `price_change_percent`
  - Availability: `status`, `chance_of_playing_next_round`, `news`
  - Performance: `minutes`, `goals_scored`, `assists`, `goals_conceded`, `clean_sheets`, `yellow_cards`, `red_cards`, `bonus`, `bps`
  - Points/analytics: `total_points`, `event_points`, `form`, `expected_goals`, `expected_assists`, `defensive_contribution`, `ep_next`
- `teams` commonly has `id`, `name`, `short_name`, `code`, standings fields (`played`, `win`, `draw`, `loss`, `points`, `position`), and home/away strength fields.
- `events` has `id`, `name`, `deadline_time`, `is_previous`, `is_current`, `is_next`, `finished`, `data_checked`, `average_entry_score`, `highest_score`, `most_captained`, and `top_element`.
- `element_types` includes squad-selection limits.
- `game_settings` includes squad size, team limit, budget, transfer cap, and extra free-transfer settings. Use values from the current API response.
- Some numeric fields arrive as strings, including `form`, `selected_by_percent`, `expected_goals`, and `price_change_percent`; cast before numerical comparison.

### `fixtures/`

Finished fixture `stats` contains metric arrays such as `goals_scored`, `assists`, `own_goals`, `penalties_saved`, `penalties_missed`, `yellow_cards`, `red_cards`, `saves`, `bonus`, `bps`, and `defensive_contribution`. Each metric is split into `h` and `a`, and each pair has `{ "value": ..., "element": player_id }`.

`team_h_difficulty` and `team_a_difficulty` are the API's fixture-difficulty ratings for the two sides.

### `element-summary/{player_id}/`

- `fixtures`: upcoming/remaining fixtures for this player, including difficulty and home/away view.
- `history`: one row per match this season. Common fields include `round`, `opponent_team`, `minutes`, `total_points`, `bps`, `expected_goals`, `value`, `selected`, and `transfers_balance`.
- `history_past`: one row per previous season, including `season_name`, `start_cost`, `end_cost`, `total_points`, and `minutes`.

### `event/{gw}/live/`

- `elements`: every player represented by `id`, `stats`, and `explain`.
- `stats` includes total points and counters such as minutes, goals, assists, bonus, BPS, and `in_dreamteam`.
- `explain` gives fixture-level point calculations with `identifier`, `points`, and `value`.

### `dream-team/{gw}/`

- `top_player` identifies the highest-scoring player with `id` and `points`.
- `team` contains rows with `element`, `points`, and `position`.

### `event-status/`

- `status` contains rows with `bonus_added`, `date`, `event`, and `points`.
- `leagues` reports whether league updates are complete.

### `entry/{manager_id}/`

- Identity/rank fields: `id`, `name`, `started_event`, `summary_overall_points`, `summary_overall_rank`, `summary_event_points`, `current_event`.
- Deadline fields: `last_deadline_value`, `last_deadline_bank`.
- `leagues` contains `classic`, `h2h`, and `cup`.
- History: `current` has per-GW points/rank/bank/value/transfers/chip cost/bench points; `past` has season totals and rank; `chips` has `name`, `event`, and `time`.
- Picks use `element`, `position`, `multiplier`, `is_captain`, and `is_vice_captain`, plus `automatic_subs` and `entry_history`.
- Transfers: `element_in`, `element_in_cost`, `element_out`, `element_out_cost`, `event`, and `time`.

### League standings

The response contains `league`, `standings`, `new_entries`, and `last_updated_data`. `standings.results` contains `entry`, `entry_name`, `player_name`, `rank`, `last_rank`, `total`, and `event_total`. Add `?page_standings=2`, then continue while `standings.has_next` is true. League `314` is the Overall league.

## Status and error handling

Check `event-status/` before treating a gameweek as final:

- `status[].bonus_added`: whether bonus points have been applied.
- `status[].event`: gameweek number.
- `status[].points`: status indicator.
- `leagues`: league-update status.

Common errors:

| Situation | Status | Body |
|---|---:|---|
| Unknown manager | 404 | `{"detail":"No Entry matches the given query."}` |
| Unknown player | 404 | `{"detail":"No Element matches the given query."}` |
| Picks for a not-started GW | 404 | `{"detail":"Not found."}` |
| `my-team/` without login | 403 | `{"detail":"Authentication credentials were not provided."}` |
| `me/` without login | 200 | `{"player":null,"watched":[]}` |

## Reference source

This endpoint inventory was informed by the [FPL API endpoint reference](https://dev.to/odeeb/fpl-api-endpoints-complete-reference-for-202627-5g3d). API response fields and behavior can change; verify current details against the live response.
