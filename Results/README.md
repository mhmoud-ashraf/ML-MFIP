# Original Fall 2024 experiment

These CSV files preserve the outputs used in the IE 2164 final project. New runs write to separate directories. See the [verified reduced experiment](../examples/verified.csv) for results from the corrected implementation.

## Reading the archive

- [Training networks](TrainNetworksDetails.csv), [small test networks](SmallTestNetworksDetails.csv) and [large test networks](LargeTestNetworksDetails.csv) describe the original generated graphs. Columns identify the network family, replication, node count, arc count and layers.
- The [small](SmallTestResults_U.csv) and [large](LargeTestResults_U.csv) unit-cost tables use the suffix `_U`. The [small](SmallTestResults_.csv) and [large](LargeTestResults_.csv) variable-cost tables end in an underscore.
- `B` is the budget, `Opt` the recorded exact objective and `ObjVal` the flow remaining after selection. The model identifiers `dt` and `rf` denote the decision tree and random forest. Timing columns report solver seconds and exclude training and prediction.
- For a positive optimum, the percentage gap is 100 times the excess flow divided by the optimum. With a zero optimum the percentage is undefined. The current analysis retains those cases for exact matches and absolute excess.

## Why the variable-cost results need a rerun

For the same network, budget and costs, any feasible choice must leave at least as much flow as the minimum over all choices. The historical small variable-cost table has **385 of 450 rows per model** below the recorded optimum. In the large variable-cost table, the counts are **36 of 39** for the tree and **34 of 39** for the forest. These comparisons cannot support claims about model quality.

The original selection code charged capacity (`c`) instead of removal cost (`b`). The evaluation notebook also used the unit-cost default for variable-cost cases. Finally, it forced selected arcs out but allowed the solver to remove more arcs with leftover budget. The corrected [evaluation code](../GreedyInterdictAlg.py) checks spending and fixes both selected and unselected arcs.

The original large-network generator also used the same dimensions and seed for families 7 and 8. The current generator uses a distinct seed for family 8. Treat the historical rows as an archive, including the summary tables derived from them. Reproducing the corrected large-scale study requires fresh solves.
