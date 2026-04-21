# Experiment Code Overview

Scripts for multi-market facility location experiments in the spirit of Lin & Tian, using the ORLib instances capa / capb / capc. Each file is described below.

## lin_and_tian_exp.py

### Purpose

`lin_and_tian_exp.py` builds multi-market instances and runs the heuristic solver over a grid of parameters. Results are written to an Excel workbook.

### Logic

1. **Data and parameters**
   - `generate_lin_and_tian_instance` reads capa, capb, and capc data and builds a `MultiMarketProblem` from lambda, S, fixed opening cost, etc.
   - Coefficients \(a_{ij}\) are scaled by S, rounded to integers, and each market gets its demand function.

2. **Solving**
   - For each combination (S, f, file, lambda):
     - Build a `MultiMarketProblem`
     - Call `MultiMarketApproxSolver().solve()` with `augmented=False` and `augmented=True`
     - Record objective value, runtime, and number of open facilities
   - Write the table to `outputs/multiMarketLinAndTian.xlsx` (the `outputs` directory is created if missing).

3. **`my_solver.py`**
   - `MultiMarketApproxSolver.solve()` implements the multi-market procedure.
   - Other construction and evaluation utilities follow the shared `my_solver.py` codebase.

## lin_and_tian_exp_export_solutions.py

### Purpose

Uses the **same parameter grid** as `lin_and_tian_exp.exper_lin_and_tian` for every instance:

- Import `generate_lin_and_tian_instance` from `lin_and_tian_exp` and build `MultiMarketProblem`;
- Run `MultiMarketApproxSolver` once with `augmented=False` (column suffix `_app`) and once with `augmented=True` (suffix `_aug`);
- Export the full binary solution \(x \in \{0,1\}^{100}\) (\(x_j=1\) means candidate facility \(j\) is open), plus objectives, times, and revenue / fixed-cost breakdown for reproducibility and checks.

Parameter grid:

- \(S \in \{500, 1000, 2000\}\)
- `fixed_f` (identical fixed cost \(f_j\) for all \(j\)) \(\in \{100, 125, 150, 175, 200\}\)
- `file` \(\in\) \{capa, capb, capc\}
- `lambda` (loop variable `K` in code) \(\in \{1, 2, 4\}\)

Model link: for each market \(i\), effective demand is \(g_i(w_i)\) with \(w_i = \sum_j a_{ij} x_j\); \(b_i\) is buying power (from data and the generator). The column named `lambda` is the \(\lambda\) setting in the paper sense; inside the instance it is combined with S as \(\lambda/S\), consistent with `generate_lin_and_tian_instance`.

### Dependencies and how to run

- **Data files**: `capa.txt`, `capb.txt`, and `capc.txt` in the working directory (same folder as the scripts, or your chosen project root).
- **Packages**: `numpy`, `pandas`, `openpyxl` (for xlsx), `gurobipy` and a **Gurobi license**.
- **Working directory**: run from the directory that contains the data files, for example:

```bash
python lin_and_tian_exp_export_solutions.py
```

### Output files (default `./outputs/` relative to the working directory)

| File | Description |
|------|-------------|
| `lin_tian_solutions_full.xlsx` | Wide table: summary columns + `x_app_0`…`x_app_99` + `x_aug_0`…`x_aug_99` |
| `lin_tian_solutions_full.jsonl` | One JSON object per line, including `x_app` and `x_aug` arrays for programmatic use |
| `lin_tian_solutions_repro_info.txt` | Python, numpy, pandas, and gurobipy versions for environment reproduction |

### Reproducibility note

Different Gurobi builds or hardware can change the LP relaxation slightly and thus the candidate set of the approximation. For stricter bitwise reproducibility you can fix random seeds on the `Model` (see `my_solver.MultiMarketOptSolver`). Keep `repro_info` and a record of the data files with any archived results.

### Column reference (`lin_tian_solutions_full.xlsx`)

| Column | Meaning |
|--------|---------|
| `S` | Attractiveness scaling: computed \(a_{ij}\) are multiplied by `S`, then rounded to an integer matrix. |
| `fixed_f` | Fixed opening cost \(f_j\) per facility (same for all \(j\) in this experiment). |
| `file` | Data source: `capa` / `capb` / `capc` (matching `.txt`). |
| `lambda` | Demand-function \(\lambda\); the loop uses `K` \(\in \{1,2,4\}\). |
| `z_app` | Objective (profit) for `augmented=False`. |
| `z_aug` | Objective for `augmented=True`. |
| `t_app` | Time (seconds) for the `_app` solve. |
| `t_aug` | Time (seconds) for the `_aug` solve. |
| `n_open_app` | Number of ones in `x_app` (open facilities). |
| `n_open_aug` | Number of ones in `x_aug`. |
| `revenue_app` | Total revenue recomputed from `x_app`: \(\sum_i g_i(\sum_j a_{ij} x_j)\). |
| `construction_cost_app` | Total fixed cost from `x_app`: \(\sum_j f_j x_j\). |
| `profit_recompute_app` | `revenue_app - construction_cost_app`; should match `z_app` up to tiny float noise. |
| `delta_z_app` | `profit_recompute_app - z_app`; should be near zero. |
| `revenue_aug` | Same as `revenue_app` for `x_aug`. |
| `construction_cost_aug` | Same as `construction_cost_app` for `x_aug`. |
| `profit_recompute_aug` | Should match `z_aug`. |
| `delta_z_aug` | `profit_recompute_aug - z_aug`. |
| `open_facilities_app` | **0-based** indices \(j\) with \(x_j=1\), comma-separated. |
| `open_facilities_aug` | Same for `x_aug`. |
| `x_app_0` … `x_app_99` | Full 0/1 solution, \(j=0,\ldots,99\). |
| `x_aug_0` … `x_aug_99` | Full augmented solution. |

### JSON Lines (`lin_tian_solutions_full.jsonl`)

Each line is one JSON object with keys aligned to the summary columns above, plus:

- `x_app`, `x_aug`: length-100 integer arrays;
- `obj_multiMarketSolution_app`, `obj_multiMarketSolution_aug`: objectives recomputed via `MultiMarketSolution`; should match `z_app` and `z_aug` for programmatic checks.

## Small change in `my_solver.py`

- Around line 369, the test for an LP value equal to 1 was relaxed:
  - Previously: `sol_LP[j] == 1`
  - Now: `abs(sol_LP[j] - 1) < 0.001`

All other logic matches the original version.
