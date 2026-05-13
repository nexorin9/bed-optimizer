class SolverTimeoutError(Exception):
    """Raised when the solver exceeds the configured time limit."""
    pass


class InfeasibleSolutionError(Exception):
    """Raised when no feasible solution exists under given constraints."""

    def __init__(self, message: str = "No feasible solution found", conflicting_constraints: list = None):
        super().__init__(message)
        self.conflicting_constraints = conflicting_constraints or []