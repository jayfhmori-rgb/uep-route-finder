import unittest

from app import Graph, load_graph


class GraphTests(unittest.TestCase):
    def setUp(self) -> None:
        self.graph = load_graph()

    def assert_route_is_valid(self, route: list[str] | None) -> None:
        self.assertIsNotNone(route)
        assert route is not None
        for start, end in zip(route, route[1:]):
            self.assertIn(end, self.graph.adjacency[start])

    def test_graph_contains_all_fifteen_requested_entries(self) -> None:
        self.assertEqual(len(self.graph.locations), 15)
        self.assertIn("White Beach (Point 1)", self.graph.locations.values())
        self.assertIn("White Beach (Point 2)", self.graph.locations.values())

    def test_bfs_returns_a_shortest_valid_route(self) -> None:
        route = self.graph.bfs("kapehan", "tesda")
        self.assert_route_is_valid(route)
        self.assertEqual(len(route or []) - 1, 4)

    def test_bfs_finds_fewer_edges_than_dfs_when_routes_differ(self) -> None:
        graph = Graph(
            {
                "start": "Start",
                "long-1": "Long 1",
                "long-2": "Long 2",
                "near": "Near",
                "goal": "Goal",
            },
            [
                ["start", "long-1"],
                ["long-1", "long-2"],
                ["long-2", "goal"],
                ["start", "near"],
                ["near", "goal"],
            ],
        )
        self.assertEqual(graph.bfs("start", "goal"), ["start", "near", "goal"])
        self.assertEqual(
            graph.dfs("start", "goal"),
            ["start", "long-1", "long-2", "goal"],
        )

    def test_every_requested_location_is_reachable(self) -> None:
        for node_id in self.graph.locations:
            self.assertIsNotNone(self.graph.bfs("kapehan", node_id))

    def test_dfs_returns_a_valid_route(self) -> None:
        route = self.graph.dfs("kapehan", "college-of-science")
        self.assert_route_is_valid(route)
        self.assertEqual(route[0], "kapehan")
        self.assertEqual(route[-1], "college-of-science")

    def test_same_start_and_destination_returns_single_location(self) -> None:
        self.assertEqual(self.graph.bfs("kapehan", "kapehan"), ["kapehan"])
        self.assertEqual(self.graph.dfs("kapehan", "kapehan"), ["kapehan"])

    def test_disconnected_locations_return_no_route(self) -> None:
        disconnected = Graph(
            {"start": "Start", "nearby": "Nearby", "isolated": "Isolated"},
            [["start", "nearby"]],
        )
        self.assertIsNone(disconnected.bfs("start", "isolated"))
        self.assertIsNone(disconnected.dfs("start", "isolated"))

    def test_unknown_location_name_is_not_resolved(self) -> None:
        self.assertIsNone(self.graph.resolve_location("Not a listed place"))

    def test_invalid_connection_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "unknown location"):
            Graph({"known": "Known"}, [["known", "missing"]])


if __name__ == "__main__":
    unittest.main()
