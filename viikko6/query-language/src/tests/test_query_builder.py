import unittest

from player import Player
from query_builder import parse
from statistics import Statistics


class StaticPlayerReader:
    def __init__(self, players):
        self._players = players

    def get_players(self):
        return self._players


class QueryParserTest(unittest.TestCase):
    def setUp(self):
        self.players = [
            Player("Alexis Lafrenière", "NYR", 17, 28),
            Player("Jonny Brodzinski", "NYR", 12, 7),
            Player("Adam Fox", "NYR", 10, 51),
            Player("Boundary Low", "NYR", 9, 20),
            Player("Boundary High", "NYR", 20, 20),
            Player("Other Team", "PIT", 15, 20),
        ]
        self.stats = Statistics(StaticPlayerReader(self.players))

    def test_requested_query_returns_the_expected_players(self):
        matcher = parse("team = NYR and goals >= 10 and goals < 20")
        matching_players = self.stats.matches(matcher)

        self.assertEqual(
            [str(player) for player in matching_players],
            [
                "Alexis Lafrenière    NYR          17 + 28 = 45",
                "Jonny Brodzinski     NYR          12 + 7  = 19",
                "Adam Fox             NYR          10 + 51 = 61",
            ],
        )

    def test_parses_each_condition_type(self):
        self.assertEqual(
            [player.name for player in self.stats.matches(parse("team = NYR"))],
            [
                "Alexis Lafrenière",
                "Jonny Brodzinski",
                "Adam Fox",
                "Boundary Low",
                "Boundary High",
            ],
        )
        self.assertEqual(
            [player.name for player in self.stats.matches(parse("assists >= 51"))],
            ["Adam Fox"],
        )
        self.assertEqual(
            [player.name for player in self.stats.matches(parse("points < 20"))],
            ["Jonny Brodzinski"],
        )

    def test_and_binds_more_tightly_than_or(self):
        players = [
            Player("PHI match", "PHI", 9, 10),
            Player("PHI goals too high", "PHI", 10, 10),
            Player("EDM match", "EDM", 20, 30),
            Player("EDM points too low", "EDM", 20, 29),
        ]
        stats = Statistics(StaticPlayerReader(players))
        matcher = parse(
            "team = PHI and assists >= 10 and goals < 10 "
            "or team = EDM and points >= 50"
        )

        self.assertEqual(
            [player.name for player in stats.matches(matcher)],
            ["PHI match", "EDM match"],
        )

    def test_rejects_empty_or_invalid_queries(self):
        invalid_queries = (
            "",
            "team = NYR or",
            "team = NYR and and goals >= 10",
            "goals == 10",
            "unknown >= 10",
            "(team = NYR)",
        )

        for query in invalid_queries:
            with self.subTest(query=query):
                with self.assertRaises(ValueError):
                    parse(query)


if __name__ == "__main__":
    unittest.main()