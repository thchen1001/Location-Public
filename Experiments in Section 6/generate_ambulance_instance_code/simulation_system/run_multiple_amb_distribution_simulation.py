import pandas as pd
from datetime import datetime, time
import warnings
import copy
import os
from tqdm import tqdm
from core.models import Patient, Case, Ambulance, Team, Ambulance_distribution
from core.simulation import Simulation
from utils.data_loader import read_distance_duration_table, load_team_data, load_case_data, create_time_dataframes, filter_case_data_by_time
from config.settings import setup_environment
from analysis.kpi_analyzer import compute_worktime, report_to_list, time_range_list, get_grid_response_time
from utils.data_loader import create_time_ranges
from analysis.visualization import (
    display_kpi_concerning_report, 
    display_period_duration,
    display_period_avg_time,
    display_simulation_ambulance_worktime_report_deployment
)
from config.constants import start_date, end_date, save_path
from utils.simulation_runner import simulation_for_all_period
from itertools import combinations
import random

def initialize_ambulance_distribution(df_team_amb: pd.DataFrame):
    """
    初始化救護車分配
    
    Returns:
        tuple: (救護車分配, 救護車名稱列表, 救護車等級列表)
    """
    
    # 建立救護車分配
    team_list = []
    ambulance_name_list = []
    
    for i, row in df_team_amb.iterrows():
        team_ambulance_list = []
        team_ambulance_list.extend([
            Ambulance(row["Location"] + "_" + str(i), 0) 
            for i in range(row["基礎救護車"])
        ])
        ambulance_name_list.extend([x.id for x in team_ambulance_list])
        team_list.append(Team(row["Location"], team_ambulance_list))
    
    ambulance_distribution = Ambulance_distribution(team_list)
    
    return ambulance_distribution

def analyze_simulation_results(result_file, grid_save_path):
    """
    分析模擬結果
    
    Args:
        result_file: 結果檔案路徑
    """
    # 讀取模擬結果
    df_report_all = pd.read_csv(result_file)

    # 計算各網格的平均反應時間
    grid_response_time = get_grid_response_time(df_report_all)
    # print(grid_response_time)
    grid_response_time.to_csv(grid_save_path)
    

def run_simulation(ambulance_distribution: Ambulance_distribution, file: str):
    """
    執行基本模擬
    """
    warnings.filterwarnings("ignore")
    
    # 執行模擬
    num_grid = 900
    # 如果檔案已經存在就不執行模擬
    if os.path.exists(file):
        print(f"檔案 {file} 已存在，跳過模擬。")
    else:   
        print(f"開始模擬 {file}...")
        simulation_for_all_period(num_grid, ambulance_distribution, file)
        # print("基本模擬完成！")
    return file


def main():
    """主程式入口"""
    
    # 設定環境
    setup_environment()
    print("環境設定完成")

    # 建立時間範圍
    global start_date, end_date
    # 使用已導入的 time_range_list 變數
    time_range_list = create_time_ranges(start_date, end_date)
    print(f"時間範圍: {start_date} ~ {end_date}")
    # 直接設定 kpi_analyzer 模組中的 time_range_list
    from analysis import kpi_analyzer
    kpi_analyzer.time_range_list = time_range_list
    # print(kpi_analyzer.time_range_list)
    # 讀取分隊資料
    df_team = load_team_data("./../raw_data/rev_final_臺北市政府消防局各分隊駐地座標.csv")
    team_locations = df_team["Location"].tolist()
    
    # try 其中一個分隊多一輛救護車：45 
    for team in df_team["Location"]:
        df_team_amb = df_team.copy()
        df_team_amb["基礎救護車"] = 1
        df_team_amb.loc[df_team_amb["Location"] == team, "基礎救護車"] = 2
        ambulance_distribution = initialize_ambulance_distribution(df_team_amb)
        result_save_path = "./../simulation_results_experiment/202302/45+1/45+1_" + team + ".csv"
        run_simulation(ambulance_distribution, result_save_path)
        grid_save_path = "./../grid_response_times/202302/45+1/45+1_" + team + ".csv"
        analyze_simulation_results(result_save_path, grid_save_path)
    

    # try 其中兩個分隊各多一輛救護車： C(45, 2) = 990 種可能
    team_locations = df_team["Location"].tolist()
    for i, team1 in enumerate(team_locations):
        for team2 in team_locations[i+1:]:  # 只取後面的分隊，避免重複組合
            df_team_amb = df_team.copy()
            df_team_amb["基礎救護車"] = 1
            df_team_amb.loc[df_team_amb["Location"] == team1, "基礎救護車"] = 2
            df_team_amb.loc[df_team_amb["Location"] == team2, "基礎救護車"] = 2
            ambulance_distribution = initialize_ambulance_distribution(df_team_amb)
            result_save_path = "./../simulation_results_experiment/202302/45+2/45+2_" + team1 + "_" + team2 + ".csv"
            run_simulation(ambulance_distribution, result_save_path)
            grid_save_path = "./../grid_response_times/202302/45+2/45+2_" + team1 + "_" + team2 + ".csv"
            analyze_simulation_results(result_save_path, grid_save_path)
    
    # 45 分隊皆放一台    
    df_team_amb = df_team.copy()
    df_team_amb["基礎救護車"] = 1
    ambulance_distribution = initialize_ambulance_distribution(df_team_amb)
    result_save_path = "./../simulation_results_experiment/202302/45.csv"
    run_simulation(ambulance_distribution, result_save_path)
    grid_save_path = "./../grid_response_times/202302/45.csv"
    analyze_simulation_results(result_save_path, grid_save_path)
    print("所有分析完成！")
    
    
if __name__ == "__main__":
    # 執行主程式
    main()