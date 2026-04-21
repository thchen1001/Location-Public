# 設定檔案
# 包含 matplotlib 和其他環境設定

import matplotlib as mpl
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.font_manager import fontManager

def setup_matplotlib():
    """設定 matplotlib 環境"""
    try:
        fontManager.addfont('./../TaipeiSansTCBeta-Regular.ttf')
        mpl.rc('font', family='Taipei Sans TC Beta')
    except:
        # 如果字體檔案不存在，使用預設字體
        pass
    
    plt.rcParams['font.size'] = 16  # 設定字體大小

def setup_pandas():
    """設定 pandas 環境"""
    pd.set_option('display.max_columns', 60)

def setup_environment():
    """設定整體環境"""
    setup_matplotlib()
    setup_pandas() 