## Summary
Allow a member to cancel their waitlist reservation and delete their employee and vehicle information, as described in PRD user story 28 and the PRD changelog (commit `7df061b`).

## Acceptance criteria
- A member can cancel their waitlist reservation.
- Cancellation removes the reservation, member information, and associated vehicle records from the database.
- The canceled member is no longer listed or eligible for a lottery draw.
- The member receives clear confirmation and must enroll again from scratch if they return.
- Tests verify the canceled member and associated vehicles are removed and cannot be selected.

Related PRD: #1