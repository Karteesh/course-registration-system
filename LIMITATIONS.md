
# Limitations and Future Improvements

## Current Limitations

1. **In-memory storage:** Registration data is lost when the application stops.
2. **Single course:** Only one course offering is supported.
3. **Basic prerequisites:** Prerequisite completion is represented using a Boolean value.
4. **Single-process locking:** `threading.Lock` protects operations within one service instance, not across multiple processes.
5. **No user interface:** The application runs through a Python demonstration script.
6. **No authentication:** Learner identity and access control are outside the current scope.

## Future Improvements

- Introduce database persistence and transactions.
- Support multiple course offerings.
- Add API endpoints for enrollment and dropping.
- Implement authentication and authorization.
- Add registration history and audit logging.
- Support distributed concurrency control.
