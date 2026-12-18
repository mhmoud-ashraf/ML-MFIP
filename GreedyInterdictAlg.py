"""Rank arcs by predicted disruption and evaluate exactly the chosen set."""

from ast import literal_eval

import pandas as pd

from GurobiSolver import create_model, optimize_and_save


def greedy_alg(G, name, B, unit_cost, ml_model):
    predictions = pd.read_csv(f"{name}.csv").sort_values(
        ml_model, ascending=False, kind="stable"
    )
    chosen = []
    seen = set()
    for value in predictions["arc"]:
        edge = tuple(literal_eval(value))
        if edge not in G.edges:
            edge = tuple(map(str, edge))
        if edge in seen:
            raise ValueError(f"Duplicate prediction for {edge}")
        seen.add(edge)
        cost = 1 if unit_cost else G.edges[edge]["b"]
        if cost <= B:
            chosen.append(edge)
            B -= cost
        if B == 0:
            break
    return chosen


def find_max_flow(G, name, path, B, interdicted_arcs, unit_cost=True):
    selected = set(interdicted_arcs)
    if not selected.issubset(G.edges):
        raise ValueError("Unknown arc in interdiction plan")
    spent = sum(1 if unit_cost else G.edges[e]["b"] for e in selected)
    if spent > B:
        raise ValueError("Interdiction plan exceeds budget")
    model = create_model(G, name, B, unit_cost)
    # Fix both decisions. Otherwise Gurobi can spend leftover budget itself.
    for u, v in G.edges:
        z = model.getVarByName(f"z[{u},{v}]")
        z.LB = z.UB = int((u, v) in selected)
    return optimize_and_save(model, path)
