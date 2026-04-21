from core.models import (
    Ambulance, Team, Ambulance_distribution, Patient, Case, EventType, Event, Case_Arrive_Event, Dispatch_Event
)
from utils.time_utils import second_to_minute
from config.constants import time_names
from utils.data_loader import read_distance_duration_table
from utils.data_loader import filter_case_data_by_time
from utils.data_loader import create_time_ranges, create_time_dataframes
from utils.data_loader import load_case_data, load_team_data
from utils.data_loader import filter_case_data_by_time, create_time_ranges, create_time_dataframes
from analysis.kpi_analyzer import compute_worktime
from analysis.visualization import display_simulation_ambulance_worktime_report_deployment
import pandas as pd
from sortedcontainers import SortedList
from queue import PriorityQueue

class Simulation:
    travel_duration_table = None
    transport_duration_table = None
    return_duration_table2 = None
    return_duration_table3 = None
    team_distance_grid = dict()
    grid_closest_hospital = dict()
    on_scene_duration_table2 = {"am": pd.read_csv("./../time_table/am_on_scene_duration_table2.csv", index_col = 0), \
                                "pm": pd.read_csv("./../time_table/pm_on_scene_duration_table2.csv", index_col = 0)}
    on_scene_duration_table2["am"]["Critical"] = on_scene_duration_table2["am"]["Critical"].fillna("NaN")
    on_scene_duration_table2["pm"]["Critical"] = on_scene_duration_table2["pm"]["Critical"].fillna("NaN")
    on_scene_duration_table3 = {"am": pd.read_csv("./../time_table/am_on_scene_duration_table3.csv", index_col = 0), \
                                "pm": pd.read_csv("./../time_table/pm_on_scene_duration_table3.csv", index_col = 0)}
    in_hospital_duration_table3 = {"am": pd.read_csv("./../time_table/am_in_hospital_duration_table3.csv", index_col = 0), \
                                "pm": pd.read_csv("./../time_table/pm_in_hospital_duration_table3.csv", index_col = 0)}
    time_period = None
    
    def __init__(self, case_list, ambulance_distribution, time_range):
        self.pending_event_list = SortedList()
        self.case_list = case_list
        self.event_queue = PriorityQueue()
        for case in case_list:
            event = Case_Arrive_Event(case, case.happen_time_point)
            self.event_queue.put(event)
        self.ambulance_distribution = ambulance_distribution
        self.time_range = time_range

        # 紀錄每個 grid 由近到遠的分隊名單
        for col in list(Simulation.travel_duration_table.columns):
            Simulation.team_distance_grid[col] = list(Simulation.travel_duration_table[col].sort_values().index)
        # 紀錄每個 grid 由近到遠的醫院名單
        for col in list(Simulation.transport_duration_table[Simulation.time_period].T.columns):
            Simulation.grid_closest_hospital[str(col)] = list(Simulation.transport_duration_table[Simulation.time_period].T[col].sort_values().index)[0]

        
        
        
    def test(self):
        while (not self.event_queue.empty()):
            print(self.event_queue.get())

    def get_report(self):
        self.df_report = pd.DataFrame(columns = ["Index", "案號", "grid_id", "雙軌", "situation", "Critical", "IClassification", "分隊", "車輛id", "救護車等級", "發生時間", "醫院", *time_names])
        for case in self.case_list:
            for event in case.dispatch_list:
                self.df_report.loc[len(self.df_report)] = [event.patient.id, case.id, case.grid, event.case.is_dual, event.patient.situation, event.patient.critical, event.patient.iclassification, event.team.name, event.ambulance.id, 
                                                 event.ambulance.level, case.happen_time_point.strftime('%Y-%m-%d %H:%M'), event.hospital, second_to_minute(event.dispatch_time), second_to_minute(event.turn_out_time),
                                                           second_to_minute(event.travel_time), second_to_minute(event.patient.on_scene_time), second_to_minute(event.transportation_time), \
                                                           second_to_minute(event.patient.in_hospital_time), second_to_minute(event.return_time)]
        
        return self.df_report
            
    
    def dispatch(self, event, time_point):
        case = event.case
        team_index = 0
        team_distance_list = Simulation.team_distance_grid[str(int(case.grid))]
        num_request = case.num_request
        
        for i in range(num_request):
            has_idle_ambulance = False
            
            if (case.is_dual == True and case.num_request == 1 and case.high_dispatched == False):
                # 尋找最近的高級救護車
                team_distance_list = team_distance_list[team_index:]
                team_index = 0
                while team_index < len(team_distance_list):
                    result = self.ambulance_distribution.get_high_ambulance(team_distance_list[team_index])
                    if result == None:
                        team_index += 1
                    else:
                        team, ambulance = result
                        dispatch_event = Dispatch_Event(case, 
                                                        case.patient_list[case.num_ambulance - case.num_request],
                                                        time_point, ambulance, team, self.event_queue)
                        has_idle_ambulance = True
                        break
                
            else:
                # 尋找最近的救護車
                while team_index < len(team_distance_list):
                    result = self.ambulance_distribution.get_ambulance(team_distance_list[team_index])
                    if result == None:
                        team_index += 1
                    else:
                        team, ambulance = result
                        dispatch_event = Dispatch_Event(case, 
                                                        case.patient_list[case.num_ambulance - case.num_request],
                                                        time_point, ambulance, team, self.event_queue)
                        has_idle_ambulance = True
                        break
            if has_idle_ambulance == False:
                self.pending_event_list.add(event)
                break

        if_dispatch = (case.num_request < num_request)
        #if(if_dispatch):
        #   print(event.case.tmp_id, "dispatch", event.time_point)

        return if_dispatch
        
    def execute(self):
        # 執行到所有任務結束為止
        while (not self.event_queue.empty()):
            event = self.event_queue.get()
            time_point = event.time_point
            event.happen()
            if event.type == EventType.CASE_ARRIVE:
                #print(event.case.tmp_id, "arrive", event.time_point)
                self.dispatch(event, time_point)
            elif event.type == EventType.RETURN:
                #print(event.case.tmp_id, "return", event.time_point)
                if self.pending_event_list:
                    event = self.pending_event_list.pop()
                    if_dispatch = self.dispatch(event, time_point)



