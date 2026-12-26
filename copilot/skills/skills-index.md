# Project Skills Index

Agents can use this index to discover project-specific lookup skills. Choose the most specific skill for the requested data; consult its linked `SKILL.md` for the workflow and linked guide for the complete field reference and examples. Skills can be combined when a lookup crosses data types.

**MongoDB access is read-only.** Skills and agents may query existing data, but must never insert, update, replace, delete, or otherwise mutate MongoDB data, or invoke loaders/reload routes that do so.

| Skill | Description | Use when |
|---|---|---|
| [FPL API lookup](fpl-api-lookup/SKILL.md) (`fpl-api-lookup`) | Looks up current data from the official Fantasy Premier League API and interprets endpoints, response shapes, and statuses. | The request needs live/current FPL data, endpoint selection, API status/error handling, or source-of-truth response fields. |
| [FPL player lookup](fpl-player-lookup/SKILL.md) (`fpl-player-lookup`) | Finds player records in MongoDB by ID, name, team, position, performance, availability, or selection, and joins to detailed stats. | The request concerns a player's current aggregate profile, price, points, status, selection, or identity/team filtering. |
| [FPL player stats lookup](fpl-player-stats-lookup/SKILL.md) (`fpl-player-stats-lookup`) | Retrieves player match history for this season, earlier-season totals, and remaining fixtures from MongoDB. | The request concerns a player's per-gameweek performance, historical seasons, or player-specific upcoming fixtures. |
| [FPL fixture lookup](fpl-fixture-lookup/SKILL.md) (`fpl-fixture-lookup`) | Finds fixtures by gameweek, team, status, score, difficulty, and nested match statistics. | The request concerns a match or schedule, fixture state/results, team matchups, side-specific difficulty, or fixture-level player contributions. |
| [FPL team lookup](fpl-team-lookup/SKILL.md) (`fpl-team-lookup`) | Looks up club records, league position, points, strength ratings, and related players. | The request concerns team identity/standings/strength, or needs a team-to-player lookup using the correct IDs and codes. |
| [FPL MongoDB lookup](fpl-mongodb-lookup/SKILL.md) (`fpl-mongodb-lookup`) | Explains the FPL database and collections, data loaders, replacement and caching behavior, and storage caveats. | The request depends on where data is stored, how fresh it is, how collections are populated/refreshed, or how collections relate. |

## Choosing between skills

- Prefer the official API skill for live data; use collection-specific lookup skills for data already stored in MongoDB.
- Use player stats for per-match and historical detail, and player lookup for the current player profile and aggregate values.
- Use fixture lookup for a match-centered query; use player stats when the fixtures are being considered from one player's perspective.
- Use team lookup for club records and mappings; use fixture lookup for a club's schedule or results.
- Use MongoDB lookup for general storage/loading questions, and pair it with the relevant collection skill for field-level queries.
