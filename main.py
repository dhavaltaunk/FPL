import json
from datetime import datetime

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from data_loader.bootstrap_loader import load as load_bootstrap_data
from data_loader.fixture_loader import reload_fixtures as load_fixtures_data
from utils.apis import get_all_players, get_fixtures, get_team_codes, get_team_ids, get_teams

app = FastAPI()

# Point FastAPI to your templates folder
templates = Jinja2Templates(directory='templates')

PLAYER_TABLES = [
    {
        'title': 'Value & Ownership',
        'description': 'Points potential, popularity, and value for money.',
        'default_sort': 'value_season',
        'columns': [
            'first_name', 'second_name', 'team_name', 'position',
            'points_per_game', 'selected_by_percent', 'value_season',
        ],
    },
    {
        'title': 'Points & Bonus',
        'description': 'Overall points production and bonus impact.',
        'default_sort': 'total_points',
        'columns': [
            'first_name', 'second_name', 'team_name', 'position',
            'total_points', 'bonus',
        ],
    },
    {
        'title': 'Attacking',
        'description': 'Playing time, goals, and assists.',
        'default_sort': 'goals_scored',
        'columns': [
            'first_name', 'second_name', 'team_name', 'position',
            'minutes', 'goals_scored', 'assists',
        ],
    },
    {
        'title': 'Defensive',
        'description': 'Clean sheets, defensive contributions, and cards.',
        'default_sort': 'clean_sheets',
        'columns': [
            'first_name', 'second_name', 'team_name', 'position',
            'clean_sheets', 'defensive_contribution', 'yellow_cards', 'red_cards',
        ],
    },
    {
        'title': 'Influence, Creativity & Threat',
        'description': 'ICT index metrics for comparing player involvement.',
        'default_sort': 'ict_index',
        'columns': [
            'first_name', 'second_name', 'team_name', 'position',
            'influence', 'creativity', 'threat', 'ict_index',
        ],
    },
]

@app.get('/', response_class=HTMLResponse)
async def read_root(request: Request):
    teams_by_code = {
        str(code): name
        for name, code in get_team_codes().items()
    }
    positions = {
        '1': 'Goalkeeper',
        '2': 'Defender',
        '3': 'Midfielder',
        '4': 'Forward',
    }
    source_players = list(get_all_players())
    player_columns = []
    for player in source_players:
        for column in player:
            if column not in player_columns:
                player_columns.append(column)

    def format_player_value(value):
        if value is None or isinstance(value, (str, int, float, bool)):
            return value
        if isinstance(value, (dict, list, tuple)):
            return json.dumps(value, default=str, ensure_ascii=False)
        return str(value)

    players = []
    for player in source_players:
        player_data = {
            column: format_player_value(value)
            for column, value in player.items()
        }
        player_data.update({
            'team_name': teams_by_code.get(str(player.get('team_code')), 'Unknown'),
            'position': positions.get(str(player.get('element_type')), 'Unknown'),
        })
        player_data['search_text'] = ' '.join(
            str(value)
            for value in player_data.values()
            if value is not None
        ).lower()
        players.append(player_data)

    covered_columns = {
        column
        for table in PLAYER_TABLES
        for column in table['columns']
    }
    additional_columns = [
        column
        for column in player_columns
        if column not in covered_columns
    ]
    player_tables = list(PLAYER_TABLES)
    extra_columns_per_table = 5
    identity_columns = ['first_name', 'second_name', 'team_name', 'position']
    for start in range(0, len(additional_columns), extra_columns_per_table):
        extra_columns = additional_columns[start:start + extra_columns_per_table]
        table_number = start // extra_columns_per_table + 1
        player_tables.append({
            'title': f'Additional Player Data {table_number}',
            'description': 'Other columns stored for player records.',
            'default_sort': 'second_name',
            'default_direction': 'asc',
            'columns': identity_columns + extra_columns,
        })

    team_names_by_id = {
        str(team_id): name
        for name, team_id in get_team_ids().items()
    }
    player_names_by_id = {
        str(player.get('id')): ' '.join(
            name for name in (player.get('first_name'), player.get('second_name')) if name
        )
        for player in source_players
        if player.get('id') is not None
    }

    def fixture_contributors(fixture, stat_identifier):
        contributors = {'home': [], 'away': []}
        stats = fixture.get('stats') or []
        if not isinstance(stats, list):
            return contributors

        for stat in stats:
            if stat.get('identifier') != stat_identifier:
                continue
            for side, fixture_side in (('home', 'h'), ('away', 'a')):
                for contribution in stat.get(fixture_side) or []:
                    player_id = str(contribution.get('element'))
                    player_name = player_names_by_id.get(player_id, 'Unknown player')
                    try:
                        count = int(contribution.get('value') or 1)
                    except (TypeError, ValueError):
                        count = 1
                    contributors[side].append({
                        'name': player_name,
                        'count': count,
                    })
        return contributors

    def kickoff_sort_key(kickoff_time):
        if kickoff_time is None:
            return (2, '')
        value = str(kickoff_time)
        try:
            return (0, datetime.fromisoformat(value.replace('Z', '+00:00')).timestamp())
        except ValueError:
            return (1, value)

    grouped_fixtures = {}
    for fixture in get_fixtures():
        event = fixture.get('event')
        try:
            gameweek_number = int(event) if event is not None else None
        except (TypeError, ValueError):
            gameweek_number = None

        gameweek_key = (0, gameweek_number) if gameweek_number is not None else (1, str(event or ''))
        if gameweek_key not in grouped_fixtures:
            grouped_fixtures[gameweek_key] = {
                'number': gameweek_number,
                'label': f'Gameweek {gameweek_number}' if gameweek_number is not None else 'Unscheduled',
                'fixtures': [],
            }

        goals = fixture_contributors(fixture, 'goals_scored')
        assists = fixture_contributors(fixture, 'assists')
        own_goals = fixture_contributors(fixture, 'own_goals')
        fixture_view = {
            'kickoff_time': fixture.get('kickoff_time'),
            'home_team': team_names_by_id.get(str(fixture.get('team_h')), 'Unknown team'),
            'away_team': team_names_by_id.get(str(fixture.get('team_a')), 'Unknown team'),
            'home_score': fixture.get('team_h_score'),
            'away_score': fixture.get('team_a_score'),
            'home_goals': goals['home'],
            'away_goals': goals['away'],
            'home_own_goals': own_goals['home'],
            'away_own_goals': own_goals['away'],
            'home_assists': assists['home'],
            'away_assists': assists['away'],
        }
        grouped_fixtures[gameweek_key]['fixtures'].append(fixture_view)

    gameweeks = list(grouped_fixtures.values())
    gameweeks.sort(key=lambda gameweek: (
        gameweek['number'] is None,
        gameweek['number'] if gameweek['number'] is not None else float('inf'),
        gameweek['label'],
    ))
    for gameweek in gameweeks:
        gameweek['fixtures'].sort(key=lambda fixture: (
            kickoff_sort_key(fixture['kickoff_time']),
            fixture['home_team'],
            fixture['away_team'],
        ))

    # Data to pass to the HTML template
    context_data = {
        'request': request,
        'title': 'Premier League',
        'items': get_teams(),
        'players': players,
        'player_tables': player_tables,
        'player_teams': sorted({
            player['team_name']
            for player in players
            if player['team_name'] != 'Unknown'
        }),
        'player_positions': sorted({
            player['position']
            for player in players
            if player['position'] != 'Unknown'
        }),
        'gameweeks': gameweeks,
    }
    return templates.TemplateResponse(request= request, name='home.html', context=context_data)

@app.post('/reload-teams')
def reload_teams():
    load_bootstrap_data(reload_teams_data=True)
    get_teams.cache_clear()
    get_team_codes.cache_clear()
    get_team_ids.cache_clear()
    return {'message': 'Teams data refreshed successfully.'}

@app.post('/reload-players')
def reload_players():
    load_bootstrap_data(reload_players_data=True)
    return {'message': 'Players data refreshed successfully.'}

@app.post('/reload-fixtures')
def reload_fixtures():
    load_fixtures_data()
    return {'message': 'Fixtures data refreshed successfully.'}

@app.post('/reload-all')
def reload_all_data():
    load_bootstrap_data(reload_teams_data=True, reload_players_data=True)
    get_teams.cache_clear()
    get_team_codes.cache_clear()
    get_team_ids.cache_clear()
    load_fixtures_data()
    return {'message': 'Teams, players, and fixtures data refreshed successfully.'}

def main():
    pass

if __name__ == '__main__':
    main()
