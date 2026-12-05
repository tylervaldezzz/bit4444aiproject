## Parent

A reference to the parent issue: #1

## What to build

Update the waitlist position / spot status flow so a member holding an awarded parking spot can confirm their assigned spot. Also update renewal behavior so awarded spot holders receive a clear message that renewal is waitlist-only, while active waitlist members keep the existing renewal flow.

## Acceptance criteria

- [ ] The status lookup is renamed or presented as "Check waitlist position / spot".
- [ ] An employee lookup with an awarded pass shows the assigned parking spot and a confirmation that the employee holds a spot.
- [ ] A spot holder who submits the renewal flow receives a clear message that they already hold a spot and do not need to renew.
- [ ] Active waitlist members can continue to renew their waitlist membership normally.
- [ ] Expired or unknown waitlist emails do not receive misleading spot-holder status.
- [ ] Behavior-level tests verify spot-holder status, waitlist-only renewal, and the unchanged waitlist renewal flow.

## Blocked by

None - can start immediately