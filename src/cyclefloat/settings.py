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

# 停车边界：归还缓冲至少保留 4 个空桩；换乘压力高时再多留 2 个，避免到站车无处归还。
RETURN_BUFFER_LOTS = 4
BUSY_COMMUTE = 63
BUSY_BUFFER_LOTS = 2
# 回放补位决策的证据半径：同片区、班次相近的已成熟窗口，按预测与到班时刻各取最近的若干个。
REPLAY_NEIGHBORS = 5
REPLAY_ARRIVAL_WEIGHT = 1 / 25.0
# 回放补位可优先派车的门槛：平均减少的缺车数须超过平均闲置车辆数。
REPLAY_MIN_BENEFIT = 0.0

FIELDS = (
    Field('departures', '近一小时借出', '辆', 4, 96, True),
    Field('arrivals', '近一小时归还', '辆', 2, 91, True),
    Field('bikes', '可借库存', '辆', 0, 60, True),
    Field('slots', '空桩位', '位', 1, 64, True),
    Field('rain', '短时降雨', 'mm', 0, 12, False),
    Field('commute', '换乘压力', '%', 3, 98, False),
)
