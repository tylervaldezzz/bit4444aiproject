# DOMO VIP Parking

A Flask application for a ten-space VIP parking program. It uses MySQL through
PyMySQL, records an annual waitlist fee as a simulated payment, and randomly
assigns an open spot to an active member.

## Run with Docker

Docker Desktop and Docker Compose are required. Python and application packages
are installed only inside the container; nothing needs to be installed on the
host.

From this directory, start the Flask and MySQL services:

```powershell
docker compose up --build -d
```

Open <http://127.0.0.1:5000>. To follow startup or application logs:

```powershell
docker compose logs -f web db
```

The app container waits for MySQL to become healthy, initializes the schema,
and seeds ten spots on an empty database (eight sample occupied, two open).
The database is stored in the `parking_mysql_data` Docker volume.

To stop the services while keeping database data:

```powershell
docker compose down
```

To run the focused lottery tests inside the built Python image:

```powershell
docker compose run --rm --no-deps web python -m unittest discover -s tests
```

The test suite uses unique test employee records in the configured MySQL
database and removes those records when the tests finish.

## Demo configuration

Compose defaults are suitable for a local demo. Override them through
environment variables before starting the services:

```powershell
$env:DB_PASSWORD = "choose-a-local-database-password"
$env:MYSQL_ROOT_PASSWORD = "choose-a-local-root-password"
$env:DOMO_EMAIL_DOMAIN = "domo.com"
$env:DOMO_STAFF_KEY = "choose-a-local-staff-key"
docker compose up --build -d
```

The defaults are not for production. The application allows only the configured
email domain (default `domo.com`) and protects the demo vacancy control with
`DOMO_STAFF_KEY`. Compose uses `demo-staff-key` unless you override it; enter
that value in the dashboard's demo staff action.

## Demo behavior

- Joining and renewing records a **simulated $100 USD annual fee**. No card or
  payment provider is involved.
- Members can add, edit, and remove up to two vehicles on an active reservation
  or awarded pass. Each vehicle requires a year, make, model, and a globally
  unique plate of 1–7 characters.
- Members can cancel a reservation to delete the employee record, waitlist and
  payment records, and associated vehicles. Awarded passes are released back to
  the available pool, and returning members must enroll again from scratch.
- Vehicle management uses a DOMO email lookup, like the rest of this demo. It
  does not verify account ownership and is not production authorization.
- New members are picked at random for open spots. When an occupied spot is
  vacated through the demo staff control, one eligible waitlist member is drawn
  automatically.
- The capacity display is built with HTML/CSS and does not generate charts.

This is a demo, not an employee authentication or payment system. Before
production use, add organization SSO, authorization, a real payment provider,
email renewal notices, and deployment secrets/configuration.
