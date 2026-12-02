
# Course Registration System – Design Document

## 1. Objective

Implement a simple and reliable course registration service for one course offering.

The service supports:
- Learner enrollment
- Course capacity validation
- Prerequisite validation
- FIFO waitlist management
- Enrollment cancellation
- Automatic waitlist promotion

The implementation uses Python and an in-memory data store.

## 2. Architecture

The solution is divided into three main components.

### models.py
Defines the data models:
- Course
- Learner
- Result

### course_service.py
Contains the business logic:
- Enrollment validation
- Duplicate registration prevention
- Capacity management
- Waitlist management
- Drop processing
- FIFO promotion
- State invariant validation

### main.py
Acts as the application entry point:
- Configures one course offering
- Defines sample learners
- Initializes the registration service
- Demonstrates enrollment and drop operations
- Displays registration status

## 3. Data Model

### Course
- course_id: Unique course identifier
- name: Course name
- capacity: Maximum enrollment capacity

### Learner
- learner_id: Unique learner identifier
- name: Learner name
- prerequisite_completed: Prerequisite completion status

### Result
- outcome: Operation result code
- learner_id: Learner associated with the request
- message: Human-readable result
- waitlist_position: Position in the waitlist, when applicable
- promoted: Learners promoted during the operation

## 4. Business Rules and Invariants

1. A learner can have only one active registration state for this offering.
2. A learner must exist in the learner records.
3. A learner must satisfy prerequisites before enrollment or waitlisting.
4. Enrolled learners must never exceed course capacity.
5. A learner cannot be both enrolled and waitlisted.
6. Duplicate enrollment and waitlist requests are rejected.
7. A learner can drop an active enrollment.
8. A learner can remove themselves from the waitlist.
9. Existing eligible waitlisted learners receive priority over new requests when a seat is available.
10. Waitlist order follows FIFO.
11. Ineligible waitlisted learners are skipped during promotion but retain their original queue position.
12. Promotion stops when available capacity is filled.

## 5. Enrollment Flow

1. Validate learner ID.
2. Verify learner exists.
3. Check whether the learner is already enrolled.
4. Check whether the learner is already waitlisted.
5. Validate prerequisite completion.
6. Promote existing eligible waitlisted learners if seats are available.
7. If capacity is available, enroll the learner.
8. Otherwise, add the eligible learner to the waitlist.

## 6. Drop and Promotion Flow

1. Validate learner ID.
2. Check whether the learner is enrolled.
3. Remove the learner from enrollment.
4. Check the waitlist in FIFO order.
5. Skip learners whose prerequisites are no longer satisfied.
6. Retain skipped learners in their original queue positions.
7. Promote the earliest eligible learner.
8. Stop when the available capacity is filled.

A learner who is not enrolled but is waitlisted can remove themselves from the waitlist.

## 7. Concurrency and Thread Safety

The service uses Python's threading.Lock.

Public operations that read or modify registration state execute under the same lock.

This protects:
- Enrollment count
- Waitlist ordering
- Duplicate request checks
- Drop and promotion operations

The lock provides thread safety within a single running Python process.

It does not provide distributed locking or cross-process transaction guarantees.

## 8. Persistence

The implementation uses in-memory Python collections:
- Dictionary for learner records
- Dictionary for enrolled learners
- Insertion-ordered dictionary for the waitlist

Data is lost when the application process stops.

Database persistence is intentionally excluded because the assessment permits an in-memory prototype.

## 9. Assumptions

1. Only one course offering is supported.
2. Course capacity is configured when the service is initialized.
3. Learner records are supplied when the service is initialized.
4. Prerequisite completion is represented as a Boolean.
5. Learners who fail prerequisites cannot join the waitlist.
6. Prerequisites are checked again during promotion.
7. An ineligible waitlisted learner is skipped but retains their queue position.
8. Existing eligible waitlisted learners have priority over new enrollment requests when a seat is available.
9. Dropping an enrollment removes the active registration record. A learner may submit a new request later if eligible and capacity permits.

## 10. Testing Strategy

Automated tests use pytest.

Coverage includes:
- Successful enrollment
- Full course and waitlist behavior
- Duplicate enrollment
- Duplicate waitlist requests
- Prerequisite failure
- FIFO promotion
- Ineligible learner handling
- Invalid learner requests
- Invalid and repeated drops
- Waitlist removal
- Capacity enforcement
- State invariant validation

## 11. Limitations and Future Improvements

- No persistent database.
- No API or frontend.
- No multi-course or multi-term support.
- No distributed concurrency control.
- No authentication or authorization.
- No historical enrollment audit trail.

These features are outside the current assessment scope.
