
# Course Registration System

A simple Python-based course registration service supporting enrollment, dropping, capacity validation, FIFO waitlist management, and automatic promotion.

## Features

- Enroll eligible learners.
- Enforce course capacity.
- Prevent duplicate registrations.
- Validate prerequisites.
- Maintain a FIFO waitlist.
- Promote the earliest eligible learner when a seat becomes available.
- Skip ineligible waitlisted learners while retaining their queue position.
- Protect registration operations using threading.Lock.

## Project Structure

```text
course_registration/
├── src/
│   ├── __init__.py
│   ├── models.py
│   └── course_service.py
├── tests/
│   ├── __init__.py
│   └── test_course_service.py
├── main.py
├── requirements.txt
├── README.md
├── DESIGN.md
├── AI_USAGE.md
└── LIMITATIONS.md
```

## Requirements

- Python 3.10 or later
- pytest

## Setup

Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

## Run Application

```powershell
python main.py
```

## Run Automated Tests

```powershell
python -m pytest -v
```

## Configuration

The sample course offering is configured in `main.py`.

- Course ID: C101
- Course Name: Python Advanced
- Capacity: 3

Sample learners are also defined in `main.py`.

## GitHub Actions

GitHub Actions automatically runs the Python tests whenever code is pushed or a pull request is created.

- Installs Python and project dependencies.
- Runs tests using `pytest`.
- Shows the test results in the GitHub Actions tab.

## Design

Refer to `DESIGN.md` for architecture, business rules, assumptions, and concurrency details.

Refer to `AI_USAGE.md` for the AI-assisted development record.
