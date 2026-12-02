
# AI Usage

AI was used as an engineering assistant during requirement analysis, code development, test creation, and documentation.

### AI Contributions
- Suggested the application structure and data models.
- Assisted with enrollment, drop, and FIFO waitlist logic.
- Suggested test scenarios for acceptance criteria.
- Assisted in preparing technical documentation.

### Engineering Decisions
- Reviewed and adapted AI-generated suggestions.
- Used Python dataclasses and in-memory storage.
- Kept the implementation limited to one course offering.
- Used FIFO promotion and `threading.Lock`.
- Selected the policy to skip ineligible learners while retaining their waitlist position.

### Verification
Used pytest to validate enrollment, capacity, prerequisites, duplicate requests, waitlist promotion, and concurrent enrollment.

AI suggestions were reviewed rather than accepted without verification.
