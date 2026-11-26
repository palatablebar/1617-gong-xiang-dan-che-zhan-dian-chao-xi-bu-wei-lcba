from .dock_events.contracts import Field

EXPOSURE_UNIT = '未完成补位车辆'
TITLE = '共享单车站点潮汐补位'
ROLE = '运维车队调度'
OBJECT = '站点调度单'
TARGET = '预测缺车数'
ALGORITHM = '加权近邻回归'
MODE = 'regression'
IS_SURVIVAL = False
MODEL_EPOCH = 'cyclefloat-1.0'
REGIONS = ('河岸绿道', '站前广场', '大学城北')
SIGNAL_NAMES = ('net_departure', 'near_empty_pressure', 'weather_scarcity', 'transfer_profile', 'dock_turnover')
RAW_EXPLAIN_INDEX = (None, None, None, None, None)
RESOURCE = '调度车空位'
DEFAULT_BUDGET = 73
ACTION = '派车补位'
MANUAL_ACTION = '核对可停边界'
NORMAL_ACTION = '维持库存'
WORKFLOW = '净流出和空桩同时约束补位，保留回收缓冲可接纳到站车。'
PLACEMENT_MODE = 'early_run'
POOL_LIMIT = 3
SEPARATE_CONTEXTS = False
HAS_WORKBENCH = False
SAMPLE_NAME = 'cyclefloat_register.csv'

FIELDS = (
    Field('departures', '近一小时借出', '辆', 4, 96, True),
    Field('arrivals', '近一小时归还', '辆', 2, 91, True),
    Field('bikes', '可借库存', '辆', 0, 60, True),
    Field('slots', '空桩位', '位', 1, 64, True),
    Field('rain', '短时降雨', 'mm', 0, 12, False),
    Field('commute', '换乘压力', '%', 3, 98, False),
)
