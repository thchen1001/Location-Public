from pathlib import Path

from my_function import *
from my_solver import *
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

class ExponentialExpenditureFunction(myFunction):
    @classmethod
    def get_name(self):
        return 'ExponentialExpenditureFunction'

    def __init__(self, b, K):
        self.b = b
        self.K = K

    def __str__(self):
        s = NegExponentialFunction.get_name() + '\n'
        s += f'y = {self.b} * (1 - e^(-{self.K}x))'
        return s

    def at(self, x):
        return self.b * (1 - math.exp(-self.K * x))

    def piecewise(self, x_lim):
        pf = PiecewiseFunction()
        for x in range(0, x_lim):
            y = self.at(x)
            s = self.at(x + 1) - self.at(x)
            pf.add_segment(Segment(x, y, s))
        if x_lim > 0:
            pf.add_segment(Segment(x_lim, pf.at(x_lim), 0))
        else:
            pf.add_segment(Segment(0, 0, 0))
        return pf

def generate_lin_and_tian_instance(file_name, K, S, fixed_f = 1):
    lam = float(K)      
    cycle = 16
    m, n = 1000, 100
    eps = 1e-12             # in case of division by zero

    Buying_power = [0.0] * m
    demand = [0.0] * m
    Transport_cost = [[0.0] * n for _ in range(m)]

    with open(f"{file_name}.txt", "r") as f:
        Lines = f.readlines()

    # get b_i and transport cost
    currentMarket = -1
    TC_cost = []
    for count, line in enumerate(Lines):
        if count % cycle == 0:
            currentMarket += 1
            dval = float(line.strip().split()[0])
            demand[currentMarket] = dval
            Buying_power[currentMarket] = dval * 10.0
            TC_cost = []
        else:
            TC_cost += line.strip().split()
            if count % cycle == cycle - 1:
                for j in range(n):
                    Transport_cost[currentMarket][j] = float(TC_cost[j])

    # get d_ij and a_ij (save as float, will convert to int later)
    Transport_cost = np.asarray(Transport_cost, dtype=float)    # (m, n)
    demand_np = np.asarray(demand, dtype=float)                 # (m,)
    D = Transport_cost / (demand_np[:, None] * 3.0 + eps)       # d_ij
    a_float = 1.0 / (D**2 + eps)                                # a_ij = 1/d_ij^2 (float)

    # S = float(np.clip(S_floor, 1.0, S_ceil))
    a_scaled = a_float * S

    # λ' = λ / S in order to keep g_i unchanged
    lam_eff = lam / S if S > 0 else lam

    # change a_scaled to a_int
    a_int = np.rint(a_scaled).astype(int).tolist()

    # fixed construction cost f_j
    f = [fixed_f] * n

    # generate the effective demand function
    gs = [ExponentialExpenditureFunction(Buying_power[i], lam_eff) for i in range(m)]

    return MultiMarketProblem(m, n, a_int, f, gs)

def exper_lin_and_tian():
    output_dir = Path("outputs")
    output_dir.mkdir(parents=True, exist_ok=True)
    summary_xlsx = output_dir / "multiMarketLinAndTian.xlsx"

    f = pd.DataFrame(columns = ['S', 'f', 'file', 'lambda', 'z_app', 'z_app_augmented',
                                't_app', 't_app_augmented', 'selected_app', 'selected_app_augmented'])
    
    for S in [500, 1000, 2000]:
        for fixed_f in [100, 125, 150, 175, 200]:
            for file_name in ['capa', 'capb', 'capc']:
                for K in [1, 2, 4]:
                    smi = generate_lin_and_tian_instance(file_name, K, S, fixed_f)

                    mmas = MultiMarketApproxSolver()
                    MultiMarketApproxSolver.record_time = True

                    mma_sol, mma_time = mmas.solve(smi, augmented = False, situation=f'multiMarket_LP_solution_{file_name}_lambda_{K}_S_{S}_f_{fixed_f}_augmented_{False}')
                    mmaa_sol, mmaa_time = mmas.solve(smi, augmented = True, situation=f'multiMarket_LP_solution_{file_name}_lambda_{K}_S_{S}_f_{fixed_f}_augmented_{True}')

                    selected_app = mma_sol.get_sol().count(1)
                    selected_app_augmented = mmaa_sol.get_sol().count(1)

                    f.loc[len(f)] = [S, fixed_f, file_name, K, mma_sol.obj, mmaa_sol.obj,
                                    mma_time, mmaa_time, selected_app, selected_app_augmented]

                f.to_excel(summary_xlsx, index = False)


# =====
if __name__ == '__main__':
    exper_lin_and_tian()