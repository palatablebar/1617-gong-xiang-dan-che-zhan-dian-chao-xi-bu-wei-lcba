from math import log1p


def derive(values: tuple[float, ...]) -> tuple[float, ...]:
    """从站点调度单原始读数生成五个模型轴。"""
    departures, arrivals, bikes, slots, rain, commute = values
    net_departure = departures - arrivals
    near_empty = max(0.0, net_departure - bikes / 1.7)
    weather_gap = rain * log1p(abs(net_departure))
    interchange = commute * (1.0 + net_departure / 120.0)
    turnover = (departures + arrivals) / max(3.0, slots + bikes)
    return net_departure, near_empty, weather_gap, interchange, turnover
