from utils.official_fpl_endpoint import run_path
from utils.mongodb_conn import get_fpl_db
from utils.apis import clear_lookup_caches

ENDPOINT = 'bootstrap-static/'

DATA_MAP = {
    'Teams'     : 'teams',
    'Players'   : 'elements',
}


def reload_teams(teams):
    fpl_db = get_fpl_db()
    teams_collection = fpl_db.teams
    try:
        teams_collection.delete_many({})
        inserted_ids = teams_collection.insert_many(teams)
    finally:
        clear_lookup_caches()
    print(f'Inserted {len(inserted_ids.inserted_ids)} records to teams')


def reload_players(players):
    fpl_db = get_fpl_db()
    players_collection = fpl_db.players
    try:
        players_collection.delete_many({})
        inserted_ids = players_collection.insert_many(players)
    finally:
        clear_lookup_caches()
    print(f'Inserted {len(inserted_ids.inserted_ids)} records to players')


def load(reload_teams_data = False, reload_players_data = False):
    response = run_path(ENDPOINT)
    status, data = response['Status'], response['Data']
    print(f'Response Status: {status}')

    if reload_teams_data:
        teams   = data[DATA_MAP['Teams']]
        reload_teams(teams)

    if reload_players_data:
        players = data[DATA_MAP['Players']]
        reload_players(players)


def main():
    load(reload_teams_data=True)

if __name__ == '__main__':
    main()
