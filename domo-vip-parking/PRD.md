# DOMO VIP Parking Waitlist and Lottery

## Problem Statement

DOMO employees have no clear, consistent way to request one of the ten premium parking spaces. Without a shared view of availability, a transparent waitlist, and a defined method for awarding newly opened spaces, employees cannot tell whether they are eligible or how assignments are made. The program also needs a clear annual membership fee and renewal rule so that the lottery includes only current members.

## Solution

Provide a responsive web application that displays the ten VIP spots and current capacity, lets DOMO employees join and renew an annual waitlist membership, and shows their informational waitlist position. When a space opens, award it through a random draw among active, paid-up members. The initial release is a demo: its $100 USD annual fee is simulated, employee access is restricted by a configurable email domain rather than verified identity, and any demo visitor can simulate a spot becoming vacant.

## User Stories

1. As a DOMO employee, I want to join the VIP parking waitlist with my work email, so that the program can associate my request with an employee.
2. As a program participant, I want to confirm the annual fee before joining, so that I understand the cost of remaining eligible.
3. As a demo user, I want the annual fee to be recorded without collecting card details, so that I can try the complete enrollment flow safely.
4. As a non-DOMO visitor, I want the enrollment form to reject an email outside the configured company domain, so that the demo represents an employee-only program.
5. As an employee who already has an active waitlist entry or an awarded pass, I want duplicate enrollment prevented, so that one person cannot occupy multiple lottery entries.
6. As an employee, I want to see all ten VIP spots and their locations, so that I can understand what the program offers.
7. As an employee, I want to see how many VIP spots are in use and how many are open, so that I can understand current capacity.
8. As an employee, I want to see the total number of active waitlist members, so that I can understand the size of the applicant pool.
9. As an active member, I want to check my reference position using my work email, so that I can confirm that my membership is represented.
10. As an active member, I want the application to explain that reference position does not determine selection, so that I do not mistake the display for a first-in-first-out queue.
11. As an eligible member, I want each newly opened spot to be awarded by a random draw, so that every eligible member has an equal chance at that opening.
12. As a member, I want an open spot to be assigned automatically when the program processes a vacancy, so that an available pass does not remain unassigned while eligible members wait.
13. As a member whose annual term is ending, I want to renew for another year, so that I can remain eligible for future draws.
14. As a member with an expired term, I want the application to exclude me from draws until I renew, so that eligibility is tied to a current annual membership.
15. As a member, I want clear confirmation when I join, renew, or receive a spot, so that I know the outcome of my action.
16. As a demo visitor, I want to mark an occupied spot vacant when a holder leaves or a pass is reclaimed, so that the lottery can respond to a real or simulated opening.
17. As a program operator, I want the vacancy action to be available to everyone for demo purposes.
18. As an employee, I want a newly vacant spot to remain available if there are no eligible members, so that the application does not assign a pass to an expired or nonexistent member.
19. As a program operator, I want employee, membership, payment-period, and spot-assignment records persisted in MySQL, so that the demo retains state between requests.
20. As a demo user, I want database connection failures to be explained clearly, so that I know when setup or service availability prevents an action.
21. As a program operator, I want sample spot occupancy available in a clean demo database, so that capacity and vacancy flows can be demonstrated without first entering ten holders.
22. As a program owner, I want the demo to avoid presenting simulated payments or email-domain checks as production-grade payment or identity verification, so that the prototype's limitations remain clear.
23. As a member, I want to add a car with a make, model, year, and plate to my waitlist reservation.
24. As a member, I want the ability to change my car's details.
25. As a member, I want the ability to remove a car from my waitlist reservation.
26. As a member, there should only be the option to add up to 2 cars.
27. As a member, I can not enter a plate that has already been registered and will be warned and prevented from doing so if I do.
28. As a member, I want to cancel my reservation and all of my info and cars should be deleted from the waitlist.
29. As a member holding a spot, I want to check the status of my assigned spot, so that I can confirm that I have one.

## Implementation Decisions

- The prototype uses Flask for server-rendered pages, MySQL for persistent records, and PyMySQL for database access.
- The database models employees, ten VIP parking spots, waitlist memberships, cars tied to each employee on the list (max 2) and annual fee records. Memberships have an annual expiry date; only active, unexpired entries are eligible for a draw.
- The annual fee is fixed at $100 USD for the demo. Enrollment and renewal create simulated payment records only; no payment provider or card collection is included.
- The lottery selects an eligible member randomly when the application assigns an open spot. The displayed waitlist position is a join-time reference and has no effect on selection.
- Employees are screened using a configurable work-email domain. The demo does not verify mailbox ownership or provide authenticated employee accounts.
- Anyone can use the demo vacancy action. It is a prototype control, not production authorization.
- Members can add, edit, and remove up to two vehicles for an active reservation or awarded pass. Each vehicle has a model year, make, model, and a globally unique plate of 1-7 characters.
- Vehicle management uses work-email lookup and is not authenticated; it is a demo flow, not production authorization.
- Employees on the waitlist are able to delete their waitlist reservation which deletes their information and car information from the database. If they wish to return they must sign up again from scratch.
- A clean database is seeded with ten spots, eight sample occupied spots, and two open spots.
- Capacity is rendered with HTML/CSS. No chart is generated, so FusionCharts is not required in this release.
- The app is a demo and must not be treated as a production payment or employee access system.
- Members that hold a spot in the demo keep it and don't need to renew. Renewal only applies to waitlist memberships. Check status shows spot holders their assigned spot.
- Check Waitlist position feature is renamed "check waitlist position / spot" Waitlist members see their position and spot holders see their assigned spot.

## Testing Decisions

- Prefer behavior-level tests that exercise the Flask application as an employee or staff user would, and verify persisted outcomes in an isolated MySQL test database.
- Test employee-domain validation, enrollment and duplicate prevention, simulated payment periods, renewal, reference position, vacancy handling, random awards, and the exclusion of expired memberships.
- Keep focused lottery unit tests for the important edge cases: no open spot, no eligible member, and a successful assignment.
- Ensure tests assert externally visible behavior and database state, not the specific SQL statements or private helper implementation.
- Vehicle route tests cover add, edit, remove, field validation, plate-length boundaries, duplicate plates, and the two-vehicle limit while checking persisted MySQL state.
- The current integration tests create unique employee records in the configured MySQL database and clean them up; they do not yet provision a separate test database.

## Out of Scope

- Real payment processing, card storage, refunds, and billing-provider webhooks.
- Organization SSO, verified employee accounts, and production authorization.
- Integrations with HR systems to detect departures or termination events automatically.
- Email receipts, renewal reminders, SMS, or push notifications.
- A FIFO queue, weighted selection, or employee-priority rules; spot allocation is random among eligible members.
- Analytics dashboards or charts.
- Multi-site parking inventories or configuration for a number of spots other than the ten-space DOMO program.
- Production deployment, monitoring, backups, and operational support procedures.

## Further Notes

- The prototype already exists in this repository. This PRD records the intended demo behavior and the next validation seams rather than asserting that production readiness has been completed.
- The default employee email domain is `domo.com` and should be confirmed with DOMO before any broader pilot.
- Python and MySQL were initially unavailable on the host. The application was subsequently built and validated in Docker without installing packages on the host; see the progress log.

## Progress Log

### 2026-12-02 — Demo MVP and repository setup

- Confirmed the demo scope: simulated $100 USD annual waitlist fee, employee self-service, spot/capacity views, informational position lookup, and random allocation when a holder leaves or a pass is reclaimed.
- Implemented the Flask, MySQL, and PyMySQL demo in the `domo-vip-parking` project directory. It includes ten seeded VIP spots (eight sample occupied, two open), enrollment and renewal records, position lookup, random awards, and a public, keyless vacancy action.
- Used an HTML/CSS capacity display rather than generating charts; FusionCharts is therefore not needed for this version.
- Initialized the local Git repository and configured `origin` to the supplied GitHub repository. Added the repository guidance, glossary, and initial architecture decision record.
- Published this PRD as GitHub issue [#1](https://github.com/tylervaldezzz/bit4444aiproject/issues/1) with the `ready-for-agent` label; the label was created because it was not present in the repository.
- At initial PRD publication, GitHub issue details and the label were verified, workspace diagnostics reported no file errors, and Python tests could not run because Python/MySQL were unavailable and the Docker engine was offline. The later containerized test run is recorded below.

### 2026-12-02 — Containerized runtime and verification

- Added a Python 3.12 Flask image and Docker Compose services for the web app and MySQL 8.4, including database health checks and a persistent named database volume.
- Installed Flask and PyMySQL inside the web container only; no Python runtime or packages were installed on the host.
- Started both services successfully. MySQL and Flask reported healthy, the browser rendered the dashboard at `http://127.0.0.1:5000`, and the HTTP check returned 200 with all ten seeded spots (eight occupied, two open).
- Ran the focused lottery unit suite inside the Python container: all three tests passed.
- Route-to-database tests for enrollment, renewal, position lookup, and a vacancy-triggered draw remain future validation work.

### 2026-12-02 — Review commit

- Committed the app, PRD, Docker setup, and repository docs as `645a860` on local branch `feature/domo-vip-parking-prd`, based on `origin/main`.
- The commit has not been pushed. The pre-existing untracked `.github/` directory was left untouched and excluded.

### 2026-12-04 — Vehicle reservation management

- Added persistent vehicle records and member self-service lookup, add, edit, and remove flows for active reservations and awarded passes.
- Enforced a maximum of two vehicles per member and globally unique normalized plates of 1-7 characters; vehicle year, make, and model are validated.
- Added MySQL-backed route tests for vehicle CRUD, field and plate-length validation, duplicate plates, and the per-member limit. The complete containerized test suite passes.
