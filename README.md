# Learning to rank arcs for maximum flow interdiction

**Final project · IE 2164: Introduction to Machine Learning**  
Mahmoud A. Elsayed · University of Pittsburgh · Fall 2024

If a network can lose only a few connections, which losses would reduce its throughput the most? This project trains a decision tree and a random forest to predict the loss in throughput when a single arc is removed. It then ranks arcs by the predicted reduction in maximum flow and checks the resulting choices against a Gurobi optimization model.

[Run the demo](#run-the-demo) · [Explore the notebooks](#notebook-workflow) · [Verified results](examples/verified.csv) · [Original experiment notes](Results/README.md)

## One network, two predictions

![A 17-node directed graph. Removing arc 0 to 1 leaves four units of flow. Removing arc 1 to 4 leaves five.](examples/flow.svg)

The first demo network carries **9 units** from node 0 to node 16. With a budget of one, the decision tree selects the same arc as the exact solver. Removing 0 → 1 cuts off both outgoing branches of node 1. The random forest selects 1 → 4, leaving one unit able to travel through 1 → 7 → 12 → 16.

This example illustrates the difference between an arc’s capacity and its effect on the network. Arc 1 → 4 has capacity 15, but its removal reduces flow by only 4. The upstream arc 0 → 1 has capacity 5 and its removal reduces flow by 5.

## Run the demo

The reduced experiment generates four training networks and five test networks locally. It runs all eight notebooks as Python code and needs no external data download. Use Python 3.13 and a working Gurobi license. From the repository root on macOS or Linux, run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run_demo.py
python verify_demo.py
```

[run_demo.py](run_demo.py) writes networks, fitted models, predictions and solver outputs under `demo/`. [verify_demo.py](verify_demo.py) independently enumerates affordable arc sets on these small graphs and computes maximum flow with NetworkX. It checks the Gurobi optimum, each heuristic’s spending and the resulting flow. Compare `demo/verified.csv` with the [recorded run](examples/verified.csv).

### Verified demo results

Each row covers five test networks at two budgets. A match means the heuristic achieved the same residual flow as the exact solver. Excess flow is the heuristic value minus the optimum, in flow units. Lower is better.

| Cost setting | Model | Matches | Mean excess flow |
| --- | --- | ---: | ---: |
| Unit, budgets 1 and 2 | Decision tree | 5 / 10 | 2.1 |
| Unit, budgets 1 and 2 | Random forest | 2 / 10 | 3.4 |
| Variable, budgets 5 and 20 | Decision tree | 7 / 10 | 0.8 |
| Variable, budgets 5 and 20 | Random forest | 5 / 10 | 1.4 |

The decision tree matched the optimum more often in this small run. The sample is too small to establish a general ranking. Variable costs also change which removals are affordable, so match counts across cost settings measure different decisions.

## How the model learns

1. **Label each arc.** Let $F$ denote the original maximum flow and $F_{-e}$ the flow after removing arc $e$. The regression target is the percentage reduction $100(F-F_{-e})/F$ for positive baseline flow.
2. **Describe its position.** Seven features capture the in-degree and out-degree of each endpoint, two normalized layer distances for the tail, and the arc’s capacity relative to the network maximum.
3. **Train two regressors.** The project uses a shuffled arc-level split and five-fold cross-validation to tune tree depth. Arcs from a single graph can appear in both parts of the split. The downstream evaluation uses separately generated test graphs.
4. **Select affordable arcs.** Visit arcs in descending order of predicted disruption. Each removal costs either one unit or the arc’s specified cost. The ranking stays fixed, so the model can miss interactions between removals.
5. **Measure the outcome.** Gurobi minimizes the remaining cut capacity over feasible removal sets. To evaluate a prediction, the code fixes every removal decision and solves for that set’s remaining flow.

## Notebook workflow

For the larger experiment, install JupyterLab with `python -m pip install jupyterlab` and launch `jupyter lab` from the repository root. Run the notebooks in numerical order. The default notebook configuration uses `run/` and can require substantial disk space, solver time and a full Gurobi license. A solve that reaches the one-hour limit stops the workflow before reporting an unproven optimum.

| Stage | Notebook | Output |
| --- | --- | --- |
| 01 | [Generate networks](01_Generate%20networks.ipynb) | Synthetic directed graphs and network details |
| 02 | [Solve to optimality](02_Solve%20to%20optimality.ipynb) | Baseline flows and exact benchmarks |
| 03 | [Construct datasets](03_Construct%20data%20sets.ipynb) | Arc features and single-removal labels |
| 04 | [Train ML models](04_ML%20models.ipynb) | Fitted tree and forest |
| 05 | [Predict disruption](05_Deploy%20ML%20models.ipynb) | Scores for each network |
| 06 | [Evaluate greedy plans](06_Solve%20using%20ML%20models.ipynb) | Residual flow for each plan |
| 07 | [Collect results](07_Obtain%20results.ipynb) | Objectives, gaps and solver timings |
| 08 | [Analyze results](08_Analysis.ipynb) | Matches and mean gaps by network family and budget |

The original [2024 results](Results/README.md) are preserved separately. **The archived variable-cost comparisons contain invalid negative gaps.** The corrected demo above is a new experiment. The full historical study has not been rerun with the corrections.

## Reference

This final project replicates the approach of N. O. Baycik (2022), [Machine learning based approaches to solve the maximum flow network interdiction problem](https://doi.org/10.1016/j.cie.2021.107873), *Computers & Industrial Engineering*, 167, 107873. The synthetic instances and implementation are part of the course project.

[MIT license](LICENSE)
