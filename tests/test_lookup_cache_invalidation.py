import unittest
from unittest.mock import Mock, patch

from data_loader import bootstrap_loader
from utils import apis


class LookupCacheInvalidationTests(unittest.TestCase):
    def setUp(self):
        apis.clear_lookup_caches()

    def tearDown(self):
        apis.clear_lookup_caches()

    def test_clear_lookup_caches_clears_all_cached_lookups(self):
        database_patcher = patch("utils.apis.get_fpl_db")
        database = database_patcher.start()
        self.addCleanup(database_patcher.stop)
        database.return_value.teams.find.return_value = [
            {"name": "Arsenal", "code": 3, "id": 1}
        ]
        database.return_value.players.find.return_value = []

        apis.get_teams()
        apis.get_team_names()
        apis.get_team_codes()
        apis.get_team_ids()
        apis.get_team_code_for("Arsenal")
        apis.get_all_players_for_team("Arsenal")

        cached_lookups = (
            apis.get_teams,
            apis.get_team_names,
            apis.get_team_codes,
            apis.get_team_ids,
            apis.get_team_code_for,
            apis.get_all_players_for_team,
        )
        self.assertTrue(all(lookup.cache_info().currsize for lookup in cached_lookups))

        apis.clear_lookup_caches()

        self.assertTrue(
            all(lookup.cache_info().currsize == 0 for lookup in cached_lookups)
        )

    def test_team_and_player_reload_attempts_clear_lookup_caches(self):
        reloads = (
            (bootstrap_loader.reload_teams, "teams"),
            (bootstrap_loader.reload_players, "players"),
        )

        for reload_data, collection_name in reloads:
            with self.subTest(collection=collection_name):
                collection_mock = Mock()
                database = Mock()
                setattr(database, collection_name, collection_mock)
                collection_mock.insert_many.return_value.inserted_ids = []

                with (
                    patch(
                        "data_loader.bootstrap_loader.get_fpl_db",
                        return_value=database,
                    ),
                    patch(
                        "data_loader.bootstrap_loader.clear_lookup_caches"
                    ) as clear_caches,
                ):
                    reload_data([])

                collection_mock.delete_many.assert_called_once_with({})
                collection_mock.insert_many.assert_called_once_with([])
                clear_caches.assert_called_once_with()

    def test_team_and_player_reload_failures_still_clear_lookup_caches(self):
        for reload_data, collection_name in (
            (bootstrap_loader.reload_teams, "teams"),
            (bootstrap_loader.reload_players, "players"),
        ):
            with self.subTest(collection=collection_name):
                database = Mock()
                collection = getattr(database, collection_name)
                collection.insert_many.side_effect = RuntimeError("insert failed")

                with (
                    patch(
                        "data_loader.bootstrap_loader.get_fpl_db",
                        return_value=database,
                    ),
                    patch(
                        "data_loader.bootstrap_loader.clear_lookup_caches"
                    ) as clear_caches,
                    self.assertRaises(RuntimeError),
                ):
                    reload_data([])

                clear_caches.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
