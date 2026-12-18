import os
import json
from pathlib import Path
import networkx as nx
import gurobipy as gp
from gurobipy import GRB
#%%
def create_model (G: nx.DiGraph, name: str, B: int, unit_cost: bool) -> gp.Model:
    # Parameters
    c = nx.get_edge_attributes(G, "c")
    b = nx.get_edge_attributes(G, "b")
    s = "0" if "0" in G else 0
    t = type(s)(G.number_of_nodes() - 1)

    # Initialize the model
    env = gp.Env(empty=True)
    env.setParam('OutputFlag', 0) # suppress Gurobi output
    env.setParam('TimeLimit', 60*60) # set the time limit to 60 minutes
    env.setParam("MIPGap", 0)
    env.start()
    m = gp.Model(name, env) # model constructor

    # Decision variables
    beta = m.addVars(G.edges, vtype=GRB.BINARY, name="beta")
    z = m.addVars(G.edges, vtype=GRB.BINARY, name="z")
    pi = m.addVars(G.nodes, vtype=GRB.BINARY, name="pi")

    # Objective function
    obj = gp.quicksum(c[u,v] * beta[u,v] for u,v in G.edges)
    m.setObjective(obj, GRB.MINIMIZE)

    # Constraints
    constr1 = m.addConstrs((beta[u,v] + z[u,v] + pi[u] - pi[v] >= 0 for u,v in G.edges), name="constr1")
    constr2 = m.addConstr(pi[t] - pi[s] >= 1, name="constr2")
    if unit_cost:
        constr3 = m.addConstr((gp.quicksum(z[u,v] for u,v in G.edges) <= B), name="constr3")
    else:
        constr3 = m.addConstr((gp.quicksum(b[u,v] * z[u,v] for u,v in G.edges) <= B), name="constr3")

    # Update the model
    m.update()

    return m

def optimize_and_save(m, path):
    m.optimize()
    if m.Status != GRB.OPTIMAL:
        raise RuntimeError(f"{m.ModelName}: expected an optimal solve, got status {m.Status}")
    for ext in ("mps", "sol", "lp", "json"):
        folder = Path(path) / ext
        folder.mkdir(parents=True, exist_ok=True)
        m.write(str(folder / f"{m.ModelName}.{ext}"))
    return m


def solve_model(G, filename, path, B, unit_cost):
    return optimize_and_save(create_model(G, filename, B, unit_cost), path)


def load_model (filename: str, path: str, format: str="mps") -> gp.Model:
    env = gp.Env(empty=True)
    env.setParam('OutputFlag', 0) # suppress Gurobi output
    env.setParam("MIPGap", 0)
    env.start()
    m = gp.read(os.path.join(path, format, f"{filename}.{format}"), env)
    m.optimize()
    return m

def load_sol (filename: str, path: str, format: str="sol") -> dict:
    with open(os.path.join(path, format, f"{filename}.{format}"), 'r') as file:
        return {line.split()[0]: float(line.split()[1]) for line in file if '#' not in line}

def load_json (filename: str, path: str, format: str="json") -> dict:
    with open(os.path.join(path, format, f"{filename}.{format}"), 'r') as file:
        return json.load(file)['SolutionInfo']
