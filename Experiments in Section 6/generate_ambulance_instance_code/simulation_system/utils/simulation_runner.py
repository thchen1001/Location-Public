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

def simulation_for_all_period(num_grid, ambulance_distribution, save_file):
    """
    執行所有時段的模擬
    
    Args:
        num_grid: 網格數量
        ambulance_distribution: 救護車分配
        save_file: 儲存檔案路徑
    """
    ambulance_distribution = copy.deepcopy(ambulance_distribution)
    
    # 對於所有時間段比較 KPI
    df_report_all = pd.DataFrame()
    
    # 讀取案件網格資料
    df_case_grid = pd.read_csv(f"./../tmp_data/{num_grid}_order_taipei_info_grid_data.csv")
    df_case_grid = df_case_grid.rename(columns={"FNumber": "案號"})
    df_case_grid["案號"] = df_case_grid["案號"].astype(str)
    
    # 讀取距離時間表
    read_distance_duration_table(num_grid)
    
    # 讀取案件資料
    df_amb_dis = load_case_data("./../result_data/case_information_complete_all_not_dual.csv")
    global start_date, end_date
    df_amb_dis = filter_case_data_by_time(df_amb_dis, start_date, end_date)
    
    # 建立時間資料框架
    from analysis import kpi_analyzer
    time_df_list = create_time_dataframes(df_amb_dis, kpi_analyzer.time_range_list)
    # print(time_df_list)
    # print(kpi_analyzer.time_range_list)
    for time_range, time_df in tqdm(zip(kpi_analyzer.time_range_list, time_df_list)):
        case_list = []
        
        # 轉換資料為 Case 物件
        tmp_id = 0
        time_df = pd.merge(
            left=time_df, 
            right=df_case_grid.drop_duplicates(subset="案號"), 
            on=["案號"], 
            how="left"
        )
        time_df["grid_id"] = time_df["grid_id"].astype(int).astype(str)
        
        # 設定時段
        Simulation.time_period = "pm"
        if time_range[0].time() == time(8, 0):
            Simulation.time_period = "am"
        
        # 處理每個案件
        for fnumber in list(time_df["案號"].unique()):
            df = time_df[time_df["案號"] == fnumber]
            
            # 處理雙軌派遣
            dual_df = df[df["雙軌"] == True]
            if dual_df.shape[0] > 0:
                patient_list = []
                for i, row in dual_df.iterrows():
                    patient_list.append(Patient(
                        row["Index"], row["situation"], row["Critical"], row["IClassification"]
                    ))
                case_list.append(Case(
                    tmp_id, row["案號"], row["grid_id"], row["time_point"], 
                    True, dual_df.shape[0], patient_list
                ))
                tmp_id += 1
            
            # 處理單軌派遣
            single_df = df[df["雙軌"] == False]
            if single_df.shape[0] > 0:
                patient_list = []
                for i, row in single_df.iterrows():
                    patient_list.append(Patient(
                        row["Index"], row["situation"], row["Critical"], row["IClassification"]
                    ))
                case = Case(
                    tmp_id, row["案號"], row["grid_id"], row["time_point"], 
                    False, single_df.shape[0], patient_list
                )
                case_list.append(case)
                tmp_id += 1
        
        # 執行模擬
        simulation = Simulation(case_list, ambulance_distribution, time_range)
        simulation.execute()
        df_report = simulation.get_report()
        df_report_all = pd.concat([df_report_all, df_report])
    
    # 儲存結果
    df_report_all.to_csv(save_file) 