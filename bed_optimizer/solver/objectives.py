from dataclasses import dataclass


@dataclass
class MultiObjective:
    """Weighted multi-objective optimization.

    Objectives:
        1. Minimize total wait time (weighted by emergency level)
        2. Balance bed utilization across wards
    """

    waittime_weight: float = 0.7
    balance_weight: float = 0.3

    def combined_cost(self, waittime_cost: float, balance_cost: float) -> float:
        """Combine individual objective costs into single scalar cost."""
        return self.waittime_weight * waittime_cost + self.balance_weight * balance_cost

    def normalize_waittime(self, total_wait_hours: float, n_patients: int) -> float:
        """Normalize wait time by number of patients."""
        if n_patients == 0:
            return 0.0
        return total_wait_hours / n_patients

    def balance_score(self, ward_utilizations: dict) -> float:
        """Calculate balance score as variance of ward utilization rates."""
        if not ward_utilizations:
            return 0.0
        utilisations = list(ward_utilizations.values())
        mean = sum(utilisations) / len(utilisations)
        variance = sum((u - mean) ** 2 for u in utilisations) / len(utilisations)
        return variance