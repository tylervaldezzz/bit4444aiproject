## Summary
Add vehicle management to each waitlist reservation, as described in PRD user stories 23–27 and the PRD changelog (commit `7df061b`).

## Acceptance criteria
- A member can add, edit, and remove vehicle details (year, make, model, and plate).
- Each reservation can have no more than two vehicles.
- Plate values are required, limited to 1–7 characters, and duplicate registered plates are rejected with a clear message.
- Vehicle records are persisted and associated with the correct member.
- Tests cover vehicle CRUD, field validation, the two-vehicle limit, and duplicate plates.

Related PRD: #1