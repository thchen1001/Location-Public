# Numerical Experiments for "Approximation Algorithms for Multi-Market Competitive Facility Location Problem with Endogenous Demand and Diminishing Marginal Effect"

This repository contains the source code and datasets to reproduce the numerical experiments presented in our paper: "Approximation Algorithms for Multi-Market Competitive Facility Location Problem with Endogenous Demand and Diminishing Marginal Effect". Please refer to Sections 5 and 6 of the paper for full details on the methodology and experimental results associated with this repository.

## Requirements
* **Environment:** Python 3.12+ and Gurobi Optimizer 11.0+ (with license).
* **Python Libraries**: `gurobipy`, `numpy`, `pandas`, `matplotlib`.

## Experiment Instructions
### Main experiment in Section 5.3
We implement our approximation algorithms, SSA and RRSA, and the two benchmarks (see Section 5.2 in the paper for details) to demonstrate the performance of our algorithm.
* **How to run:** Please navigate to the respective subdirectory and execute `main.py`.

### Time efficiency comparison in Section 5.4
We compare the running time of our algorithms with the method proposed in Lin and Tian (2021) to demonstrate the time efficiency of our algorithms.
* **Note:** For detailed information, please refer to the README.md in the corresponding folder.

### Real-world case study in Section 6
We conduct a real-world study to show how the algorithm can be applied in practice.
* **Note:** For detailed information, please refer to the README.md in the corresponding folder.
