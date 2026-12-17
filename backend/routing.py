import heapq

BRANCH_GRAPH = {
    "Scranton": {"Utica": 140, "Stamford": 145, "Buffalo": 210},
    "Utica": {"Scranton": 140, "Buffalo": 195, "Nashua": 240},
    "Stamford": {"Scranton": 145, "Nashua": 190},
    "Nashua": {"Stamford": 190, "Utica": 240},
    "Buffalo": {"Scranton": 210, "Utica": 195},
}

CO2_KG_PER_MILE = 0.404


def find_shortest_route(origin: str, destination: str):
    if origin not in BRANCH_GRAPH or destination not in BRANCH_GRAPH:
        return {"error": f"Unknown branch. Choose from: {list(BRANCH_GRAPH.keys())}"}

    queue = [(0, origin, [origin])]
    visited = set()

    while queue:
        distance, current, path = heapq.heappop(queue)
        if current == destination:
            return {
                "origin": origin,
                "destination": destination,
                "path": path,
                "distance_miles": distance,
                "estimated_co2_kg": round(distance * CO2_KG_PER_MILE, 2),
            }
        if current in visited:
            continue
        visited.add(current)

        for neighbor, weight in BRANCH_GRAPH[current].items():
            if neighbor not in visited:
                heapq.heappush(queue, (distance + weight, neighbor, path + [neighbor]))

    return {"error": "No route found"}