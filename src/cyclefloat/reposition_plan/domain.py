from math import ceil

from ..tide_factors.contracts import Prepared
from .contracts import Disposition, Draft


def interpret(resolved: Prepared, value: float, uncertainty: float) -> Draft:
    probe = resolved.record

    def block(reason: str) -> Draft:
        return Draft(resolved,Disposition.MANUAL,0,0,1,0,0,reason,'')

    def normal(reason: str) -> Draft:
        return Draft(resolved,Disposition.NORMAL,0,0,1,0,0,reason,'')

    def proposal(qty: int, priority: float, minutes: int, reason: str, resource: str,
                 *, minimum: int | None = None, unit: int = 1) -> Draft:
        return Draft(resolved,Disposition.BOOKED,qty,qty if minimum is None else minimum,
                     unit,priority,minutes,reason,resource)

    departures, arrivals, bikes, slots, rain, commute = resolved.raw
    physical_spare = max(0, int(slots) - 4 - int(commute >= 63) * 2)
    if probe.window < 26 or physical_spare == 0:
        return block('现场停车边界或调度车会面窗口不足')
    shortage = min(physical_spare, max(0, ceil(value)))
    if shortage < 3 and departures <= arrivals + bikes:
        return normal('净流入与现有车辆足够覆盖本窗需求')
    if shortage < 1:
        return normal('保留空桩作为归还缓冲')
    urgent = 2*shortage + commute * .3 + max(0, 9-bikes) * 3
    return proposal(min(shortage, 14), urgent, 13, '空桩扣除归还缓冲后安排补位', '回收片区',
                    minimum=min(3, shortage))
