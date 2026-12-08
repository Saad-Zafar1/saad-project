# Backend manual

FastAPI serves the frontend and JSON API on port 8080. After starting Compose, open `/docs` for interactive OpenAPI or `/openapi.json` for the schema. The app opens a PostgreSQL connection for each request that needs one. Configuration uses `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `STUDENT_PASSWORD`, `ADMIN_PASSWORD`, `COOKIE_SECURE`, and `CORE_SOCKET`.

`main.py` contains HTTP routes and the booking transaction. `store.py` initializes and queries the database. `core_client.py` frames daemon requests and applies a timeout. `security.py` hashes passwords with PBKDF2 and session tokens with SHA-256. Use the [Sprint 2 manual](../docs/sprint-2/README.md) for request examples and transaction details.
