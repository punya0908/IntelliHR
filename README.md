# IntelliHR - Enterprise HR Analytics Platform

IntelliHR is a production-grade HR Analytics platform designed to predict employee attrition using machine learning. The codebase is organized as a **Modular Monolith** and conforms to the principles of **Clean Architecture**.

This repository contains the foundation and infrastructure (Phase 1) files.

---

## Folder Structure

The project has been structured to maintain strict separation of concerns, facilitating future migration of modules to independent microservices:

```text
IntelliHR/
├── backend/
│   ├── alembic/                         # Database schema migrations
│   ├── app/
│   │   ├── core/                        # System-wide concerns (logging, error handlers)
│   │   │   ├── exceptions.py            # Global exceptions & standardized JSON payloads
│   │   │   ├── logging.py               # Structured JSON & console logger config
│   │   │   └── security.py              # JWT token logic (placeholder)
│   │   ├── modules/                     # Modules (implemented in future phases)
│   │   ├── config.py                    # Environment settings loader
│   │   ├── database.py                  # SQLAlchemy engine, session maker, base models
│   │   └── main.py                      # FastAPI entrypoint, lifespan triggers, and healthcheck
│   ├── Dockerfile                       # Multi-stage, slim python container
│   ├── alembic.ini                      # Database migration configuration
│   └── requirements.txt                 # Core backend requirements
├── frontend/
│   ├── src/
│   │   ├── components/                  # Shared UI components
│   │   ├── features/                    # Modular feature directories
│   │   ├── services/                    # Api clients (Axios base configuration)
│   │   │   └── api-client.ts
│   │   ├── App.tsx                      # Landing page with visual health monitors
│   │   ├── main.tsx                     # React DOM mount entrypoint
│   │   └── index.css                    # Tailwind CSS base and glassmorphic variables
│   ├── Dockerfile                       # Development container configuration
│   ├── tailwind.config.js               # Tailwind styling configuration
│   └── vite.config.ts                   # Vite configuration (Docker watch ready)
├── .env                                 # Global environment variables
├── docker-compose.yml                   # Docker composition (DB, Backend, Frontend)
└── README.md                            # Documentation entrypoint
```

---

## Key Infrastructure Implementations (Phase 1)

1. **Dockerized Environment**: The entire environment is configured to run out of the box using Docker Compose. Hot reloading is fully active for both backend and frontend.
2. **Clean SQLAlchemy 2.0 Database Core**: Set up connection pooling (`pool_size=20`, `max_overflow=10`) and dynamic settings parsing to automatically configure links.
3. **Robust Base Models**: Implemented `TimeStampedUUIDModel` abstract base class to automate UUID keys and `created_at`/`updated_at` triggers for future model classes.
4. **Structured & JSON Logging**: Standardizes application logs into formatted string outputs for local development and structured JSON strings for production clouds.
5. **Standardized Exception Handler**: Intercepts Pydantic validation errors and domain errors, formatting them into consistent HTTP payloads.
6. **Glassmorphic React Portal**: Implements a dark mode UI built on Tailwind CSS. Interfacing with backend routes, it prints visual connection statuses for both backend API and database handshake tests.

---

## Quick Start Guide

### Prerequisites
Make sure you have [Docker](https://www.docker.com/) and [Docker Compose](https://docs.docker.com/compose/) installed on your machine.

### Running the Application

1. **Verify Environment Variables**:
   Confirm that the root `.env` exists (one has been pre-generated for you). You can edit credentials if needed.

2. **Launch Services**:
   Spin up all containers (Postgres, FastAPI, and Vite React) in build mode:
   ```bash
   docker compose up --build
   ```
   *(Add `-d` to run in detached background mode)*

3. **Database Migrations**:
   Run database schema migrations inside the backend container container loop:
   ```bash
   docker compose exec backend alembic upgrade head
   ```

### Verifying Connection Endpoints

* **React Frontend**: Access the premium analytics dashboard portal at `http://localhost:5173`.
* **FastAPI Backend Root**: Check backend version and uptime metadata at `http://localhost:8000/api/v1`.
* **Health Check & Handshake Diagnostic**: Evaluate backend connectivity and PostgreSQL status directly at `http://localhost:8000/api/v1/health`.
