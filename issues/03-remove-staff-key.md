## Summary
Make the demo vacancy action available to everyone, as specified by PRD user story 17 and the PRD changelog (commit `7df061b`).

## Acceptance criteria
- A visitor can use the demo vacancy control without supplying a staff key.
- The application no longer requires a staff-key configuration for this demo flow.
- Documentation clearly states that the public vacancy action is for demo use and is not production authorization.
- Tests verify the vacancy flow works without a configured key.

Related PRD: #1