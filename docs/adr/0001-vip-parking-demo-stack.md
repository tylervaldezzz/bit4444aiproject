# ADR 0001: Use Flask and MySQL for the VIP parking demo

- **Status:** Accepted
- **Date:** 2026-12-02

## Context

The parking program needs a small web application for ten VIP spaces, annual waitlist membership, and random awards when spaces open. The requested implementation stack is Python Flask, MySQL, and PyMySQL. The first release is a demo, not a production payment or identity system.

## Decision

Use Flask for the web application and PyMySQL for MySQL access. Record annual membership periods and simulated fee payments in the database. Select an eligible active member at random when an open spot is assigned. Render capacity with HTML and CSS rather than a chart; use FusionCharts if a later requirement introduces charts.

## Consequences

- The application requires a configured MySQL server.
- No real card details or payment transactions are collected.
- Email-domain checks are not substitutes for employee authentication. The public vacancy control is a demo-only prototype action, not production authorization.
- Production use requires an identity provider, a real payment integration, and reviewed access controls.
