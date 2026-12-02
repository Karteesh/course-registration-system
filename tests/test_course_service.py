"""
Automated tests for the Course Registration System.

Validates:
- Successful enrollment and course capacity.
- Duplicate enrollment and waitlist prevention.
- Prerequisite validation.
- FIFO waitlist promotion.
- Handling of ineligible waitlisted learners.
- Invalid and repeated drop requests.
- Waitlist removal.
- Registration state invariants.
- Concurrent enrollment requests.
- Prerequisite re-evaluation and promotion.

Test framework: pytest
"""

import pytest
from concurrent.futures import ThreadPoolExecutor

from src.models import Course, Learner
from src.course_service import CourseRegistrationService


@pytest.fixture
def service():
    """Create a course offering and sample learners for testing."""

    course = Course("C101", "Python Advanced", 3)

    learners = [
        Learner("101", "Arun Kumar", True),
        Learner("102", "Bala Krishna", True),
        Learner("103", "Charan Reddy", True),
        Learner("104", "David John", True),
        Learner("105", "Ethan Paul", False),
        Learner("106", "Farhan Ali", True),
    ]

    return CourseRegistrationService(course, learners)


# --------------------------------------------------
# Enrollment tests
# --------------------------------------------------

def test_enrollment_with_available_capacity(service):
    """Verify enrollment succeeds when seats are available."""

    result = service.enroll("101")

    assert result.outcome == "ENROLLED"
    assert "101" in service.enrollments


def test_eligible_learner_added_to_waitlist_when_course_is_full(service):
    """Verify eligible learners join the waitlist when the course is full."""

    service.enroll("101")
    service.enroll("102")
    service.enroll("103")

    result = service.enroll("104")

    assert result.outcome == "WAITLISTED"
    assert result.waitlist_position == 1
    assert "104" in service.waitlist


def test_duplicate_enrollment_is_rejected(service):
    """Verify a learner cannot enroll more than once."""

    service.enroll("101")

    result = service.enroll("101")

    assert result.outcome == "ALREADY_ENROLLED"
    assert len(service.enrollments) == 1


def test_duplicate_waitlist_entry_is_rejected(service):
    """Verify duplicate waitlist requests do not create duplicate entries."""

    service.enroll("101")
    service.enroll("102")
    service.enroll("103")
    service.enroll("104")

    result = service.enroll("104")

    assert result.outcome == "ALREADY_WAITLISTED"
    assert result.waitlist_position == 1
    assert list(service.waitlist) == ["104"]


def test_prerequisite_failure(service):
    """Verify learners without completed prerequisites are rejected."""

    result = service.enroll("105")

    assert result.outcome == "INELIGIBLE"
    assert "105" not in service.enrollments
    assert "105" not in service.waitlist


# --------------------------------------------------
# Waitlist and promotion tests
# --------------------------------------------------

def test_fifo_waitlist_promotion(service):
    """Verify the earliest eligible waitlisted learner is promoted first."""

    service.enroll("101")
    service.enroll("102")
    service.enroll("103")
    service.enroll("104")
    service.enroll("106")

    result = service.drop("101")

    assert result.outcome == "DROPPED"
    assert result.promoted == ["104"]

    assert "104" in service.enrollments
    assert "106" in service.waitlist


def test_ineligible_waitlisted_learner_is_skipped_but_retained(service):
    """Verify ineligible learners are skipped but retain their queue position."""

    service.enroll("101")
    service.enroll("102")
    service.enroll("103")
    service.enroll("104")
    service.enroll("106")

    # David becomes ineligible after joining the waitlist.
    service.learners["104"].prerequisite_completed = False

    result = service.drop("101")

    assert result.outcome == "DROPPED"
    assert result.promoted == ["106"]

    assert "104" in service.waitlist
    assert "106" in service.enrollments


def test_waitlisted_learner_can_remove_themselves(service):
    """Verify a learner can remove their own waitlist entry."""

    service.enroll("101")
    service.enroll("102")
    service.enroll("103")
    service.enroll("104")

    result = service.drop("104")

    assert result.outcome == "REMOVED_FROM_WAITLIST"
    assert "104" not in service.waitlist


def test_promote_eligible_after_prerequisite_changes(service):
    """Verify a learner can be promoted after completing a prerequisite."""

    service.enroll("101")
    service.enroll("102")
    service.enroll("103")
    service.enroll("104")

    # David becomes ineligible before a seat is released.
    service.learners["104"].prerequisite_completed = False

    service.drop("101")

    assert "104" in service.waitlist

    # David subsequently completes the prerequisite.
    service.learners["104"].prerequisite_completed = True

    promoted = service.promote_eligible()

    assert promoted == ["104"]
    assert "104" in service.enrollments
    assert "104" not in service.waitlist


# --------------------------------------------------
# Validation and drop tests
# --------------------------------------------------

def test_invalid_learner_id(service):
    """Verify unknown learners cannot register."""

    result = service.enroll("UNKNOWN")

    assert result.outcome == "INVALID_REQUEST"
    assert len(service.enrollments) == 0


def test_invalid_drop(service):
    """Verify dropping an unknown learner returns a clear result."""

    result = service.drop("UNKNOWN")

    assert result.outcome == "NOT_ENROLLED"
    assert len(service.enrollments) == 0


def test_repeated_drop_does_not_corrupt_state(service):
    """Verify dropping the same enrollment twice is handled safely."""

    service.enroll("101")

    first_result = service.drop("101")
    second_result = service.drop("101")

    assert first_result.outcome == "DROPPED"
    assert second_result.outcome == "NOT_ENROLLED"

    assert service.enrollments == {}
    assert service.waitlist == {}


# --------------------------------------------------
# Capacity and invariant tests
# --------------------------------------------------

def test_capacity_cannot_be_exceeded(service):
    """Verify enrollment never exceeds the configured capacity."""

    for learner_id in ["101", "102", "103", "104", "106"]:
        service.enroll(learner_id)

    enrolled, waitlisted = service.snapshot()

    assert len(enrolled) == 3
    assert len(waitlisted) == 2


def test_invariants_after_enrollment_and_drop(service):
    """Verify registration invariants remain valid after operations."""

    service.enroll("101")
    service.enroll("102")
    service.enroll("103")
    service.enroll("104")

    service.check_invariants()

    service.drop("101")

    service.check_invariants()


# --------------------------------------------------
# Concurrency test
# --------------------------------------------------

def test_concurrent_enrollment_does_not_exceed_capacity():
    """Verify simultaneous enrollment requests respect course capacity."""

    course = Course("C102", "Cloud Computing", 1)

    learners = [
        Learner("201", "Gopal", True),
        Learner("202", "Hari", True),
    ]

    service = CourseRegistrationService(course, learners)

    # Both learners attempt to register concurrently.
    with ThreadPoolExecutor(max_workers=2) as executor:

        futures = [
            executor.submit(service.enroll, learner_id)
            for learner_id in ["201", "202"]
        ]

        results = [future.result() for future in futures]

    outcomes = [result.outcome for result in results]

    # Exactly one learner should enroll and one should be waitlisted.
    assert outcomes.count("ENROLLED") == 1
    assert outcomes.count("WAITLISTED") == 1

    enrolled, waitlisted = service.snapshot()

    assert len(enrolled) == 1
    assert len(waitlisted) == 1

    service.check_invariants()


# --------------------------------------------------
# Invalid course configuration tests
# --------------------------------------------------

@pytest.mark.parametrize("capacity", [0, -1])
def test_invalid_course_capacity(capacity):
    """Verify zero and negative course capacities are rejected."""

    course = Course("C101", "Python Advanced", capacity)

    with pytest.raises(ValueError):
        CourseRegistrationService(course, [])
