import pandas as pd
from datetime import datetime, time
import warnings
import copy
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
from config.constants import start_date, end_date, save_path, grid_save_path
from utils.simulation_runner import simulation_for_all_period

def initialize_ambulance_distribution():
    """
    初始化救護車分配
    
    Returns:
        tuple: (救護車分配, 救護車名稱列表, 救護車等級列表)
    """
    # 讀取原始配置
    df_team_original = load_team_data("./../raw_data/rev_final_臺北市政府消防局各分隊駐地座標.csv")
    
    # 設定救護車數量
    basic_list = [1 for i in range(df_team_original.shape[0])]
    high_list = [0 for i in range(df_team_original.shape[0])]
    
    als_names = ["忠孝", "永吉", "建國", "後港"]
    for i, team in enumerate(df_team_original["Location"]):
        if team in als_names:
            basic_list[i] = 2
        elif team in ["龍山", "雙園"]:
            basic_list[i] = 2
    
    df_team_original["基礎救護車"] = basic_list
    df_team_original["高級救護車"] = high_list
    
    # 建立救護車分配
    team_list = []
    ambulance_name_list = []
    ambulance_level_list = []
    
    for i, row in df_team_original.iterrows():
        team_ambulance_list = []
        team_ambulance_list.extend([
            Ambulance(row["Location"] + "_" + str(i), 0) 
            for i in range(row["基礎救護車"])
        ])
        team_ambulance_list.extend([
            Ambulance(row["Location"] + "_" + str(row["基礎救護車"]+i), 1) 
            for i in range(row["高級救護車"])
        ])
        ambulance_name_list.extend([x.id for x in team_ambulance_list])
        ambulance_level_list.extend([x.level for x in team_ambulance_list])
        team_list.append(Team(row["Location"], team_ambulance_list))
    
    ambulance_distribution = Ambulance_distribution(team_list)
    
    return ambulance_distribution, ambulance_name_list, ambulance_level_list


def run_basic_simulation():
    """
    執行基本模擬
    """
    warnings.filterwarnings("ignore")
    
    # 初始化救護車分配
    ambulance_distribution, ambulance_name_list, ambulance_level_list = initialize_ambulance_distribution()
    
    # 執行模擬
    num_grid = 900
    file = save_path
    # 如果檔案已經存在就不執行模擬
    import os
    if os.path.exists(file):
        print(f"檔案 {file} 已存在，跳過模擬。")
    else:   
        simulation_for_all_period(num_grid, ambulance_distribution, file)
        print("基本模擬完成！")
    return file, ambulance_name_list, ambulance_level_list

def analyze_simulation_results(result_file, ambulance_names, ambulance_levels):
    """
    分析模擬結果
    
    Args:
        result_file: 結果檔案路徑
        ambulance_names: 救護車名稱列表
        ambulance_levels: 救護車等級列表
    """
    # 讀取模擬結果
    df_report_all = pd.read_csv(result_file)
    
    # 建立救護車資料框架
    df_ambulance = pd.DataFrame({
        "車輛id": ambulance_names, 
        "救護車等級": ambulance_levels
    })
    # print(df_ambulance)
    
    # 計算工時
    compute_worktime(df_report_all)
    
    # 顯示救護車工時報告
    print("分析救護車工時...")
    worktime_avg, worktime_std, worktime_min, worktime_max = \
        display_simulation_ambulance_worktime_report_deployment(df_report_all, df_ambulance)
    
    print(f"工時平均: {worktime_avg:.2f}")
    print(f"工時標準差: {worktime_std:.2f}")
    print(f"工時最小值: {worktime_min:.2f}")
    print(f"工時最大值: {worktime_max:.2f}")
    
    # 分析KPI
    print("分析KPI指標...")
    
    
    # 轉換報告為列表
    df_report_list = report_to_list(df_report_all, "發生時間")
    
    # 顯示KPI報告
    # dispatch_cnt, dispatch_kpi_list = display_kpi_concerning_report(df_report_list)
    
    # 顯示時段分析
    print("分析時段分布...")
    display_period_duration(df_report_list)

    # 計算各網格的平均反應時間
    grid_response_time = get_grid_response_time(df_report_all)
    print(grid_response_time)
    grid_response_time.to_csv(grid_save_path)
    
    # 比較歷史與模擬
    # print("比較歷史與模擬結果...")
    # compare_with_historical_data(df_report_list)

def main():
    """主程式入口"""
    print("救護車派遣模擬系統啟動中...")
    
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
    
    # 執行基本模擬
    print("開始執行基本模擬...")
    result_file, ambulance_names, ambulance_levels = run_basic_simulation()
    print(f"模擬完成，結果儲存至: {result_file}")
    
    # 分析結果
    print("開始分析模擬結果...")
    analyze_simulation_results(result_file, ambulance_names, ambulance_levels)
    
    print("所有分析完成！")

if __name__ == "__main__":
    # 執行主程式
    main()
    
    
