from datetime import datetime

time_point_names = ['派遣時間', '出勤時間', '到達時間', '離開時間', '到院時間', '離院時間', '返隊時間']
time_names = ["派遣時間長", "出車時間長", "旅行時間長", "現場時間長", "運送時間長", "醫院停留時間長", "返隊時間長"]
als_names = ["忠孝", "永吉", "建國", "後港"]

# 時間間隔對照表
turn_out_time = {"mu": 1.23 * 60, "sigma": 1.13 * 60}
return_duration_1 = {"shape": 0.39, "scale": 24.9 * 60}
dispatch_basic_duration = {"shape": 4.97, "scale": 10.05}
travel_adj = 1 #1.36
transport_adj = 1 #1.38
return_adj = 1 #1.15

colors = {"歷史": "blue", "模擬": "orange"}

# KPI 名稱
kpi_names = ["派遣時間長", "出車時間長", "旅行時間長"]

# 時段數量
periods = [i for i in range(1, 15)]

start_date = datetime(2023, 2, 1, 8, 0)
end_date = datetime(2023, 3, 1, 8, 0)

save_path = "./../simulation_results_experiment/grid_900_basic_20230102_all_not_dual.csv"
grid_save_path = "./../grid_response_times/grid_900_basic_20230102_all_not_dual.csv"