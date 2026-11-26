from dataclasses import dataclass
from math import exp
from statistics import median

from .contracts import LearningRow, Probe


@dataclass(frozen=True)
class RecentStation:
    records: tuple[LearningRow, ...]
    neighbors: int
    weights: tuple[float, ...]

    def predict(self, probe: Probe) -> float:
        candidates = self.closest(probe, self.neighbors)
        numerator = 0.0
        denominator = 0.0
        for distance, record in candidates:
            affinity = 1.25 if probe.region == record.probe.region else 0.86
            gain = affinity / (.22 + distance)
            numerator += gain * record.outcome
            denominator += gain
        return numerator/denominator if denominator else 0.0

    def closest(self, probe: Probe, limit: int) -> list[tuple[float, LearningRow]]:
        distances = []
        for row in self.records:
            distance = sum(weight * min(4.0, abs(input_value-history_value))
                           for weight, input_value, history_value in zip(
                               self.weights, probe.standard, row.probe.standard, strict=True))
            age = max(0, probe.day - row.probe.day)
            distance = distance + .4*(1-exp(-age/90)) + .45 * (probe.region != row.probe.region)
            distances.append((distance, row))
        return sorted(distances, key=lambda pair: (pair[0], -pair[1].probe.day, pair[1].probe.key))[:limit]

    def describe(self) -> dict:
        outcomes = [record.outcome for record in self.records]
        return {'neighbors': self.neighbors, 'historical_station_windows': len(outcomes),
                'typical_shortage': median(outcomes), 'feature_weights': list(self.weights),
                'region_mismatch_penalty': .45}


def fit_estimator(rows: tuple[LearningRow, ...]) -> RecentStation:
    feature_weights = (.66, 1.16, .26, .44, .34)
    cutoff = max(8, int(len(rows)*.75))
    early, later = rows[:cutoff], rows[cutoff:]
    trials = []
    for neighbors in (3, 5, 9, 15):
        fitted = RecentStation(early, neighbors, feature_weights)
        score = sum(abs(fitted.predict(row.probe)-row.outcome) for row in later)
        trials.append((score, neighbors))
    _, neighbors = min(trials)
    return RecentStation(rows, neighbors, feature_weights)
