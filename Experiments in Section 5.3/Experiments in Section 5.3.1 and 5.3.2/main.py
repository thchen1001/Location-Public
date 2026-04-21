from my_function import *
from my_solver import *
from instanceGenerator import *
from pathlib import Path
import pandas as pd

def singleMarket_test():
    n = 5
    smi = generate_singleMarket_instance(n, piecewise = True, beta_max = 0.5, mode = 'random')
    smi.to_file('./singleMarket_example.txt')

    smos = SingleMarketOptSolver()
    smas = SingleMarketApproxSolver()

    smosol = smos.solve_kink(smi)
    smosol.print_profit()
    smasol = smas.solve(smi)
    smasol.print_profit()
    print(smasol.obj / smosol.obj)

def multiMarket_test():
    m = 5
    n = 20
    mmi = generate_multiMarket_instance(m = m, n = n, piecewise = True, beta_max = 1, mode = 'random')
    mmi.to_file('./multiMarket_example.txt')

    mmos = MultiMarketOptSolver()
    mmas = MultiMarketApproxSolver()

    mmosol = mmos.solve_kink(mmi)
    mmosol.print_profit()
    mmasol = mmas.solve(mmi, augmented = True)
    mmasol.print_profit()
    print(mmasol.obj / mmosol.obj)

def get_folder_path(m, n, beta, is_piecewise, mode, B_rate = 0.4):
    m_str = f'm{m:02d}'
    n_str = f'n{n:02d}'
    b_str = f'b{int(beta * 100):03d}'
    p_char = 'p' if is_piecewise else 's'
    m_char = mode[0]  # 'r'andom -> 'r', 's'imilar -> 's'
    B_str = f'B{int(B_rate * 10):02d}'

    prefix = './data/' + ('single' if m == 1 else 'multi') + '-market problem'
    folder_name = f'{m_str}_{n_str}_{b_str}_{p_char}_{m_char}_{B_str}'
    folder_path = f'{prefix}/{folder_name}'
    return folder_path

def singleMarket_generate():
    random.seed(0)
    exper_cnt = 50
    for n in [10, 20, 50]:
        for beta in [0.5, 0.75, 1]:
            for is_piecewise in [True, False]:
                for mode in ['random', 'similar']:
                    folder_path = get_folder_path(1, n, beta, is_piecewise, mode)
                    path = Path(folder_path)
                    path.mkdir(parents = True, exist_ok = True)

                    for exp in range(1, exper_cnt + 1):
                        smi = generate_singleMarket_instance(n, piecewise = is_piecewise, beta_max = beta, mode = mode)
                        smi.to_file(f'{folder_path}/ins_{exp:02d}.txt')

def multiMarket_generate(is_piecewise):
    random.seed(1)
    exper_cnt = 50
    for m in [2, 5, 10]:
        for n in [10, 20, 50]:
            for beta in [0.5, 0.75, 1]:
                for mode in ['random', 'similar']:
                    folder_path = get_folder_path(m, n, beta, is_piecewise, mode)
                    path = Path(folder_path)
                    path.mkdir(parents = True, exist_ok = True)

                    for exp in range(1, exper_cnt + 1):
                        smi = generate_multiMarket_instance(m, n, piecewise = is_piecewise, beta_max = beta, mode = mode)
                        smi.to_file(f'{folder_path}/ins_{exp:02d}.txt')

def singleMarket_run():
    f = pd.DataFrame(columns = ['no', 'n', 'beta', 'shape', 'relation',
                                'z_opt', 'z_app', 'z_grd',
                                'r_app', 'r_grd',
                                't_opt', 't_app', 't_grd'])

    random.seed(0)
    exper_cnt = 50
    for n in [10, 20, 50]:
        for beta in [0.5, 0.75, 1]:
            for is_piecewise in [True, False]:
                for mode in ['random', 'similar']:
                    print(n, beta, is_piecewise, mode)
                    folder_path = get_folder_path(1, n, beta, is_piecewise, mode)

                    for exp in range(1, exper_cnt + 1):
                        print(exp, end = ' ' if exp != exper_cnt else '\n')
                        smi = generate_singleMarket_instance(n)            # just a fake instance
                        smi.read_file(f'{folder_path}/ins_{exp:02d}.txt')  # now read the true instance

                        smos = SingleMarketOptSolver()
                        smas = SingleMarketApproxSolver()
                        gs = GreedySolver()

                        SingleMarketOptSolver.record_time = True
                        SingleMarketApproxSolver.record_time = True
                        GreedySolver.record_time = True

                        smo_sol, smo_time = smos.solve_kink(smi)
                        sma_sol, sma_time = smas.solve(smi)
                        grd_sol, grd_time = gs.solve(smi)

                        sma_gap = sma_sol.obj / smo_sol.obj
                        grd_gap = grd_sol.obj / smo_sol.obj

                        f.loc[len(f)] = [exp, n, beta, 'P' if is_piecewise else 'N', mode,
                                        smo_sol.obj, sma_sol.obj, grd_sol.obj,
                                        sma_gap, grd_gap,
                                        smo_time, sma_time, grd_time]

                    f.to_excel('./singleMarket.xlsx', index = False)

def multiMarket_run(is_piecewise):
    f = pd.DataFrame(columns = ['no', 'm', 'n', 'beta', 'shape', 'relation',
                                'z_opt', 'z_app', 'z_app_augmented', 'z_grd',
                                'r_app', 'r_app_augmented', 'r_grd',
                                't_opt', 't_app', 't_app_augmented', 't_grd'])

    random.seed(1)
    exper_cnt = 50
    for m in [2, 5, 10]:
        for n in [10, 20, 50]:
            for beta in [0.5, 0.75, 1]:
                for mode in ['random', 'similar']:
                    folder_path = get_folder_path(m, n, beta, is_piecewise, mode)
                    print(m, n, beta, is_piecewise, mode)

                    for exp in range(1, exper_cnt + 1):
                        print(exp, end = ' ' if exp != exper_cnt else '\n')
                        mmi = generate_multiMarket_instance(m, n)          # just a fake instance
                        mmi.read_file(f'{folder_path}/ins_{exp:02d}.txt')  # now read the true instance

                        mmos = MultiMarketOptSolver()
                        mmas = MultiMarketApproxSolver()
                        gs = GreedySolver()

                        MultiMarketOptSolver.record_time = True
                        MultiMarketApproxSolver.record_time = True
                        GreedySolver.record_time = True

                        mmo_sol, mmo_time = mmos.solve_kink(mmi)
                        mma_sol, mma_time = mmas.solve(mmi, augmented = False)
                        mmaa_sol, mmaa_time = mmas.solve(mmi, augmented = True)
                        grd_sol, grd_time = gs.solve(mmi)

                        mma_gap = mma_sol.obj / mmo_sol.obj
                        mmaa_gap = mmaa_sol.obj / mmo_sol.obj
                        grd_gap = grd_sol.obj / mmo_sol.obj

                        f.loc[len(f)] = [exp, m, n, beta, 'P' if is_piecewise else 'N', mode,
                                        mmo_sol.obj, mma_sol.obj, mmaa_sol.obj, grd_sol.obj,
                                        mma_gap, mmaa_gap, grd_gap,
                                        mmo_time, mma_time, mmaa_time, grd_time]

                    g_str = 'piecewise' if is_piecewise else 'smooth'
                    f.to_excel(f'./multiMarket_{g_str}.xlsx', index = False)

# =====
if __name__ == '__main__':
    # singleMarket_generate()
    singleMarket_run()

    # Note: since the execution time is quite long, we split the experiment into two parts
    # multiMarket_generate(is_piecewise = True)
    # multiMarket_generate(is_piecewise = False)
    # multiMarket_run(is_piecewise = True)
    # multiMarket_run(is_piecewise = False)

    # singleMarket_test()
    # multiMarket_test()
