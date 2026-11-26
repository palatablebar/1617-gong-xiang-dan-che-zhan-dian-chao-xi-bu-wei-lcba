# 业务模块与回归证据

AI/ML / 传统ML · 中型

## 功能模块

| 编号 | 业务模块 | 交付内容 | 核心文件 | 测试文件 |
| --- | --- | --- | --- | --- |
| M1 | `dock_events` | 验签、换版与隔离 | `src/cyclefloat/dock_events/contracts.py` `src/cyclefloat/dock_events/parsing.py` `src/cyclefloat/dock_events/service.py` | `tests/test_dock_events.py` |
| M2 | `trip_maturity` | 按可见时点冻结样本和结果 | `src/cyclefloat/trip_maturity/contracts.py` `src/cyclefloat/trip_maturity/revisions.py` `src/cyclefloat/trip_maturity/service.py` | `tests/test_trip_maturity.py` |
| M3 | `tide_factors` | 形成训练与当班共用的领域特征 | `src/cyclefloat/tide_factors/contracts.py` `src/cyclefloat/tide_factors/indicators.py` `src/cyclefloat/tide_factors/service.py` | `tests/test_tide_factors.py` |
| M4 | `station_neighbors` | 估计业务结果并输出本地归因 | `src/cyclefloat/station_neighbors/contracts.py` `src/cyclefloat/station_neighbors/estimator.py` `src/cyclefloat/station_neighbors/service.py` | `tests/test_station_neighbors.py` |
| M5 | `availability_eval` | 逐窗校准、与历史基线比较，并用相近班次回放衡量补位收益 | `src/cyclefloat/availability_eval/contracts.py` `src/cyclefloat/availability_eval/calibration.py` `src/cyclefloat/availability_eval/replay_benefit.py` `src/cyclefloat/availability_eval/service.py` | `tests/test_availability_eval.py` `tests/test_replay_benefit.py` |
| M6 | `trip_shift` | 识别缺测、未建档与分布变动 | `src/cyclefloat/trip_shift/contracts.py` `src/cyclefloat/trip_shift/distribution.py` `src/cyclefloat/trip_shift/service.py` | `tests/test_trip_shift.py` |
| M7 | `reposition_plan` | 按业务规则锁定和分派资源 | `src/cyclefloat/reposition_plan/contracts.py` `src/cyclefloat/reposition_plan/domain.py` `src/cyclefloat/reposition_plan/service.py` | `tests/test_reposition_plan.py` |
| M8 | `curb_manifest` | 按版本发布、导出、回查与对账 | `src/cyclefloat/curb_manifest/contracts.py` `src/cyclefloat/curb_manifest/storage.py` `src/cyclefloat/curb_manifest/service.py` | `tests/test_curb_manifest.py` |

## 高风险边界

| 编号 | 可观察后果 | 处理位置 | 回归用例 |
| --- | --- | --- | --- |
| TRAP-14 | 同版互斥读数隔离后继续处理其他单据 | `src/cyclefloat/trip_maturity/service.py` | `tests/test_trip_maturity.py::test_exact_resends_and_conflicts` |
| TRAP-19 | 单据锁定优先于排队和默认动作 | `src/cyclefloat/reposition_plan/service.py` | `tests/test_reposition_plan.py::test_locked_cannot_book` |
| TRAP-23 | 可见日等于截止的单据属于下一个窗口 | `src/cyclefloat/trip_maturity/service.py` | `tests/test_trip_maturity.py::test_at_cut_is_future` |
| TRAP-26 | 陈旧发布请求保留已生效的派工版 | `src/cyclefloat/curb_manifest/service.py` | `tests/test_curb_manifest.py::test_stale_leaves_head` |
| TRAP-32 | 恒定训练轴避免除零和新偏移误放 | `src/cyclefloat/tide_factors/service.py` | `tests/test_tide_factors.py::test_constant_axis` |
| TRAP-42 | 未来修订绝不替换前序训练证据 | `src/cyclefloat/trip_maturity/service.py` | `tests/test_trip_maturity.py::test_late_revision_cannot_revise_past` |
| TRAP-43 | 回放没有正例时说明指标不可定义 | `src/cyclefloat/availability_eval/service.py` | `tests/test_availability_eval.py::test_no_positive_average_precision` |
| TRAP-44 | 未建档片区会拒识，异常流量高时禁止发布 | `src/cyclefloat/trip_shift/service.py` | `tests/test_trip_shift.py::test_unseen_blocks_when_majority` |
| TRAP-53 | 批中相邻样本不改变单条评分 | `src/cyclefloat/station_neighbors/service.py` | `tests/test_station_neighbors.py::test_point_invariance` |
| TRAP-54 | 账簿参数变化会改变模型摘要并重算 | `src/cyclefloat/station_neighbors/service.py` | `tests/test_station_neighbors.py::test_fitted_signature_tracks_source` |
| TRAP-55 | 回放特征冻结在回放截止，迟到修订不改写当时预测 | `src/cyclefloat/trip_maturity/service.py` | `tests/test_replay_benefit.py::test_late_revision_cannot_enter_replay_inputs` |
| TRAP-56 | 回放证明补位减少多于闲置才优先，否则先补更稳的站 | `src/cyclefloat/reposition_plan/calendar.py` | `tests/test_replay_benefit.py::test_packing_puts_proven_benefit_before_flat_prediction` |
| TRAP-57 | 空桩缺测转人工，不按中位数补可停位 | `src/cyclefloat/reposition_plan/domain.py` | `tests/test_replay_benefit.py::test_missing_slots_goes_manual` |
| TRAP-58 | 空桩读数更新后旧预览失效，须重算才能签发 | `src/cyclefloat/api.py` | `tests/test_http_and_cli.py::test_slot_reading_update_invalidates_old_preview` |
