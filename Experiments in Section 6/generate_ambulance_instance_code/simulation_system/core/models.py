from enum import Enum, auto
import pandas as pd
from datetime import timedelta
# 移除這行以避免循環導入: from core.simulation import Simulation
from utils.time_utils import get_time_normal, get_time_gamma
from config.constants import (
    dispatch_basic_duration, turn_out_time, return_duration_1, travel_adj, transport_adj, return_adj
)

class Status(Enum):
    IDLE = auto()
    ACTIVE = auto()
        
class Ambulance:
    def __init__(self, id, level):
        self.status = Status.IDLE
        self.level = level
        self.id = id # XX分隊1
        self.total_worktime = 0

    def release(self):
        self.status = Status.IDLE
    
    def dispatch(self):
        self.status = Status.ACTIVE

class Team:
    def __init__(self, name, ambulance_list):
        self.name = name
        self.ambulance_list = ambulance_list
        '''
        self.has_high_ambulance = 0
        for i in ambulance_list:
            if i.level == 1:
                self.has_high_ambulance = 1
                break
        '''

class Ambulance_distribution:
    def __init__(self, team_list):
        self.team_dict = dict()
        # self.high_ambulance_teams = []
        for team in team_list:
            self.team_dict[team.name] = team
            #if team.has_high_ambulance:
            #    self.high_ambulance_teams.append(team.name)
            
    def get_ambulance(self, team_name):
        team = self.team_dict[team_name]
        team.ambulance_list = sorted(team.ambulance_list, key=lambda obj: obj.total_worktime)
        # team.ambulance_list = sorted(team.ambulance_list, key=lambda obj: obj.level)
        for ambulance in team.ambulance_list:
            if ambulance.status == Status.IDLE:
                return team, ambulance
        return None
    
    def get_high_ambulance(self, team_name):
        team = self.team_dict[team_name]
        team.abulance_list = sorted(team.ambulance_list, key=lambda obj: obj.total_worktime)
        #team.abulance_list = sorted(team.ambulance_list, key=lambda obj: obj.level)
        for ambulance in team.ambulance_list:
            if ambulance.level == 1 and ambulance.status == Status.IDLE:
                return team, ambulance
        return None
    
class Patient:
    def __init__(self, id, situation, critical, iclassification):
        self.id = id
        self.situation = situation 
        self.critical = critical
        self.iclassification = iclassification
        self.on_scene_time = None
        self.in_hospital_time = None
    def set_on_scene_time(self, is_dual):
        # 延遲導入 Simulation 以避免循環導入
        from core.simulation import Simulation
        
        df = pd.DataFrame()
        if self.situation == 2:
            df = Simulation.on_scene_duration_table2[Simulation.time_period]
            param = df.loc[(df["Critical"] == self.critical) & (df["雙軌"] == is_dual)].iloc[0]
            self.on_scene_time = get_time_gamma(param["shape"], param["scale"] * 60, (0, 240 * 60))
        else:
            df = Simulation.on_scene_duration_table3[Simulation.time_period]
            param = df.loc[(df["Critical"] == self.critical) & (df["IClassification"] == self.iclassification) & (df["雙軌"] == is_dual)].iloc[0]
            self.on_scene_time = get_time_gamma(param["shape"], param["scale"] * 60, (0, 240 * 60))
    def set_in_hospital_time(self, is_dual):
        # 延遲導入 Simulation 以避免循環導入
        from core.simulation import Simulation
        
        df = Simulation.in_hospital_duration_table3[Simulation.time_period]
        param = df.loc[(df["Critical"] == self.critical) & (df["IClassification"] == self.iclassification) & (df["雙軌"] == is_dual)].iloc[0]
        self.in_hospital_time = get_time_gamma(param["shape"], param["scale"] * 60, (0, 60 * 60)) 

class Case:
    def __init__(self, tmp_id, id, grid, happen_time_point, is_dual, num_ambulance, patient_list):
        self.dispatch_list = [] # 內容物是 Dispatch_Event
        self.high_dispatched = False
        self.num_request = num_ambulance
        self.tmp_id = tmp_id
        self.id = id
        self.grid = grid
        self.happen_time_point = happen_time_point
        self.is_dual = is_dual
        self.num_ambulance = num_ambulance
        self.patient_list = patient_list

        for patient in patient_list:
            if patient.situation >= 2:
                patient.set_on_scene_time(is_dual)
            if patient.situation == 3:
                patient.set_in_hospital_time(is_dual)
                
    def add_dispatch(self, dispatch_event):
        if dispatch_event.ambulance.level == 1:
            self.high_dispatched = True
        self.num_request -= 1
        self.dispatch_list.append(dispatch_event)

    def __repr__(self):
        return f"Case(tmp_id = {self.tmp_id}, happen_time_point = {self.happen_time_point}, num_ambulance = {self.num_ambulance}"


class EventType(Enum):
        CASE_ARRIVE = auto()
        CASE_DISPATCH = auto()
        ARRIVE_SCENE = auto()
        LEAVE_HOSPITAL = auto()
        RETURN = auto()
        RELEASE_AMBULANCE = auto()
    
class Event:
    def __init__(self, case, time_point, type):
        self.case = case
        self.time_point = time_point
        self.type = type

    def __lt__(self, other):
        # less than
        return self.time_point < other.time_point

    def happen(self):
        return

class Case_Arrive_Event(Event):
    def __init__(self, case, time_point):
        super().__init__(case, time_point, EventType.CASE_ARRIVE)

class Arrive_Scene_Event(Event):
    def __init__(self, case, time_point, ambulance, team):
        super().__init__(case, time_point, EventType.ARRIVE_SCENE)

class Leave_Hospital_Event(Event):
    def __init__(self, case, time_point, ambulance, team):
        super().__init__(case, time_point, EventType.LEAVE_HOSPITAL)
        

class Return_Event(Event):
    def __init__(self, case, time_point, ambulance, team):
        super().__init__(case, time_point, EventType.RETURN)
        self.ambulance = ambulance
       
    def happen(self):
        self.ambulance.release()


class Release_Event(Event):
    def __init__(self, case, time_point, ambulance, team):
        super().__init__(case, time_point, EventType.RELEASE_AMBULANCE)
        self.ambulance = ambulance
    def happen(self):
        self.ambulance.release()

        
class Dispatch_Event(Event):
    '''
    One dispatch event corresponds to one car
    '''
    def __init__(self, case, patient, time_point, ambulance, team, event_queue):
        super().__init__(case, time_point, EventType.CASE_DISPATCH)
        self.patient = patient
        self.ambulance = ambulance
        self.team = team
        
        # lock ambulance
        self.ambulance.dispatch()
        
        # 生成時間
        
        self.dispatch_time = get_time_gamma(dispatch_basic_duration["shape"], dispatch_basic_duration["scale"], (0, 120)) + \
                                (self.time_point - case.happen_time_point).total_seconds()
        self.turn_out_time = get_time_normal(turn_out_time["mu"], turn_out_time["sigma"], (0, 60 * 60))
    
        # 生成後續 Event，並放進 event_queue
        tmp_time_point = self.time_point
        self.hospital = None
        self.transportation_time = None
        self.return_time = None
        self.travel_time = None
        worktime = 0
        
        # 延遲導入 Simulation 以避免循環導入
        from core.simulation import Simulation
        
        if patient.situation == 1:
            self.return_time = get_time_gamma(return_duration_1["shape"], return_duration_1["scale"] * 60, (0, 60 * 60)) * return_adj
            tmp_time_point = tmp_time_point + timedelta(seconds = self.turn_out_time) + timedelta(seconds = self.return_time) / 2
            event_queue.put(Return_Event(case, tmp_time_point, ambulance, team))
            worktime = (self.turn_out_time + self.return_time) / 60
        elif patient.situation == 2:
            mu = Simulation.travel_duration_table.at[team.name, case.grid] * 60
            self.travel_time = get_time_normal(mu, mu / 4, (0, 60 * 60)) * travel_adj
            tmp_time_point += timedelta(seconds = self.turn_out_time) + timedelta(seconds = self.travel_time)
            event_queue.put(Arrive_Scene_Event(case, tmp_time_point, ambulance, team))
            mu = Simulation.return_duration_table2[Simulation.time_period].at[case.grid, team.name] * 60
            self.return_time = get_time_normal(mu, mu / 4, (0, 60 * 60)) * return_adj
            tmp_time_point = tmp_time_point + timedelta(seconds = patient.on_scene_time) + timedelta(seconds = self.return_time)
            event_queue.put(Return_Event(case, tmp_time_point, ambulance, team))
            worktime = (self.turn_out_time + self.travel_time + patient.on_scene_time + self.return_time) / 60
        elif patient.situation == 3:
            mu = Simulation.travel_duration_table.at[team.name, case.grid] * 60
            self.travel_time = get_time_normal(mu, mu / 4, (0, 60 * 60)) * travel_adj
            tmp_time_point += timedelta(seconds = self.turn_out_time) + timedelta(seconds = self.travel_time)
            event_queue.put(Arrive_Scene_Event(case, tmp_time_point, ambulance, team))
            # 決定要送哪一間醫院
            self.hospital = Simulation.grid_closest_hospital[case.grid]
            mu = Simulation.transport_duration_table[Simulation.time_period].at[case.grid, self.hospital] * 60
            self.transportation_time = get_time_normal(mu, mu / 4, (0, 60 * 60)) * transport_adj
            mu = Simulation.return_duration_table3[Simulation.time_period].at[self.hospital, team.name] * 60
            self.return_time = get_time_normal(mu, mu/4, (0, 60 * 60)) * return_adj
            tmp_time_point = tmp_time_point + timedelta(seconds = patient.on_scene_time + self.transportation_time + patient.in_hospital_time)
            event_queue.put(Leave_Hospital_Event(case, tmp_time_point, ambulance, team))
            tmp_time_point = tmp_time_point + timedelta(seconds = self.return_time)
            event_queue.put(Return_Event(case, tmp_time_point, ambulance, team))
            worktime = (self.turn_out_time + self.travel_time + patient.on_scene_time + self.transportation_time + patient.in_hospital_time + self.return_time) / 60
        #tmp_time_point += timedelta(minutes = 30)
        #event_queue.put(Release_Event(case, tmp_time_point, ambulance, team))
        ambulance.total_worktime += worktime
        self.total_worktime = worktime
        case.add_dispatch(self)
