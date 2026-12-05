# DOMO VIP Parking

A Flask and MySQL application for the DOMO ten-space VIP parking waitlist and
lottery demo.

## Run with Docker

Docker Desktop and Docker Compose are required.

```powershell
Set-Location app
docker compose up --build -d
```

Open <http://127.0.0.1:5000>. The database is initialized with ten seeded
spots (eight sample occupied and two open). Stop the services with:

```powershell
docker compose down
```

To run the test suite in the application container:

```powershell
docker compose run --rm --no-deps web python -m unittest discover -s /tests
```

This is a demo, not an employee authentication or payment system. No card or
payment provider is used.