
class RecoveryManager:
    """Manage bounded pick-and-place recovery attempts."""

    def __init__(self, max_attempts=3):
        if max_attempts < 1:
            raise ValueError("max_attempts must be positive")

        self.max_attempts = max_attempts
        self.attempts = 0
        self.current_state = "READY"

    def start(self):
        self.attempts = 0
        self.current_state = "RUNNING"

    def record_failure(self, reason):
        self.attempts += 1

        if self.attempts >= self.max_attempts:
            self.current_state = "FAILED"
            retry = False
        else:
            self.current_state = "RETRYING"
            retry = True

        return {
            "retry": retry,
            "state": self.current_state,
            "attempts": self.attempts,
            "reason": reason,
        }

    def record_success(self):
        self.current_state = "COMPLETED"

    def reset(self):
        self.attempts = 0
        self.current_state = "READY"
