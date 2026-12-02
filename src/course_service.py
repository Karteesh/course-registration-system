"""
Course Registration Service

Manages enrollment, dropping, and FIFO waitlist promotion
for a single course offering.

Business rules:
- Enrollment cannot exceed course capacity.
- Only eligible learners can enroll or join the waitlist.
- Duplicate enrollment and waitlist requests are rejected.
- Existing eligible waitlisted learners receive priority.
- Ineligible waitlisted learners are skipped but retain
  their original queue position.

Concurrency:
- A threading lock protects registration operations
  from concurrent modifications.

Storage:
- Registration data is maintained in memory.
"""

import threading

from src.models import Result


class CourseRegistrationService:
    """Handles registration operations for one course offering."""

    def __init__(self, course, learners):
        self.course = course

        # Index learners by their unique IDs.
        self.learners = {
            learner.learner_id: learner
            for learner in learners
        }

        self.enrollments = {}

        # Python dictionaries preserve insertion order (FIFO).
        self.waitlist = {}

        # Protect shared registration state.
        self.lock = threading.Lock()

        if (
            not isinstance(course.capacity, int)
            or isinstance(course.capacity, bool)
            or course.capacity < 1
        ):
            raise ValueError("Course capacity must be a positive integer")

    def enroll(self, learner_id):
        """Enroll an eligible learner or add them to the waitlist."""

        with self.lock:

            # Validate learner ID.
            if not isinstance(learner_id, str) or not learner_id.strip():
                return Result("INVALID_REQUEST", learner_id, "Invalid learner ID")

            learner = self.learners.get(learner_id)

            if learner is None:
                return Result("INVALID_REQUEST", learner_id, "Unknown learner")

            # Prevent duplicate registration.
            if learner_id in self.enrollments:
                return Result("ALREADY_ENROLLED", learner_id, "Learner already registered")

            if learner_id in self.waitlist:
                return Result(
                    "ALREADY_WAITLISTED",
                    learner_id,
                    "Learner already on waitlist",
                    waitlist_position=self._position(learner_id)
                )

            # Validate prerequisite completion.
            if not learner.prerequisite_completed:
                return Result("INELIGIBLE", learner_id, "Prerequisite not completed")

            # Give existing eligible waitlisted learners priority.
            promoted = self._fill_seats()

            if len(self.enrollments) < self.course.capacity:
                self.enrollments[learner_id] = "enrolled"

                return Result(
                    "ENROLLED",
                    learner_id,
                    "Enrollment successful",
                    promoted=promoted
                )

            # Add eligible learner to the FIFO waitlist.
            self.waitlist[learner_id] = None

            return Result(
                "WAITLISTED",
                learner_id,
                "Course full. Added to waitlist",
                waitlist_position=self._position(learner_id),
                promoted=promoted
            )

    def drop(self, learner_id):
        """Drop an enrolled learner or remove them from the waitlist."""

        with self.lock:

            if not isinstance(learner_id, str) or not learner_id.strip():
                return Result("INVALID_REQUEST", learner_id, "Invalid learner ID")

            if learner_id in self.enrollments:

                del self.enrollments[learner_id]

                # Fill the newly available seat from the waitlist.
                promoted = self._fill_seats()

                return Result(
                    "DROPPED",
                    learner_id,
                    "Drop successful",
                    promoted=promoted
                )

            # Allow learners to remove themselves from the waitlist.
            if learner_id in self.waitlist:

                del self.waitlist[learner_id]

                return Result(
                    "REMOVED_FROM_WAITLIST",
                    learner_id,
                    "Removed from waitlist"
                )

            return Result(
                "NOT_ENROLLED",
                learner_id,
                "Learner is neither enrolled nor waitlisted"
            )

    def promote_eligible(self):
        """Promote eligible waitlisted learners into available seats."""

        with self.lock:
            return self._fill_seats()

    def snapshot(self):
        """Return a snapshot of current enrollment and waitlist IDs."""

        with self.lock:
            return (
                set(self.enrollments),
                list(self.waitlist)
            )

    def check_invariants(self):
        """Validate capacity, registration uniqueness, and queue consistency."""

        with self.lock:

            # Enrollment must never exceed capacity.
            assert len(self.enrollments) <= self.course.capacity

            # A learner cannot be enrolled and waitlisted simultaneously.
            assert not (set(self.enrollments) & set(self.waitlist))

            # All registered learners must have valid IDs.
            assert all(
                isinstance(learner_id, str) and learner_id.strip()
                for learner_id in list(self.enrollments) + list(self.waitlist)
            )

            # An eligible learner must not wait while a seat is available.
            if len(self.enrollments) < self.course.capacity:
                assert not any(
                    self.learners[learner_id].prerequisite_completed
                    for learner_id in self.waitlist
                )

    def _position(self, learner_id):
        """Return the learner's 1-based waitlist position."""

        return list(self.waitlist).index(learner_id) + 1

    def _fill_seats(self):
        """
        Promote the earliest eligible waitlisted learners.

        Ineligible learners are skipped but retain their
        original queue positions.
        """

        promoted = []

        if len(self.enrollments) >= self.course.capacity:
            return promoted

        # Iterate over a copy because the waitlist changes during promotion.
        for learner_id in list(self.waitlist):

            if len(self.enrollments) >= self.course.capacity:
                break

            learner = self.learners[learner_id]

            if not learner.prerequisite_completed:
                continue

            del self.waitlist[learner_id]
            self.enrollments[learner_id] = "enrolled"

            promoted.append(learner_id)

        return promoted
