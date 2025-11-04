"""
Circuit Breaker Pattern Implementation
Prevents cascading failures by stopping requests to failing services
"""

import time
from enum import Enum
from datetime import datetime, timedelta
from typing import Optional
import structlog

logger = structlog.get_logger(__name__)


class CircuitState(Enum):
    """Circuit breaker states"""
    CLOSED = "closed"  # Normal operation
    OPEN = "open"      # Blocking requests
    HALF_OPEN = "half_open"  # Testing recovery


class CircuitBreaker:
    """
    Circuit breaker to prevent cascading failures

    States:
    - CLOSED: Normal operation, requests pass through
    - OPEN: Too many failures, requests blocked
    - HALF_OPEN: Testing if service recovered

    Transitions:
    - CLOSED -> OPEN: After failure_threshold consecutive failures
    - OPEN -> HALF_OPEN: After timeout seconds
    - HALF_OPEN -> CLOSED: After recovery_threshold consecutive successes
    - HALF_OPEN -> OPEN: On any failure
    """

    def __init__(
        self,
        failure_threshold: int = 5,
        timeout: int = 60,
        recovery_threshold: int = 3,
        name: str = "circuit"
    ):
        """
        Args:
            failure_threshold: Number of failures before opening circuit
            timeout: Seconds to wait before attempting half-open
            recovery_threshold: Successes needed in half-open to close
            name: Circuit breaker name for logging
        """
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.recovery_threshold = recovery_threshold
        self.name = name

        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time: Optional[datetime] = None
        self.opened_at: Optional[datetime] = None

        logger.info(
            f"Circuit breaker '{name}' initialized",
            circuit=name,
            failure_threshold=failure_threshold,
            timeout=timeout,
            recovery_threshold=recovery_threshold
        )

    def can_proceed(self) -> bool:
        """
        Check if request can proceed

        Returns:
            True if request should proceed, False if blocked
        """
        if self.state == CircuitState.CLOSED:
            return True

        if self.state == CircuitState.OPEN:
            # Check if timeout has elapsed
            if self._should_attempt_reset():
                self._transition_to_half_open()
                return True
            return False

        if self.state == CircuitState.HALF_OPEN:
            # Allow requests in half-open to test recovery
            return True

        return False

    def record_success(self):
        """Record a successful request"""
        if self.state == CircuitState.HALF_OPEN:
            self.success_count += 1
            logger.debug(
                f"Circuit '{self.name}' success in half-open",
                circuit=self.name,
                success_count=self.success_count,
                recovery_threshold=self.recovery_threshold
            )

            if self.success_count >= self.recovery_threshold:
                self._transition_to_closed()

        elif self.state == CircuitState.CLOSED:
            # Reset failure count on success
            self.failure_count = 0

    def record_failure(self):
        """Record a failed request"""
        self.last_failure_time = datetime.now()

        if self.state == CircuitState.CLOSED:
            self.failure_count += 1
            logger.debug(
                f"Circuit '{self.name}' failure",
                circuit=self.name,
                failure_count=self.failure_count,
                threshold=self.failure_threshold
            )

            if self.failure_count >= self.failure_threshold:
                self._transition_to_open()

        elif self.state == CircuitState.HALF_OPEN:
            # Any failure in half-open goes back to open
            logger.warning(
                f"Circuit '{self.name}' failure in half-open, reopening",
                circuit=self.name
            )
            self._transition_to_open()

    def _should_attempt_reset(self) -> bool:
        """Check if enough time has passed to attempt reset"""
        if not self.opened_at:
            return False

        elapsed = (datetime.now() - self.opened_at).total_seconds()
        return elapsed >= self.timeout

    def _transition_to_open(self):
        """Transition to OPEN state"""
        logger.warning(
            f"Circuit '{self.name}' opening",
            circuit=self.name,
            failure_count=self.failure_count,
            threshold=self.failure_threshold
        )

        self.state = CircuitState.OPEN
        self.opened_at = datetime.now()
        self.success_count = 0

    def _transition_to_half_open(self):
        """Transition to HALF_OPEN state"""
        logger.info(
            f"Circuit '{self.name}' entering half-open",
            circuit=self.name
        )

        self.state = CircuitState.HALF_OPEN
        self.failure_count = 0
        self.success_count = 0

    def _transition_to_closed(self):
        """Transition to CLOSED state"""
        logger.info(
            f"Circuit '{self.name}' closing (recovered)",
            circuit=self.name,
            success_count=self.success_count
        )

        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.opened_at = None

    def is_open(self) -> bool:
        """Check if circuit is open"""
        return self.state == CircuitState.OPEN

    def is_closed(self) -> bool:
        """Check if circuit is closed"""
        return self.state == CircuitState.CLOSED

    def is_half_open(self) -> bool:
        """Check if circuit is half-open"""
        return self.state == CircuitState.HALF_OPEN

    def get_state(self) -> dict:
        """Get current circuit breaker state"""
        return {
            "name": self.name,
            "state": self.state.value,
            "failure_count": self.failure_count,
            "success_count": self.success_count,
            "failure_threshold": self.failure_threshold,
            "recovery_threshold": self.recovery_threshold,
            "last_failure_time": self.last_failure_time.isoformat() if self.last_failure_time else None,
            "opened_at": self.opened_at.isoformat() if self.opened_at else None,
            "timeout": self.timeout
        }

    def reset(self):
        """Manually reset circuit breaker to closed state"""
        logger.info(
            f"Circuit '{self.name}' manually reset",
            circuit=self.name
        )

        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time = None
        self.opened_at = None
