
from src.models import Course, Learner
from src.course_service import CourseRegistrationService


# Configure one course offering
course = Course(
    "C101",
    "Python Advanced",
    3
)


# Sample learners
learners = [
    Learner("101", "Arun Kumar", True),
    Learner("102", "Bala Krishna", True),
    Learner("103", "Charan Reddy", True),
    Learner("104", "David John", True),
    Learner("105", "Ethan Paul", False),
    Learner("106", "Farhan Ali", True),
]


# Initialize registration service
service = CourseRegistrationService(course, learners)


# Display operation result
def display_result(result):

    learner_name = service.learners.get(
        result.learner_id
    )

    if learner_name:
        learner_name = learner_name.name
    else:
        learner_name = str(result.learner_id)

    print(f"\nLearner: {learner_name}")
    print(f"Outcome: {result.outcome}")
    print(f"Message: {result.message}")

    if result.waitlist_position is not None:
        print(f"Waitlist position: {result.waitlist_position}")

    if result.promoted:
        promoted_names = [
            service.learners[learner_id].name
            for learner_id in result.promoted
        ]
        print(f"Promoted learners: {', '.join(promoted_names)}")


# Display current course registration status
def display_course_status():

    enrolled, waitlisted = service.snapshot()

    print("\n========== COURSE STATUS ==========")
    print(f"Course: {course.name}")
    print(f"Capacity: {course.capacity}")
    print(f"Enrolled: {len(enrolled)}")

    print("\nEnrolled learners:")

    if enrolled:
        for learner_id in enrolled:
            print(f" - {service.learners[learner_id].name}")
    else:
        print(" - None")

    print("\nWaitlisted learners:")

    if waitlisted:
        for position, learner_id in enumerate(waitlisted, start=1):
            learner = service.learners[learner_id]
            print(f" {position}. {learner.name}")
    else:
        print(" - None")

    print("===================================")


# Demonstrate enrollment
print("\n========== ENROLLMENT PROCESS ==========")

for learner in learners:
    result = service.enroll(learner.learner_id)
    display_result(result)


# Display initial registration status
display_course_status()


# Demonstrate dropping an enrolled learner
print("\n========== DROP PROCESS ==========")

result = service.drop("101")
display_result(result)


# Display updated registration status
display_course_status()


# Verify registration invariants
service.check_invariants()

print("\nAll registration invariants are valid.")
