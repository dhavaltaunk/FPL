import json

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from data_loader.bootstrap_loader import load as load_bootstrap_data
from utils.apis import get_all_players, get_team_codes, get_teams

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
    }
    return templates.TemplateResponse(request= request, name='home.html', context=context_data)

@app.post('/reload-teams')
def reload_teams():
    load_bootstrap_data(reload_teams_data=True)
    get_teams.cache_clear()
    get_team_codes.cache_clear()
    return {'message': 'Teams data refreshed successfully.'}

@app.post('/reload-players')
def reload_players():
    load_bootstrap_data(reload_players_data=True)
    return {'message': 'Players data refreshed successfully.'}

def main():
    pass

if __name__ == '__main__':
    main()
