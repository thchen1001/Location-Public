from my_function import *
from my_solver import *
import pandas as pd
import numpy as np
from tqdm import tqdm

# 生成 multimarket problem
df_a = pd.read_csv("data/a_multiply_factor.csv", index_col = 0)
num_facilities = df_a.shape[0] # n
num_markets = df_a.shape[1] # m
df_a = df_a.map(lambda x: round(x))
a = df_a.T.values.tolist()
#f = [0.0089 for _ in range(num_facilities)] # 先設定為10
df_g = pd.read_csv("data/g_param.csv", index_col = 0)
grid_list = [int(i) for i in df_a.columns.tolist()]
gs = [NegExponentialFunction(row['alpha'], row['beta']) for _, row in df_g.iterrows()]
#AmbulanceProblem = MultiMarketProblem(num_markets, num_facilities, a, f, gs)
#solver = MultiMarketApproxSolver()
'''
MultiMarketApproxSolver.record_time = True
sol, time, sol_LP = solver.solve(AmbulanceProblem, relax_sol = True,augmented = True,augmentted2 = True)
print(sol.obj)    
print(sol.get_sol())
print(time)
print(sol_LP)
'''
# 測試不同的 f 值
f_values = np.logspace(-7, 3, 100)  # 從 1e-6 到 1000，共10個值
print("測試的 f 值:", f_values)

'''
f_list = []
obj_list = []
sol_list = []
num_facility_list = []
time_list = []
for f_val in tqdm(f_values):
    f = [f_val for _ in range(num_facilities)]
    # print(f"\n測試建設成本 f = {f_val}")
    f_list.append(f_val)
    
    # 重新創建問題
    test_problem = MultiMarketProblem(num_markets, num_facilities, a, f, gs)
    
    # 求解
    solver = GreedySolver()
    GreedySolver.record_time = True
    sol,time = solver.solve(test_problem)

    obj_list.append(sol.obj)
    sol_list.append(sol.get_sol())
    time_list.append(time)
    num_facility_list.append(sum(sol.get_sol()))

df = pd.DataFrame({'f': f_list, 'obj': obj_list, 'sol': sol_list, 'num_facility': num_facility_list, 'time': time_list})
df.to_csv('result/test_f_result_greedy.csv', index = False)

f_list = []
obj_list = []
sol_list = []
num_facility_list = []
time_list = []
for f_val in tqdm(f_values):
    f = [f_val for _ in range(num_facilities)]
    # print(f"\n測試建設成本 f = {f_val}")
    f_list.append(f_val)
    
    # 重新創建問題
    test_problem = MultiMarketProblem(num_markets, num_facilities, a, f, gs)
    
    # 求解
    solver = MultiMarketOptSolver()
    MultiMarketOptSolver.record_time = True
    sol,time = solver.solve_kink(test_problem)

    obj_list.append(sol.obj)
    sol_list.append(sol.get_sol())
    time_list.append(time)
    num_facility_list.append(sum(sol.get_sol()))

df = pd.DataFrame({'f': f_list, 'obj': obj_list, 'sol': sol_list, 'num_facility': num_facility_list, 'time': time_list})
df.to_csv('result/test_f_result_opt_mip_default.csv', index = False)


f_list = []
obj_list = []
sol_list = []
sol_LP_list = []
num_facility_list = []
time_list = []
for f_val in tqdm(f_values):
    f = [f_val for _ in range(num_facilities)]
    # print(f"\n測試建設成本 f = {f_val}")
    f_list.append(f_val)
    
    # 重新創建問題
    test_problem = MultiMarketProblem(num_markets, num_facilities, a, f, gs)
    
    # 求解
    solver = MultiMarketApproxSolver()
    MultiMarketApproxSolver.record_time = True
    sol,time,sol_LP = solver.solve(test_problem, augmented = False, relax_sol = True)

    obj_list.append(sol.obj)
    sol_list.append(sol.get_sol())
    sol_LP_list.append(sol_LP)
    time_list.append(time)
    num_facility_list.append(sum(sol.get_sol()))

df = pd.DataFrame({'f': f_list, 'obj': obj_list, 'sol': sol_list, 'sol_LP': sol_LP_list, 'num_facility': num_facility_list, 'time': time_list})
df.to_csv('result/test_f_result_approx.csv', index = False)


f_list = []
obj_list = []
sol_list = []
sol_LP_list = []
num_facility_list = []
time_list = []
for f_val in tqdm(f_values):
    f = [f_val for _ in range(num_facilities)]
    # print(f"\n測試建設成本 f = {f_val}")
    f_list.append(f_val)
    
    # 重新創建問題
    test_problem = MultiMarketProblem(num_markets, num_facilities, a, f, gs)
    
    # 求解
    solver = MultiMarketApproxSolver()
    MultiMarketApproxSolver.record_time = True
    sol,time,sol_LP = solver.solve(test_problem, augmented = True, relax_sol = True)

    obj_list.append(sol.obj)
    sol_list.append(sol.get_sol())
    sol_LP_list.append(sol_LP)
    time_list.append(time)
    num_facility_list.append(sum(sol.get_sol()))

df = pd.DataFrame({'f': f_list, 'obj': obj_list, 'sol': sol_list, 'sol_LP': sol_LP_list, 'num_facility': num_facility_list, 'time': time_list})
df.to_csv('result/test_f_result_augmented.csv', index = False)
'''

f_list = []
obj_list = []
sol_list = []
sol_LP_list = []
num_facility_list = []
time_list = []
for f_val in tqdm(f_values):
    f = [f_val for _ in range(num_facilities)]
    # print(f"\n測試建設成本 f = {f_val}")
    f_list.append(f_val)
    
    # 重新創建問題
    test_problem = MultiMarketProblem(num_markets, num_facilities, a, f, gs)
    
    # 求解
    solver = MultiMarketApproxSolver()
    MultiMarketApproxSolver.record_time = True
    sol,time,sol_LP = solver.solve(test_problem, augmented = True, augmented2 = True, relax_sol = True)

    obj_list.append(sol.obj)
    sol_list.append(sol.get_sol())
    sol_LP_list.append(sol_LP)
    time_list.append(time)
    num_facility_list.append(sum(sol.get_sol()))

df = pd.DataFrame({'f': f_list, 'obj': obj_list, 'sol': sol_list, 'sol_LP': sol_LP_list, 'num_facility': num_facility_list, 'time': time_list})
df.to_csv('result/test_f_result_augmented_12.csv', index = False)


f_list = []
obj_list = []
sol_list = []
sol_LP_list = []
num_facility_list = []
time_list = []
for f_val in tqdm(f_values):
    f = [f_val for _ in range(num_facilities)]
    # print(f"\n測試建設成本 f = {f_val}")
    f_list.append(f_val)
    
    # 重新創建問題
    test_problem = MultiMarketProblem(num_markets, num_facilities, a, f, gs)
    
    # 求解
    solver = MultiMarketApproxSolver()
    MultiMarketApproxSolver.record_time = True
    sol,time,sol_LP = solver.solve(test_problem, augmented = False, augmented2 = True, relax_sol = True)

    obj_list.append(sol.obj)
    sol_list.append(sol.get_sol())
    sol_LP_list.append(sol_LP)
    time_list.append(time)
    num_facility_list.append(sum(sol.get_sol()))

df = pd.DataFrame({'f': f_list, 'obj': obj_list, 'sol': sol_list, 'sol_LP': sol_LP_list, 'num_facility': num_facility_list, 'time': time_list})
df.to_csv('result/test_f_result_augmented_2.csv', index = False)




