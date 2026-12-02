"""
Data models for the Course Registration System.

Defines the course, learner, and operation result
structures used by the registration service.
"""

from dataclasses import dataclass
from typing import Optional, List


@dataclass
class Course:
    """Represents a single course offering."""

    course_id: str
    name: str
    capacity: int


@dataclass
class Learner:
    """Stores learner details and prerequisite eligibility."""

    learner_id: str
    name: str
    prerequisite_completed: bool


@dataclass
class Result:
    """Represents the outcome of an enrollment or drop operation."""

    outcome: str
    learner_id: str
    message: str
    waitlist_position: Optional[int] = None
    promoted: Optional[List[str]] = None

    def __post_init__(self):
        # Initialize an independent list for promoted learners.
        if self.promoted is None:
            self.promoted = []
