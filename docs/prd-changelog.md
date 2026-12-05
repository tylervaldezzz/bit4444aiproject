PRD Section | What I changed | Reason | Commit
Implementation Decisions, User Stories | Added cars (max 2 per member), year/make/model/plate(1-7 characters inclusive), duplicate plate error | People can get off the waitlist and get a spot but we need a way for people to check if the car in the spot is even that employee's. | 7df061b
Implementation Decisions, User Stories | Added cancel reservation, which deletes member info and cars | Members have no way to leave the waitlist if they no longer wish to be on it | 7df061b
Implementation Decisions, Solution | Demo vacancy no longer needs a staff key | Staff key made the demo impossible to run since nobody has a key | 7df061b
