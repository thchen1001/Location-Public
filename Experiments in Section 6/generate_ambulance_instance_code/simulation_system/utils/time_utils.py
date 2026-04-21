import numpy as np
import scipy.stats as stats
from datetime import datetime

# 輸入的都是分
def get_time_normal(mu, sigma, time_range):
    while True:
        sample = np.random.normal(mu, sigma)
        if (sample > time_range[0]) & (sample <= time_range[1]) :
            return int(sample)

def get_time_gamma(shape, scale, time_range):
    while True:
        sample = stats.gamma(a=shape, scale=scale).rvs()
        if (sample > time_range[0]) & (sample <= time_range[1]) :
            return int(sample)
        
def second_to_minute(second):
    if isinstance(second, (int, float)):
        return second / 60
    else:
        return None
    
def label_to_period(label):
    return label // 12 + 1

def get_week_hour(dt):
    """
    根據輸入的 datetime 物件，返回這個 datetime 在一星期中的第幾個小時。
    一星期的第一小時是星期一的 00:00 到 00:59。
    
    Args:
        dt: datetime 物件
    
    Returns:
        int: 一星期中的第幾個小時（1 到 168）
    """
    if not isinstance(dt, datetime):
        raise ValueError("輸入必須是 datetime 物件")

    # 取得星期幾 (星期一是 0，星期天是 6)
    week_day = dt.weekday()
    # 取得小時數
    hour = dt.hour

    # 計算一星期中的小時數
    week_hour = week_day * 24 + hour + 1
    week_hour = (week_hour - 8) % 168
    return week_hour