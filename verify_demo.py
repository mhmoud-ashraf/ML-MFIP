"""Cross-check the reduced experiment with NetworkX and exhaustive enumeration."""

import csv
from pathlib import Path

import networkx as nx

from GreedyInterdictAlg import greedy_alg


def feasible_sets(edges, costs, remaining, start=0):
    yield ()
    for i in range(start, len(edges)):
        edge = edges[i]
        if costs[edge] <= remaining:
            for rest in feasible_sets(edges, costs, remaining - costs[edge], i + 1):
                yield (edge,) + rest


def residual(graph, removed):
    remaining = graph.copy()
    remaining.remove_edges_from(removed)
    return nx.maximum_flow_value(remaining, "0", str(len(graph) - 1), capacity="c")


def verify(folder):
    records = []
    for path in sorted((folder / "Results").glob("*TestResults_*.csv")):
        tag = path.stem.split("_")[-1]
        unit = tag == "U"
        with path.open() as stream:
            for row in csv.DictReader(stream):
                name = f"network_{row['id']}_{row['k']}"
                graph = nx.read_gexf(folder / "Networks" / "Test" / f"{name}.gexf")
                budget = int(row["B_" + tag])
                costs = {e: 1 if unit else graph.edges[e]["b"] for e in graph.edges}
                optimum = min(residual(graph, plan) for plan in
                              feasible_sets(list(graph.edges), costs, budget))
                if optimum != float(row["Opt_" + tag]):
                    raise ValueError(f"{name}: exact objective mismatch")
                for method in ("dt", "rf"):
                    predictions = folder / "Predictions" / method / "Test" / name
                    plan = greedy_alg(graph, predictions, budget, unit, method)
                    spent = sum(costs[e] for e in plan)
                    value = residual(graph, plan)
                    if spent > budget or value != float(row[f"ObjVal_{method}_{tag}"]):
                        raise ValueError(f"{name}: invalid {method} evaluation")
                    records.append([name, "unit" if unit else "variable", budget,
                                    method, spent, optimum, value, value - optimum])
    if len(records) != 40:
        raise ValueError("Expected 40 evaluations. Run python run_demo.py first.")
    with (folder / "verified.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow("network cost budget model spent optimum residual excess".split())
        writer.writerows(records)
    print("Verified 20 optima and 40 heuristic evaluations.")


if __name__ == "__main__":
    verify(Path(__file__).resolve().parent / "demo")
