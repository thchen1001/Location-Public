# KPI 分析器

import pandas as pd
import statistics
from config.constants import time_names, kpi_names

def get_time_mean(df_report_all):
    """
    計算各時間指標的平均值
    
    Args:
        df_report_all: 報告資料
    
    Returns:
        list: 各時間指標的平均值列表
    """
    time_mean_list = []
    df_report_all["任務時間長"] = 0
    
    for time in time_names:
        time_mean = df_report_all[time].mean()
        time_mean_list.append(time_mean)
        df_report_all["任務時間長"] += df_report_all[time].fillna(0)
    
    time_mean_list.append(df_report_all["任務時間長"].mean())
    return time_mean_list

def get_KPI_seperate(df_report):
    """
    分別計算各KPI指標
    
    Args:
        df_report: 報告資料
    
    Returns:
        list: KPI指標列表
    """
    df_kpi_list = []
    
    for kpi in kpi_names:
        # 處理單車派遣任務
        list1 = []
        list1.append(df_report[(df_report["救護車等級"] == 0) & (df_report["雙軌"] == False)][kpi].mean())
        list1.append(df_report[(df_report["救護車等級"] == 1) & (df_report["雙軌"] == False)][kpi].mean())
        list1.append(df_report[df_report["雙軌"] == False][kpi].mean())
        
        # 處理雙軌派遣任務
        list2 = []
        list2.append(df_report[(df_report["救護車等級"] == 0) & (df_report["雙軌"] == True)][kpi].mean())
        list2.append(df_report[(df_report["救護車等級"] == 1) & (df_report["雙軌"] == True)][kpi].mean())
        list2.append(df_report[df_report["雙軌"] == True][kpi].mean())
    
        df_kpi_list.append(pd.DataFrame({
            "單車派遣": list1, 
            "雙軌派遣": list2
        }, index=["基礎救護車", "高級救護車", "所有救護車"]))
    
    return df_kpi_list

def get_KPI(df_report):
    """
    計算反應時間KPI
    
    Args:
        df_report: 報告資料
    
    Returns:
        pd.DataFrame: KPI指標表
    """
    df_report["反應時間長_"] = df_report["旅行時間長"] + df_report["出車時間長"] + df_report["派遣時間長"]
    
    # 處理單車派遣任務
    list1 = []
    list1.append(df_report[(df_report["救護車等級"] == 0) & (df_report["雙軌"] == False)]["反應時間長_"].mean())
    list1.append(df_report[(df_report["救護車等級"] == 1) & (df_report["雙軌"] == False)]["反應時間長_"].mean())
    list1.append(df_report[df_report["雙軌"] == False]["反應時間長_"].mean())
    
    # 處理雙軌派遣任務
    list2 = []
    list2.append(df_report[(df_report["救護車等級"] == 0) & (df_report["雙軌"] == True)]["反應時間長_"].mean())
    list2.append(df_report[(df_report["救護車等級"] == 1) & (df_report["雙軌"] == True)]["反應時間長_"].mean())
    list2.append(df_report[df_report["雙軌"] == True]["反應時間長_"].mean())

    df_kpi = pd.DataFrame({
        "單車派遣": list1, 
        "雙軌派遣": list2
    }, index=["基礎救護車", "高級救護車", "所有救護車"])
    
    return df_kpi

def get_type_count(df_report):
    """
    統計派遣類型數量
    
    Args:
        df_report: 報告資料
    
    Returns:
        pd.DataFrame: 派遣類型數量統計表
    """
    # 處理單車派遣任務
    list1 = []
    list1.append(df_report[(df_report["救護車等級"] == 0) & (df_report["雙軌"] == False)].shape[0])
    list1.append(df_report[(df_report["救護車等級"] == 1) & (df_report["雙軌"] == False)].shape[0])
    list1.append(df_report[df_report["雙軌"] == False]["反應時間長_"].shape[0])
    
    # 處理雙軌派遣任務
    list2 = []
    list2.append(df_report[(df_report["救護車等級"] == 0) & (df_report["雙軌"] == True)].shape[0])
    list2.append(df_report[(df_report["救護車等級"] == 1) & (df_report["雙軌"] == True)].shape[0])
    list2.append(df_report[df_report["雙軌"] == True].shape[0])

    df_count = pd.DataFrame({
        "單車派遣": list1, 
        "雙軌派遣": list2
    }, index=["基礎救護車", "高級救護車", "所有救護車"])
    
    return df_count

def get_team_work_time(df_report, df_team):
    """
    計算分隊工時
    
    Args:
        df_report: 報告資料
        df_team: 分隊資料
    
    Returns:
        pd.DataFrame: 分隊工時統計表
    """
    df_report = df_report.copy()
    df_report["任務時間長"] = 0
    
    for time in time_names:
        df_report[time] = df_report[time].fillna(0)
        df_report.loc[:, "任務時間長"] += df_report[time]
    
    team_list = list(df_team["Location"])
    time_list = []
    
    for team in team_list:
        time_list.append(df_report[(df_report["分隊"] == team)]["任務時間長"].sum())
    
    df = pd.DataFrame({"分隊": team_list, "出勤時間": time_list})
    return df

def report_to_list(df_report_all, happen_time_name): 
    # 依據每個梯次轉成 list 
    df_report_list = []
    df_report_all[happen_time_name] = pd.to_datetime(df_report_all[happen_time_name], format='%Y-%m-%d %H:%M')
    for range in time_range_list:
        situation = (df_report_all[happen_time_name] >= range[0]) & (df_report_all[happen_time_name] < range[1])
        df_report_list.append(df_report_all[situation])

    return df_report_list

'''
def get_history_team_worktime(df_report_all, df_team):
    """
    計算歷史分隊工時統計
    
    Args:
        df_report_all: 報告資料
        df_team: 分隊資料
    
    Returns:
        tuple: (平均工時, 標準差, 最小值, 最大值)
    """
    team_avg_worktime_series = (df_report_all.groupby("分隊")["任務時間長"].sum() / len(time_range_list)).reindex(df_team["Location"])
    
    # 分鐘轉小時
    df_team["梯次平均任務時長"] = [x / 60 for x in team_avg_worktime_series.values]
    df_team["每輛車平均任務時長"] = [x / y for x, y in zip(df_team["梯次平均任務時長"], df_team["基礎救護車"] + df_team["高級救護車"])]
    
    ambulance_worktime_mean = df_team["每輛車平均任務時長"].sum() / df_team.shape[0]
    ambulance_worktime_std = statistics.stdev(list(df_team["每輛車平均任務時長"]))
    ambulance_worktime_min = min(list(df_team["每輛車平均任務時長"]))
    ambulance_worktime_max = max(list(df_team["每輛車平均任務時長"]))
    
    return ambulance_worktime_mean, ambulance_worktime_std, ambulance_worktime_min, ambulance_worktime_max
'''
def get_simulation_ambulance_worktime(df_report_all, df_ambulance):
    """
    計算模擬救護車工時統計
    
    Args:
        df_report_all: 報告資料
        df_ambulance: 救護車資料
    
    Returns:
        tuple: (平均工時, 標準差, 最小值, 最大值)
    """
    amb_avg_worktime_series = (df_report_all.groupby("車輛id")["任務時間長"].sum() / len(time_range_list)).reindex(df_ambulance["車輛id"])
    
    # 分鐘轉小時
    df_ambulance["每輛車平均任務時長"] = [x / 60 for x in amb_avg_worktime_series.values]
    
    ambulance_worktime_mean = df_ambulance["每輛車平均任務時長"].sum() / df_ambulance.shape[0]
    ambulance_worktime_std = statistics.stdev(list(df_ambulance["每輛車平均任務時長"]))
    ambulance_worktime_min = min(list(df_ambulance["每輛車平均任務時長"]))
    ambulance_worktime_max = max(list(df_ambulance["每輛車平均任務時長"]))
    
    return ambulance_worktime_mean, ambulance_worktime_std, ambulance_worktime_min, ambulance_worktime_max

def compute_worktime(df_report_all):
    """
    計算任務時間長
    
    Args:
        df_report_all: 報告資料
    """
    df_report_all["任務時間長"] = 0
    for time in time_names:
        if time != "派遣時間長":
            df_report_all["任務時間長"] += df_report_all[time].fillna(0)

def get_avg_time_dict(df_report_list):
    """
    取得各時段的平均時間字典
    
    Args:
        df_report_list: 報告列表
    
    Returns:
        dict: 平均時間字典
    """
    from tqdm import tqdm
    
    avg_time_dict = {}
    for time in time_names:
        avg_time_dict[time] = []
    
    for time_range, df_report in tqdm(zip(time_range_list, df_report_list)):
        # 平均時間間隔
        for time_ in time_names:
            avg_time_dict[time_].append(df_report[time_].mean())
    
    return avg_time_dict

def get_grid_response_time(df_report_all):
    """
    計算各網格的平均反應時間
    
    Args:
        df_report_all: 報告資料
    
    Returns:
        DataFrame: 包含 grid_id 和 avg_response_time 兩個欄位
    """
    df_report_all["反應時間長"] = df_report_all["旅行時間長"] + df_report_all["出車時間長"] + df_report_all["派遣時間長"]
    
    # 計算各網格的平均反應時間並轉換為 DataFrame
    # 先篩選掉反應時間長為 nan 的資料
    valid_df = df_report_all[df_report_all["反應時間長"].notna()].copy()
    nan_count = df_report_all["反應時間長"].isna().sum()
    print(f"反應時間長為 NaN 的資料筆數: {nan_count}")
    grid_response_time = valid_df.groupby("grid_id")["反應時間長"].mean().reset_index()
    
    # 重新命名欄位
    grid_response_time.columns = ["grid_id", "avg_response_time"]
    
    return grid_response_time

def get_grid_response_time_median(df_report_all):
    """
    計算各網格的反應時間中位數
    
    Args:
        df_report_all: 報告資料
    
    Returns:
        DataFrame: 包含 grid_id 和 median_response_time 兩個欄位
    """
    df_report_all["反應時間長"] = df_report_all["旅行時間長"] + df_report_all["出車時間長"] + df_report_all["派遣時間長"]
    
    # 計算各網格的平均反應時間並轉換為 DataFrame
    # 先篩選掉反應時間長為 nan 的資料
    valid_df = df_report_all[df_report_all["反應時間長"].notna()].copy()
    nan_count = df_report_all["反應時間長"].isna().sum()
    print(f"反應時間長為 NaN 的資料筆數: {nan_count}")
    grid_response_time = valid_df.groupby("grid_id")["反應時間長"].median().reset_index()
    
    # 重新命名欄位
    grid_response_time.columns = ["grid_id", "median_response_time"]
    
    return grid_response_time

    

# 全域變數，需要在其他地方設定
time_range_list = [] 
