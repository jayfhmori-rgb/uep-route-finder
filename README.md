# UEP Route Finder

A Python console application that models 15 requested locations around the
University of Eastern Philippines (UEP) and nearby Cawayan/Catarman area as an
undirected, unweighted graph. It lets a user choose two locations and find a
route with breadth-first search (BFS) or depth-first search (DFS).

## Area and model assumptions

UEP is a university in Catarman, Northern Samar; this project models a small
area around the university and nearby places, not an entire municipality. The
location names were supplied for the project, and the provided map screenshot
offers only limited context. No verified coordinates, campus map, or official
road/walkway dataset was provided.

The graph in `data/graph.json` is therefore a **simplified educational model**.
Its undirected edges represent assumed direct connections between locations;
they are not surveyed road directions or proof that a public path exists.
Every route returned by the program is valid in this graph, but should not be
used as real-world turn-by-turn directions. Confirm the edges and place names
against a reliable local map before presenting them as geographically
accurate.

The supplied list repeats “White Beach.” To retain all 15 entries, the data
models these as **White Beach (Point 1)** and **White Beach (Point 2)**. They
are two modeled access points, not verified separate landmarks. Update the
labels or combine them if the original list intended a single place.

## Locations

Kapehan, Saturnino, Alma, Amphi Theater, Academic Building, Scout City, PSA,
White Beach (Point 1), Cawayan Talipapa, Cawayan Covered Court, Catoda,
White Beach (Point 2), TESDA, UEP Grandstand, and College of Science.

## Requirements

- Python 3.10 or later
- No third-party packages

## Run the application

From the repository root:

```bash
python app.py
```

Choose a starting point, destination, and algorithm. Enter a displayed
location name or its bracketed ID. The program reports unknown entries and
allows a corrected entry; if no path exists, it prints a clear no-route
message.

You can provide an alternate graph JSON file with `python app.py --data
path/to/graph.json`.

## Graph and algorithms

`data/graph.json` contains 15 location records and an edge list. Each edge is
undirected and unweighted, so the program adds both directions to its
adjacency list. The edge list is intentionally explicit and can be reviewed
or edited independently of the Python code.

- **BFS** explores nodes level by level using a queue. In an unweighted graph,
  it returns a route with the fewest edges.
- **DFS** explores one branch at a time using a stack. It returns a valid route
  when one exists, but does not guarantee a shortest route.

Both searches are implemented in `app.py` without a pathfinding library. They
store each visited node's parent and reconstruct the route once the destination
is reached. A route is printed in start-to-destination order.

## Test the project

Run the automated tests:

```bash
python -m unittest discover -s tests -v
```

The tests check that all 15 entries are present, that both algorithms return
edge-valid routes, that BFS finds a shortest route on the sample graph, that
start-equals-destination works, and that both algorithms report no route for a
disconnected test graph. The no-route test uses a separate graph fixture so
the requested area graph can remain connected.

## Example runs

Example BFS run (output route follows edges in `data/graph.json`):

```text
Starting point (name or ID): Kapehan
Destination (name or ID): TESDA

Choose an algorithm:
1. BFS
2. DFS
> 1

Route found (BFS):
Kapehan -> Saturnino -> Cawayan Talipapa -> Cawayan Covered Court -> TESDA
```

Example DFS run:

```text
Starting point (name or ID): Kapehan
Destination (name or ID): College of Science

Choose an algorithm:
1. BFS
2. DFS
> 2

Route found (DFS):
Kapehan -> Saturnino -> Alma -> Amphi Theater -> Academic Building -> Scout City -> PSA -> Cawayan Covered Court -> Cawayan Talipapa -> Catoda -> White Beach (Point 1) -> White Beach (Point 2) -> TESDA -> UEP Grandstand -> College of Science
```

## Team contributions

See [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md). The entries there are a proposed
division of work and should be confirmed against the team's actual
contributions before submission.
