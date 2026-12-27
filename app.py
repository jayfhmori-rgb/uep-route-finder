"""Console pathfinder for a simplified UEP-area graph."""

from __future__ import annotations

import argparse
import json
from collections.abc import Iterator
from collections import deque
from pathlib import Path
from typing import Any


DATA_FILE = Path(__file__).parent / "data" / "graph.json"


class Graph:
    """Undirected, unweighted graph whose adjacency order follows the data file."""

    def __init__(self, locations: dict[str, str], connections: list[list[str]]) -> None:
        if not locations or any(not node_id or not name for node_id, name in locations.items()):
            raise ValueError("The graph must contain locations with non-empty IDs and names.")

        self.locations = locations
        self.adjacency = {node_id: [] for node_id in locations}
        seen_edges: set[frozenset[str]] = set()

        for connection in connections:
            if len(connection) != 2:
                raise ValueError("Each connection must contain exactly two location IDs.")
            start, end = connection
            if start not in self.adjacency or end not in self.adjacency:
                raise ValueError(f"Connection references an unknown location: {start}, {end}.")
            if start == end:
                raise ValueError(f"A location cannot connect to itself: {start}.")
            edge = frozenset((start, end))
            if edge in seen_edges:
                raise ValueError(f"Duplicate connection: {start}, {end}.")
            seen_edges.add(edge)
            self.adjacency[start].append(end)
            self.adjacency[end].append(start)

    @classmethod
    def from_data(cls, data: Any) -> Graph:
        if not isinstance(data, dict):
            raise ValueError("Graph data must be a JSON object.")

        raw_locations = data.get("locations")
        raw_connections = data.get("connections")
        if not isinstance(raw_locations, list) or not isinstance(raw_connections, list):
            raise ValueError("Graph data must include locations and connections arrays.")

        locations: dict[str, str] = {}
        for item in raw_locations:
            if not isinstance(item, dict):
                raise ValueError("Each location must be an object with an ID and name.")
            node_id, name = item.get("id"), item.get("name")
            if not isinstance(node_id, str) or not isinstance(name, str) or not node_id.strip() or not name.strip():
                raise ValueError("Each location must have a non-empty string ID and name.")
            if node_id in locations:
                raise ValueError(f"Duplicate location ID: {node_id}.")
            locations[node_id] = name

        connections: list[list[str]] = []
        for connection in raw_connections:
            if (
                not isinstance(connection, list)
                or len(connection) != 2
                or not all(isinstance(node_id, str) for node_id in connection)
            ):
                raise ValueError("Each connection must be an array of two location IDs.")
            connections.append(connection)
        return cls(locations, connections)

    def resolve_location(self, query: str) -> str | None:
        normalized = query.strip().casefold()
        for node_id, name in self.locations.items():
            if normalized in (node_id.casefold(), name.casefold()):
                return node_id
        return None

    def _check_endpoints(self, start: str, goal: str) -> None:
        if start not in self.adjacency or goal not in self.adjacency:
            raise ValueError("Start and destination must be known location IDs.")

    def bfs(self, start: str, goal: str) -> list[str] | None:
        """Return a route with the fewest edges, or None if no route exists."""
        self._check_endpoints(start, goal)
        queue = deque([start])
        parent: dict[str, str | None] = {start: None}

        while queue:
            current = queue.popleft()
            if current == goal:
                return self._build_route(parent, goal)
            for neighbor in self.adjacency[current]:
                if neighbor not in parent:
                    parent[neighbor] = current
                    queue.append(neighbor)
        return None

    def dfs(self, start: str, goal: str) -> list[str] | None:
        """Return a valid route using depth-first search, or None if unreachable."""
        self._check_endpoints(start, goal)
        if start == goal:
            return [start]
        stack: list[tuple[str, Iterator[str]]] = [(start, iter(self.adjacency[start]))]
        parent: dict[str, str | None] = {start: None}

        while stack:
            current, neighbors = stack[-1]
            try:
                neighbor = next(neighbors)
            except StopIteration:
                stack.pop()
                continue
            if neighbor in parent:
                continue
            parent[neighbor] = current
            if neighbor == goal:
                return self._build_route(parent, goal)
            stack.append((neighbor, iter(self.adjacency[neighbor])))
        return None

    @staticmethod
    def _build_route(parent: dict[str, str | None], goal: str) -> list[str]:
        route = []
        current: str | None = goal
        while current is not None:
            route.append(current)
            current = parent[current]
        route.reverse()
        return route


def load_graph(path: Path = DATA_FILE) -> Graph:
    with path.open(encoding="utf-8") as graph_file:
        return Graph.from_data(json.load(graph_file))


def prompt_location(prompt: str, graph: Graph) -> str | None:
    while True:
        try:
            answer = input(prompt).strip()
        except EOFError:
            print("\nInput ended.")
            return None
        location_id = graph.resolve_location(answer)
        if location_id is not None:
            return location_id
        print(f"Unknown location: {answer!r}. Enter a listed name or ID.")


def prompt_algorithm() -> str | None:
    while True:
        print("\nChoose an algorithm:\n1. BFS\n2. DFS")
        try:
            choice = input("> ").strip().casefold()
        except EOFError:
            print("\nInput ended.")
            return None
        if choice in ("1", "bfs"):
            return "bfs"
        if choice in ("2", "dfs"):
            return "dfs"
        print("Invalid choice. Enter 1 (BFS) or 2 (DFS).")


def main() -> int:
    parser = argparse.ArgumentParser(description="Find a route between locations near UEP.")
    parser.add_argument("--data", type=Path, default=DATA_FILE, help="Path to a graph JSON file.")
    args = parser.parse_args()

    try:
        graph = load_graph(args.data)
    except (OSError, json.JSONDecodeError, ValueError) as error:
        print(f"Could not load graph: {error}")
        return 1

    print("Available locations:")
    for index, (node_id, name) in enumerate(graph.locations.items(), start=1):
        print(f"{index:2}. {name} [{node_id}]")

    start = prompt_location("\nStarting point (name or ID): ", graph)
    if start is None:
        return 0
    goal = prompt_location("Destination (name or ID): ", graph)
    if goal is None:
        return 0
    algorithm = prompt_algorithm()
    if algorithm is None:
        return 0

    route = getattr(graph, algorithm)(start, goal)
    if route is None:
        print("No route exists between those locations.")
        return 0

    print(f"\nRoute found ({algorithm.upper()}):")
    print(" -> ".join(graph.locations[node_id] for node_id in route))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
