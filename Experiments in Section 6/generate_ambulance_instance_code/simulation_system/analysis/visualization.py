# 視覺化模組

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch
import statistics
from config.constants import colors, periods, time_names, kpi_names
from utils.time_utils import get_week_hour, label_to_period
import pandas as pd
from analysis.kpi_analyzer import get_simulation_ambulance_worktime, get_avg_time_dict, get_KPI, get_KPI_seperate, get_type_count

def display_period_duration(df_report_list):
    """
    顯示各時段的持續時間圖表
    
    Args:
        df_report_list: 報告列表
    """
    period_cnt = [0 for i in periods]
    period_num_cases = [0 for i in periods]
    period_duration_dict = {}
   
    for period in periods:
        period_duration_dict[str(period)] = dict()
        for time in time_names:
            period_duration_dict[str(period)][time] = []
    
    from analysis import kpi_analyzer
    time_range_list = kpi_analyzer.time_range_list
    for time_range, df_report in zip(time_range_list, df_report_list):
        period = label_to_period(get_week_hour(time_range[0]))
        period_cnt[period-1] += 1
        num_cases = len(list(df_report["案號"].unique()))
        period_num_cases[period - 1] += num_cases
    
        # 平均時間間隔
        for time in time_names:
            period_duration_dict[str(period)][time].append(df_report[time].mean())
    
    # 繪製各時段平均時間間隔
    for time in time_names:
        durations = [statistics.mean(period_duration_dict[str(period)][time]) for period in periods]
        plt.plot(periods, durations, label=time, marker='o')
    
    plt.xlabel("Period")
    plt.ylabel("Duration (min)")
    plt.title("各時段平均時間間隔")
    plt.xticks(periods, periods)
    plt.legend(loc='upper left', bbox_to_anchor=(1, 1))
    plt.show()

    # 繪製各時段平均出勤次數
    plt.bar(periods, [x/y for x, y in zip(period_num_cases, period_cnt)])
    plt.xlabel("Period")
    plt.ylabel("平均救護車出勤數")
    plt.xticks(periods, periods)
    plt.legend(loc='upper left', bbox_to_anchor=(1, 1))
    plt.show()

def get_response_period_list(df_report_list):
    """
    取得各時段的反應時間列表
    
    Args:
        df_report_list: 報告列表
    
    Returns:
        list: 各時段平均反應時間列表
    """
    response_duration_dict = {}
   
    for period in periods:
        response_duration_dict[str(period)] = []
    
    for time_range, df_report in df_report_list:
        period = label_to_period(get_week_hour(time_range[0]))
        df_report["反應時間長"] = 0
        for time in kpi_names:
            df_report["反應時間長"] += df_report[time].fillna(0)
        response_duration_dict[str(period)].append(df_report["反應時間長"].mean())
    
    response_period_mean_list = [statistics.mean(response_duration_dict[str(period)]) for period in periods]
    return response_period_mean_list

def get_total_period_list(df_report_list):
    """
    取得各時段的總時間列表
    
    Args:
        df_report_list: 報告列表
    
    Returns:
        list: 各時段平均總時間列表
    """
    total_duration_dict = {}
   
    for period in periods:
        total_duration_dict[str(period)] = []
    
    for time_range, df_report in df_report_list:
        period = label_to_period(get_week_hour(time_range[0]))
        df_report["任務時間長"] = 0
        for time in time_names:
            df_report["任務時間長"] += df_report[time].fillna(0)
        total_duration_dict[str(period)].append(df_report["任務時間長"].mean())
    
    total_period_mean_list = [statistics.mean(total_duration_dict[str(period)]) for period in periods]
    return total_period_mean_list

def display_period_avg_time(df_report_list, history_avg_time_dict, start_time_list):
    """
    顯示各時段平均時間比較圖表
    
    Args:
        df_report_list: 報告列表
        history_avg_time_dict: 歷史平均時間字典
        start_time_list: 開始時間列表
    """
    
    simulation_avg_time_dict = get_avg_time_dict(df_report_list)
    
    for id, time_ in enumerate(time_names):
        plt.plot(start_time_list, history_avg_time_dict[time_], linestyle='--', color=colors["歷史"], 
                 label=f"{time_} (歷史)")
        plt.plot(start_time_list, simulation_avg_time_dict[time_], linestyle='-', color=colors["模擬"], 
                 label=f"{time_} (模擬)")
        plt.legend()
        plt.ylabel("minute")
        plt.xticks(rotation=90)
        plt.ylim(bottom=0)
        plt.show()

# def display_history_team_worktime_report_deployment(df_report_all, df_team):
#     """
#     顯示歷史分隊工時報告圖表
    
#     Args:
#         df_report_all: 報告資料
#         df_team: 分隊資料
    
#     Returns:
#         tuple: (平均工時, 標準差, 最小值, 最大值)
#     """
#     from simulation_system_.analysis.kpi_analyzer import get_history_team_worktime
#     from simulation_system_.config.constants import als_names
    
#     worktime_mean, worktime_std, worktime_min, worktime_max = get_history_team_worktime(df_report_all, df_team)

#     plt.figure(figsize=(12, 6))
#     plt.title("各分隊出勤時數")
    
#     # 建立顏色列表，預設為一般顏色
#     bar_colors = [colors["模擬"]] * len(df_team)
    
#     # 將 "高級救護隊" 對應的顏色改成特殊顏色
#     for i, location in enumerate(df_team["Location"]):
#         if location in als_names:
#             bar_colors[i] = 'green'  # 設置為特殊顏色
    
#     index = np.arange(len(list(df_team["Location"])))
#     plt.bar(list(df_team["Location"]), list(df_team["每輛車平均任務時長"]), color=bar_colors)
#     plt.axhline(y=worktime_mean, color='r', linestyle='--', label=f'平均工時 ({worktime_mean:.1f} 小時)')
#     plt.ylabel("每梯次一台車平均工時（hour）")
    
#     legend_elements = [
#         Patch(facecolor=colors["模擬"], label='基礎救護隊'),
#         Patch(facecolor='green', label='高級救護隊'),
#         Patch(facecolor='r', label=f'一台車平均工時 ({worktime_mean:.1f} 小時)', linestyle='--')
#     ]
    
#     # 顯示圖例
#     plt.legend(handles=legend_elements)
#     plt.xticks(rotation=90)
#     plt.show()
    
#     return worktime_mean, worktime_std, worktime_min, worktime_max

def display_simulation_ambulance_worktime_report_deployment(df_report_all, df_ambulance):
    """
    顯示模擬救護車工時報告圖表
    
    Args:
        df_report_all: 報告資料
        df_ambulance: 救護車資料
    
    Returns:
        tuple: (平均工時, 標準差, 最小值, 最大值)
    """
    
    plt.rcParams['font.size'] = 14
    worktime_mean, worktime_std, worktime_min, worktime_max = get_simulation_ambulance_worktime(df_report_all, df_ambulance)

    plt.figure(figsize=(12, 6))
    plt.title("各分隊出勤時數")
    
    # 建立顏色列表，預設為一般顏色
    bar_colors = [colors["模擬"]] * len(df_ambulance)
    
    # 將 "高級救護隊" 對應的顏色改成特殊顏色
    for i, row in df_ambulance.iterrows():
        if row["救護車等級"] == 1:
            bar_colors[i] = 'green'  # 設置為特殊顏色
    
    index = np.arange(len(list(df_ambulance["車輛id"])))
    plt.bar(list(df_ambulance["車輛id"]), list(df_ambulance["每輛車平均任務時長"]), color=bar_colors)
    plt.axhline(y=worktime_mean, color='r', linestyle='--', label=f'平均工時 ({worktime_mean:.1f} 小時)')
    plt.ylabel("每梯次一台車平均工時（hour）")
    plt.xlabel("車輛id")
    
    legend_elements = [
        Patch(facecolor=colors["模擬"], label='基礎救護隊'),
        Patch(facecolor='green', label='高級救護隊'),
        Patch(facecolor='r', label=f'一台車平均工時 ({worktime_mean:.1f} 小時)', linestyle='--')
    ]
    
    # 顯示圖例
    plt.legend(handles=legend_elements)
    plt.xticks(rotation=90)
    plt.show()
    
    return worktime_mean, worktime_std, worktime_min, worktime_max

def display_kpi_concerning_report(df_report_list):
    """
    顯示KPI相關報告
    
    Args:
        df_report_list: 報告列表
    
    Returns:
        tuple: (派遣數量統計, KPI平均值列表)
    """
    
    kpi_list_list = [[] for i in range(4)]
    type_count_list = []
    for df_report in df_report_list:
        # 平均 KPI
        kpi_list_list[0].append(get_KPI(df_report))
        other_kpi_list = get_KPI_seperate(df_report)
        for i in range(1, 4):
            kpi_list_list[i].append(other_kpi_list[i-1])
    
        # 統計平均出勤種類
        type_count_list.append(get_type_count(df_report))

    print("「派遣類型」－「救護車等級」數量統計")
    report_cnt = sum(type_count_list) / len(type_count_list)
    print(report_cnt)

    title_list = [f"「派遣類型」－「分隊等級」平均{i}" for i in ["反應時間", "派遣時間", "出車時間", "旅行時間"]]

    df_kpi_avg_list = []
    for kpi_list, title in zip(kpi_list_list, title_list):
        print(title)
        # 計算平均值：總和 / 非 NaN 值的個數
        df_kpi_avg = kpi_list[0].copy()
        df_kpi_avg.loc[:, :] = 0
    
        for i in range(df_kpi_avg.shape[0]):
            for j in range(df_kpi_avg.shape[1]):
                kpi = [x.iat[i, j] for x in kpi_list if pd.notna(x.iat[i, j])]
                df_kpi_avg.iat[i, j] = statistics.mean(kpi)
                
        print(df_kpi_avg)
        df_kpi_avg_list.append(df_kpi_avg)

    return report_cnt, df_kpi_avg_list 

def display_simulation_ambulance_worktime_report_deployment(df_report_all, df_ambulance):
    plt.rcParams['font.size'] = 14
    worktime_mean, worktime_std, worktime_min, worktime_max = get_simulation_ambulance_worktime(df_report_all, df_ambulance)

    plt.figure(figsize = (12, 6))
    plt.title("各分隊出勤時數")
    # 建立顏色列表，預設為一般顏色
    bar_colors = [colors["模擬"]] * len(df_ambulance)
    
    # 將 "高級救護隊" 對應的顏色改成特殊顏色
    for i, row in df_ambulance.iterrows():
        if row["救護車等級"] == 1:
            bar_colors[i] = 'green'  # 設置為特殊顏色
    index = np.arange(len(list(df_ambulance["車輛id"])))
    plt.bar(list(df_ambulance["車輛id"]), list(df_ambulance["每輛車平均任務時長"]), color = bar_colors)
    plt.axhline(y=worktime_mean , color='r', linestyle='--', label=f'平均工時 ({worktime_mean:.1f} 小時)')  # 添加水平線
    plt.ylabel("每梯次一台車平均工時（hour）")
    plt.xlabel("車輛id")
    legend_elements = [Patch(facecolor=colors["模擬"], label='基礎救護隊'),
                       Patch(facecolor='green', label='高級救護隊'),
                       Patch(facecolor='r', label=f'一台車平均工時 ({worktime_mean:.1f} 小時)', linestyle='--')]
    
    # 顯示圖例
    plt.legend(handles=legend_elements)
    plt.xticks(rotation = 90)
    plt.show()
    return worktime_mean, worktime_std, worktime_min, worktime_max
