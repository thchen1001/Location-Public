import pandas as pd
from datetime import datetime, timedelta
import warnings
# 移除這行以避免循環導入: from core.simulation import Simulation

def load_case_data(file_path):
    """
    載入案件資料
    
    Args:
        file_path: 案件資料檔案路徑
    
    Returns:
        pd.DataFrame: 案件資料
    """
    warnings.filterwarnings("ignore")
    
    df_amb_dis = pd.read_csv(file_path, low_memory=False)
    df_amb_dis["案號"] = df_amb_dis["案號"].astype(str)
    
    # 建立時間點
    df_amb_dis["time_point"] = df_amb_dis.apply(
        lambda row: datetime(
            row['year'], row['month'], row['date'],
            int(row['受理時間_new'][:2]), int(row['受理時間_new'][3:5]), int(row['受理時間_new'][6:8])
        ), axis=1
    )
    
    # 重新命名欄位
    time_names = ["派遣時間長", "出車時間長", "旅行時間長", "現場時間長", "運送時間長", "醫院停留時間長", "返隊時間長"]
    old_columns = [name + "_救護" for name in time_names]
    df_amb_dis = df_amb_dis.rename(columns=dict(zip(old_columns, time_names)))
    df_amb_dis = df_amb_dis.rename(columns={"HospitalAddress": "醫院"})
    
    # 填充缺失值
    df_amb_dis["Critical"] = df_amb_dis["Critical"].fillna("NaN")
    df_amb_dis["IClassification"] = df_amb_dis["IClassification"].fillna("NaN")
    
    return df_amb_dis

def load_team_data(file_path):
    """
    載入分隊資料
    
    Args:
        file_path: 分隊資料檔案路徑
    
    Returns:
        pd.DataFrame: 分隊資料
    """
    df_team = pd.read_csv(file_path)
    return df_team

def filter_case_data_by_time(df_amb_dis, start_date, end_date):
    """
    根據時間範圍篩選案件資料
    
    Args:
        df_amb_dis: 案件資料
        start_date: 開始日期
        end_date: 結束日期
    
    Returns:
        pd.DataFrame: 篩選後的案件資料，同時篩掉疫情期間的案件
    """
    # 篩選資料內時間
    filtered_df = df_amb_dis[
        ((df_amb_dis["time_point"] < datetime(2022, 4, 14, 20, 0)) | 
         (df_amb_dis["time_point"] > datetime(2022, 6, 15, 20, 0))) & 
        (df_amb_dis["time_point"] > start_date) & 
        (df_amb_dis["time_point"] <= end_date)
    ]
    
    return filtered_df

def create_time_ranges(start_date, end_date):
    """
    建立時間範圍列表
    
    Args:
        start_date: 開始日期
        end_date: 結束日期
    
    Returns:
        tuple: (時間範圍列表, 時間資料列表, 案件數量列表, 開始時間列表)
    """
    time_range_list = []
    time_df_list = []
    
    current_date = start_date
    while current_date < end_date:
        if (current_date < datetime(2022, 4, 14, 20, 0) or 
            current_date >= datetime(2022, 6, 15, 20, 0)):
            time_range_list.append((current_date, current_date + timedelta(hours=12)))
        current_date += timedelta(hours=12)
    
    return time_range_list

def create_time_dataframes(df_amb_dis, time_range_list):
    """
    根據時間範圍建立資料框架列表
    
    Args:
        df_amb_dis: 案件資料
        time_range_list: 時間範圍列表
    
    Returns:
        tuple: 時間資料列表
    """
    time_df_list = [
        df_amb_dis[(df_amb_dis["time_point"] > range[0]) & (df_amb_dis["time_point"] <= range[1])].copy() 
        for range in time_range_list
    ]
    
    return time_df_list

def read_distance_duration_table(num_grid):
    # 延遲導入 Simulation 以避免循環導入
    from core.simulation import Simulation
    
    print(num_grid)
    Simulation.travel_duration_table = pd.read_csv(f"./../time_table/{num_grid}_travel_duration_table.csv", index_col = 0)
    Simulation.transport_duration_table = {"am": pd.read_csv(f"./../time_table/am_{num_grid}_transport_duration_table.csv", index_col = 0),
                                         "pm": pd.read_csv(f"./../time_table/pm_{num_grid}_transport_duration_table.csv", index_col = 0)}
    Simulation.transport_duration_table['am'].index = [str(i) for i in list(Simulation.transport_duration_table['am'].index)]
    Simulation.transport_duration_table['pm'].index = [str(i) for i in list(Simulation.transport_duration_table['pm'].index)]
    Simulation.return_duration_table2 = {"am": pd.read_csv(f"./../time_table/am_{num_grid}_return_duration_table2.csv", index_col = 0),
                                         "pm": pd.read_csv(f"./../time_table/pm_{num_grid}_return_duration_table2.csv", index_col = 0)}
    Simulation.return_duration_table2["am"].index = [str(i) for i in list(Simulation.return_duration_table2["am"].index)]
    Simulation.return_duration_table2["pm"].index = [str(i) for i in list(Simulation.return_duration_table2["pm"].index)]
    Simulation.return_duration_table3 = {"am": pd.read_csv("./../time_table/am_return_duration_table3.csv", index_col = 0), \
                                         "pm": pd.read_csv("./../time_table/pm_return_duration_table3.csv", index_col = 0)}


