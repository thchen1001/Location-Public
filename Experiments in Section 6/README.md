# MultiMarketLoc Ambulance Case Study

The "Experiments and Results" section describes the problem setting of ambulance dispatching and presents the steps and results of using ambulance dispatching as an experimental instance for the MultiMarketLoc paper. The "Code Description" section further explains the location of each step in the codebase mentioned in "Experiments and Results," and also describes the modifications made relative to the original paper's code.

---

## Experiments and Results

### 1 Ambulance Deployment Problem

Taipei City has 45 ambulance squads. Given that each squad already has one base ambulance, the goal is to add a second ambulance to selected squads in order to reduce the response time of each ambulance dispatch while balancing the cost of additional ambulances.

### 2 Formulation as a MultiMarketLoc Problem

Each ambulance squad ($J$) is treated as a facility in MultiMarketLoc. Additionally, we divide Taipei City into 30 × 30 grids based on latitude and longitude, where each grid cell ($I$) is treated as a market. We then generate the parameters $a_{ij}$ (the benefit that adding a second ambulance to squad $j$ brings to grid cell $i$) and $g_i(A)$ for the ambulance deployment problem, and use the algorithms designed for MultiMarketLoc in the paper to determine which squads should be assigned a second ambulance.

#### 2.1 Generating $a_{ij}$

We use Google Directions API to compute the off-peak driving time from each squad to each grid cell (since ambulances can typically travel without traffic congestion), generating $d_{ij}$ (in minutes).

$$a_{ij} = \frac{A}{d_{ij}^2}$$

where $A = 1979.96$ is a constant chosen so that the average of all $a_{ij}$ equals 10.

#### 2.2 Generating $g_i(A)$

##### 2.2.1 Simulation System

To generate the parameters of $g_i(A)$, we implemented a simulation system to produce data points. The simulation system uses historical incident data from Taipei City, including the time, location, and total number of dispatched ambulances for each incident. The simulation period spans from 2023/1/1 8:00 to 2023/3/1 8:00. After excluding grid cells with no incidents during this period, a total of 332 grid cells remain (the average of $a_{ij}$ mentioned in Section 2.1 only considers these grid cells).

The simulation system takes an ambulance deployment configuration as input, simulates all incidents during the period, dispatches an ambulance for each incident, and generates the corresponding response time (from incident occurrence to ambulance arrival on scene). The average response time for each grid cell can then be computed from the simulation results.

##### 2.2.2 Generating the $g_i(A)$ Function

In the ambulance deployment problem, $A$ represents the total benefit that second ambulances from all squads bring to grid cell $i$. The function $g_i(A)$ computes the effective demand of grid cell $i$ given the total benefit $A$ under a certain ambulance deployment configuration. We assume that as $A$ increases, the effective demand exhibits diminishing marginal returns, and therefore define

$$g_i(A) = \alpha_i (1 - e^{-\beta_i A})$$

We use a total of $1 + \binom{45}{1} + \binom{45}{2} = 1036$ configurations to simulate ambulance dispatching, including the configuration where no squad has a second ambulance, configurations where exactly one squad has a second ambulance, and configurations where exactly two squads have second ambulances. This provides 1036 data points for each grid cell $i$ to fit $g_i(A)$.

Given an ambulance deployment configuration, a simulation result is generated. For a grid cell $i$, a smaller average response time indicates greater effective demand. Therefore, the effective demand for a specific configuration is defined as

> $\max(\text{average response time of grid cell } i \text{ across all configurations}) - \text{average response time of grid cell } i \text{ under the given configuration}$

With 1036 data points of $A$ and effective demand for each grid cell, we can find the $g_i(A)$ that minimizes the MSE between the data points and the fitted result.

**Related Data:**
- Original ambulance dispatch data cannot be made public due to the non-disclosure agreement with the data provider.
- `generate_ambulance_instance_code/df_r_squared_2month.csv` records the $R^2$ of the fitted curve for each grid cell.
- `generate_ambulance_instance_code/g_param.csv` records the fitted $g_i$ parameters for each grid cell.

### 3 MultiMarketLoc Ambulance Deployment Experiment

Section 2 formulates the ambulance deployment problem as a MultiMarketLoc instance. However, since the cost of adding a second ambulance to a squad is difficult to determine in practice, we present the optimal solutions under different values of $f_j$ (10 values generated in log-uniform spacing from $10^{-7}$ to $10^3$), and show the results of four algorithms: RRSA, extended RRSA, greedy, and optimal.

The extended RRSA is a further extension of the original extended RRSA in the paper, with two additional types of candidate solutions:

1. Sort the facilities with fractional LP_sol values in descending order, set the top k (from 1 to p) facilities to 1 and the rest to 0 (p candidates in total).
2. Sort the facilities with fractional LP_sol values in descending order, set the top k (from 1 to p) facilities along with facilities that have LP_sol equal to 1 to 1, and the rest to 0 (p candidates in total).

#### Experiment Result Charts

<figure>
  <img src="visualization/fig1_obj_vs_f.png" alt="Figure 1: Objective value under different f">
  <figcaption>Figure 1: Objective value under different f</figcaption>
</figure>

<figure>
  <img src="visualization/fig2_num_facility_vs_f.png" alt="Figure 2: Number of squads with a second ambulance under different f">
  <figcaption>Figure 2: Number of squads with a second ambulance under different f</figcaption>
</figure>

<figure>
  <img src="visualization/fig3_time_vs_f.png" alt="Figure 3: Solver execution time under different f">
  <figcaption>Figure 3: Solver execution time under different f</figcaption>
</figure>

<figure>
  <img src="visualization/fig4_optimality_gap_vs_f.png" alt="Figure 4: Optimality gap under different f">
  <figcaption>Figure 4: Optimality gap under different f</figcaption>
</figure>

**Related Data:**

Detailed experiment results are stored in the `multiMarketLoc_codes_ambulance_251005/result` directory. Each file corresponds to one algorithm and records the obj (objective value), solution, num_facility, and time for each $f$. The mapping between algorithms and file names is as follows:

- opt: `test_f_result_opt.csv`
- greedy: `test_f_result_greedy.csv`
- RRSA: `test_f_result_approx.csv`
- extended RRSA: `test_f_result_augmented_12.csv`

---

## Code Description

The experiment code is divided into two parts. The first part, `generate_ambulance_instance_code`, generates the parameters corresponding to the Taipei City ambulance dispatching experiment, including $a_{ij}$ and $g_i(A)$. The second part, `multiMarketLoc_codes_ambulance_251005`, uses the parameters generated in the first part to select ambulance locations using the algorithms described in the paper and slightly modified versions.

### 1 Generating $a_{ij}$ and $g_i(A)$

#### 1.1 Simulation

`generate_ambulance_instance_code/simulation_system` contains the ambulance simulation system. Running `run_multiple_amb_distribution_simulation.py` in the same directory generates simulation results for a specified time period.

#### 1.2 Generating $a_{ij}$ and $g_i(A)$

Implemented in `generalize_find_g_step.ipynb`. The corresponding output files are `a_multiply_factor.csv` and `g_param.csv`. Copies of these files are also placed in `multiMarketLoc_codes_ambulance_251005/data` for use in the second stage.

### 2 MultiMarketLoc Ambulance Deployment Experiment

`ambulance_test.py` computes the optimal ambulance deployment for each $f$. It uses the original algorithms and code (`multiMarketLoc_codes_ambulance_251005/my_solver.py`), with modifications to the class `MultiMarketApproxSolver()` by adding the parameter `augmented2` to the `solve()` method:

- To run RRSA as described in "Experiments and Results": `augmented = False`, `augmented2 = False`
- To run extended RRSA as described in "Experiments and Results": `augmented = True`, `augmented2 = True`

Experiment results are visualized in `ambulance_research.ipynb`.
