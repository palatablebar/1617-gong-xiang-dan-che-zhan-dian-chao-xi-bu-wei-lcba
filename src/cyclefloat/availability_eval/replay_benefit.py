"""用相近班次的实测缺口回放，衡量先补某个站到底能减少多少缺车、又要闲置多少车。"""
from dataclasses import dataclass
from statistics import mean

from ..dock_events.contracts import Ticket
from ..settings import REPLAY_ARRIVAL_WEIGHT, REPLAY_MIN_BENEFIT, REPLAY_NEIGHBORS
from .contracts import ValidationPoint


@dataclass(frozen=True, slots=True)
class ReplayCase:
    """一个已完成回放窗口：当时预测、到班时刻与实测缺口。"""

    key: str
    region: str
    day: int
    arrival: int
    estimate: float
    observed: float

    @classmethod
    def from_point(cls, point: ValidationPoint, record: Ticket) -> "ReplayCase | None":
        if not point.confirmed:
            return None
        return cls(point.key, point.region, point.day, record.arrival, point.estimate, point.observed)


@dataclass(frozen=True, slots=True)
class Benefit:
    """相近班次上的回放结果。relief 是平均减少的缺车数，idle 是平均额外闲置车辆数。"""

    neighbors: int
    units: int
    relief: float
    idle: float
    spread: float
    samples: tuple[float, ...]

    @property
    def net(self) -> float:
        return self.relief - self.idle

    def justifies(self) -> bool:
        """先补预测高的站只有在回放证明缺口减少超过额外闲置时才值得优先。"""
        return self.neighbors > 0 and self.net > REPLAY_MIN_BENEFIT

    def evidence(self) -> dict:
        return {'neighbors': self.neighbors, 'units': self.units, 'relief': round(self.relief, 5),
                'idle': round(self.idle, 5), 'net': round(self.net, 5), 'spread': round(self.spread, 5),
                'observed': [round(value, 5) for value in self.samples],
                'justified': self.justifies()}


def cases(points: tuple[ValidationPoint, ...], records: tuple[Ticket, ...]) -> tuple[ReplayCase, ...]:
    """只保留已成熟且有可见班次的回放窗口；缺测或截尾窗口不参与补位证据。"""
    known = {record.key: record for record in records}
    built = [ReplayCase.from_point(point, known[point.key]) for point in points if point.key in known]
    return tuple(case for case in built if case is not None)


def _shift_distance(arrival: int, case: ReplayCase) -> float:
    gap = abs(arrival - case.arrival)
    return min(gap, 1440 - gap)


def benefit_for(region: str, arrival: int, estimate: float | None, units: int,
                pool: tuple[ReplayCase, ...]) -> Benefit | None:
    """取同片区、班次相近的已成熟窗口，按预测缺口和到班时刻各取最近的若干个。"""
    if estimate is None or units <= 0:
        return None
    candidates = [case for case in pool if case.region == region]
    if not candidates:
        return None
    ranked = sorted(candidates, key=lambda case: (
        abs(case.estimate - estimate) + REPLAY_ARRIVAL_WEIGHT * _shift_distance(arrival, case),
        case.key))
    near = ranked[:REPLAY_NEIGHBORS]
    observed = tuple(case.observed for case in near)
    relief = mean(min(units, value) for value in observed)
    idle = mean(max(0.0, units - value) for value in observed)
    spread = mean(abs(case.estimate - case.observed) for case in near)
    return Benefit(len(near), units, relief, idle, spread, observed)
