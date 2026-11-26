from dataclasses import replace

import pytest

from cyclefloat.availability_eval.contracts import ValidationPoint
from cyclefloat.availability_eval.replay_benefit import ReplayCase,benefit_for,cases
from cyclefloat.dock_events.contracts import Hold,Ticket
from cyclefloat.reposition_plan.calendar import packing_order
from cyclefloat.reposition_plan.contracts import Candidate,Disposition,Draft
from cyclefloat.reposition_plan.domain import return_buffer
from cyclefloat.reposition_plan.service import draft
from cyclefloat.tide_factors.contracts import Prepared
from cyclefloat.tide_factors.service import prepare
from cyclefloat.trip_maturity.contracts import Windows
from cyclefloat.trip_maturity.service import split


def signal(key,region='站点A',arrival=600,slots=30.0,commute=40.0):
    record=Ticket(key,region,'组',100,100,1,arrival,120,Hold.CLEAR,
                  (20.0,10.0,5.0,slots,1.0,commute),5.0,101,None,True,'live')
    return Prepared(record,(0,)*6,(0,)*5,(0,)*5,(),(),0.0)


def sample(key,region,estimate,observed,confirmed=True,arrival=600):
    return ReplayCase(key,region,100,arrival,estimate,observed) if confirmed else None


def booked(key,estimate,observed,units=4):
    plan=Draft(signal(key),Disposition.BOOKED,units,min(3,units),1,10,20,'补位','回收片区')
    note=benefit_for('站点A',600,estimate,units,(sample(key,'站点A',estimate,observed),))
    return Candidate(plan,estimate,None,(),note)


# 相近班次回放：比较补位减少的缺车与额外闲置，估高不再天然优先
def test_benefit_compares_relief_with_idle():
    notes=tuple(sample(name,'站点A',estimate,observed)
                for name,estimate,observed in (('a',0.0,0.0),('b',1.0,0.0),('c',2.0,0.0),('d',50.0,60.0)))
    note=benefit_for('站点A',600,100.0,4,notes)
    assert note.neighbors==4
    assert note.relief==pytest.approx((0+0+0+4)/4)
    assert note.idle==pytest.approx((4+4+4+0)/4)
    assert note.net==pytest.approx(-2.0)
    assert not note.justifies()


def test_benefit_justifies_when_observed_covers_request():
    note=benefit_for('站点A',600,100.0,8,(sample('a','站点A',8.0,100.0),))
    assert note.relief==8 and note.idle==0 and note.justifies()


def test_benefit_needs_matured_same_region_positive_request():
    assert benefit_for('站点A',600,100.0,5,(sample('b','站点B',9.0,90.0),)) is None
    assert benefit_for('站点A',600,None,5,(sample('a','站点A',9.0,90.0),)) is None
    assert benefit_for('站点A',600,100.0,0,(sample('a','站点A',9.0,90.0),)) is None


def test_cases_skip_unmatured_and_unmatched(source):
    points=(ValidationPoint('missing','站点A',100,3.0,2.0,True),)
    assert cases(points,(source.tickets[0],))==()
    point=points[0]
    known=replace(source.tickets[0],key='missing')
    built=cases((point,), (known,))
    assert len(built)==1 and built[0].arrival==known.arrival


def test_packing_puts_proven_benefit_before_flat_prediction():
    proven=booked('proven',30.0,40.0)
    flat=booked('flat',30.0,0.0)
    order=packing_order([flat,proven],'early_run')
    assert [row.draft.signal.record.key for row in order]==['proven','flat']
    assert order[0].evidence.justifies() and not order[1].evidence.justifies()


def test_packing_stays_deterministic_with_equal_evidence():
    left=booked('x',10.0,12.0)
    right=booked('y',10.0,12.0)
    assert packing_order([left,right],'early_run')==packing_order([right,left],'early_run')


# 空桩缺测转人工，不按中位数补值。
def test_missing_slots_goes_manual(prepared):
    slot_index=3
    row=next(item for item in prepared.vintage.live
             if item.raw[slot_index] is not None and item.arrival+item.window>400)
    missing=replace(row,raw=(*row.raw[:slot_index],None,*row.raw[slot_index+1:]))
    view=prepare(prepared.profile,missing)
    plan=draft(view,30.0,1.0)
    assert plan.state==Disposition.MANUAL and plan.units==0
    assert '空桩' in plan.why


# 派车保留归还缓冲，换乘压力高时多留两格。
def test_return_buffer_widens_under_pressure():
    assert return_buffer(40.0)==4
    assert return_buffer(70.0)==6


# 回放特征冻结在回放截止，迟到修订不改变当时的预测输入。
def test_late_revision_cannot_enter_replay_inputs(source):
    vintage=split(source.tickets,Windows())
    original=vintage.holdout.evaluated[0]
    late=replace(original,revision=original.revision+1,received=Windows().holdout_end+3,
                 raw=(original.raw[0]+7,*original.raw[1:]),target=(original.target or 0)+2)
    amended=split((*source.tickets,late),Windows())
    frozen={item.key:item for item in vintage.holdout.evaluated}[original.key]
    current={item.key:item for item in amended.holdout.evaluated}[original.key]
    assert current==frozen
    visible={item.key:item for item in amended.snapshot.accepted}[original.key]
    assert visible==late
