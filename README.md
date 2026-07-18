# Jenkins CI/CD Pipeline for a Two-Tier Flask Application

A containerized two-tier web application built with Flask and MySQL. Docker Compose manages the application and database services, while Jenkins automates testing, image building, deployment, and post-deployment health validation.

> This project currently runs entirely in a local Docker environment and does not require an AWS account.

## Project Overview

The application allows users to submit messages through a Flask web interface and stores them persistently in MySQL.

The project demonstrates:

- Two-tier application architecture
- Docker Compose multi-container orchestration
- Multi-stage Docker builds
- Automated testing with pytest
- Jenkins Pipeline as Code
- Application and database health checks
- Persistent MySQL storage
- Environment-based configuration
- Non-root application container execution
- Post-deployment smoke testing

## Technology Stack

| Category | Technology |
|---|---|
| Application | Python, Flask, Gunicorn |
| Database | MySQL 8.4 |
| Testing | pytest |
| Containers | Docker, Docker Compose |
| CI/CD | Jenkins |
| Source Control | Git and GitHub |

## Architecture

```mermaid
flowchart LR
    Developer[Developer] --> GitHub[GitHub Repository]
    GitHub --> Jenkins[Jenkins Pipeline]
    Jenkins --> Tests[Run Unit Tests]
    Tests --> Build[Build Docker Image]
    Build --> Deploy[Docker Compose Deployment]
    Deploy --> Smoke[Application Smoke Test]

    User[Web Browser] --> Flask[Flask Container]
    Flask --> MySQL[MySQL Container]
    MySQL --> Volume[(Persistent Docker Volume)]
```

## CI/CD Workflow

The `Jenkinsfile` defines these stages:

1. **Checkout** — Retrieves source code from GitHub.
2. **Unit Tests** — Builds the Docker test stage and runs six pytest tests.
3. **Validate Compose** — Validates the Docker Compose configuration.
4. **Build Application** — Builds the production application image.
5. **Deploy** — Starts the Flask and MySQL services.
6. **Smoke Test** — Calls the health endpoint and verifies deployment status.

If the pipeline fails, Jenkins collects container status and recent logs for troubleshooting.

## Repository Structure

```text
two-tier-flask-jenkins-cicd/
├── docs/
│   └── screenshots/
│       ├── flask-application.png
│       ├── health-and-containers.png
│       ├── jenkins-console-success.png
│       └── jenkins-pipeline-success.png
├── templates/
│   └── index.html
├── tests/
│   └── test_app.py
├── .dockerignore
├── .env.example
├── .gitattributes
├── .gitignore
├── app.py
├── compose.yaml
├── Dockerfile
├── Dockerfile.jenkins
├── entrypoint.sh
├── Jenkinsfile
├── requirements-dev.txt
├── requirements.txt
└── README.md
```

## Application Features

- Submit and store messages
- Retrieve stored messages from MySQL
- Preserve data using a named Docker volume
- Validate empty and oversized messages
- Report application and database status through `/health`
- Wait for MySQL before starting Flask
- Run the application with Gunicorn

## Prerequisites

- Git
- Docker Desktop
- Python 3.10 or later for optional local testing
- Jenkins for pipeline execution

## Environment Configuration

Create a local environment file:

```cmd
copy .env.example .env
```

Update the placeholder passwords in `.env`.

The real `.env` file is excluded from Git and must never be committed.

## Run Locally

Build and start both services:

```bash
docker compose up -d --build --wait --wait-timeout 120
```

Check service status:

```bash
docker compose ps
```

Open the application:

```text
http://localhost:5000
```

## Health Check

```bash
curl http://localhost:5000/health
```

Expected response:

```json
{
  "application": "running",
  "database": "connected",
  "status": "healthy"
}
```

## Run Automated Tests

Build the Docker test stage:

```bash
docker build --target test -t two-tier-flask-tests:local .
```

Run the test container:

```bash
docker run --rm two-tier-flask-tests:local
```

Expected result:

```text
6 passed
```

The tests cover:

- Healthy application response
- Unavailable database response
- Empty message validation
- Maximum message length validation
- Successful database insertion
- Displaying stored messages

## Verify Database Persistence

Add a message through the application, then restart the services:

```bash
docker compose down
docker compose up -d --build --wait --wait-timeout 120
```

The saved message remains available because MySQL uses a persistent named volume.

To intentionally remove all database data:

```bash
docker compose down --volumes
```

## Jenkins Credentials

Before running the pipeline, add these Jenkins secret-text credentials:

| Credential ID | Purpose |
|---|---|
| `flask-mysql-password` | MySQL application-user password |
| `flask-mysql-root-password` | MySQL root password |

Jenkins injects these values at runtime. They are not stored in the repository.

## Project Status

- [x] Flask and MySQL application
- [x] Docker Compose orchestration
- [x] Persistent database storage
- [x] Application and database health checks
- [x] Multi-stage Dockerfile
- [x] Six automated pytest tests
- [x] Jenkins pipeline definition
- [x] Execute and verify the pipeline in local Jenkins
- [x] Configure Jenkins with the GitHub repository
- [x] Add final screenshots

## Security Practices

- Secrets are stored outside source control.
- MySQL is not published to the host network.
- The application container runs as a non-root user.
- Gunicorn serves production traffic.
- User input is validated.
- SQL values use parameterized queries.
- Jenkins credentials are injected at runtime.
- Health checks verify service availability.

## Future Improvements

- Add static analysis and dependency scanning
- Add Docker image vulnerability scanning
- Publish versioned images to a container registry
- Add a reverse proxy and HTTPS
- Deploy to a remote Linux server
- Add automated rollback support
- Add Prometheus application metrics

## Screenshots

### Successful Jenkins CI/CD Pipeline

![Successful Jenkins pipeline](docs/screenshots/jenkins-pipeline-success.png)

The Jenkins pipeline successfully completed source-code checkout, unit testing, Docker Compose validation, production image building, deployment, smoke testing, and post-build cleanup.

### Jenkins Console Output

![Jenkins console success](docs/screenshots/jenkins-console-success.png)

The console output confirms that the complete CI/CD pipeline finished successfully.

### Deployed Flask Application

![Two-tier Flask application](docs/screenshots/flask-application.png)

The Flask application is running on port 5000 and stores submitted messages persistently in the MySQL database.

### Application Health and Containers

![Application health and containers](docs/screenshots/health-and-containers.png)

The `/health` endpoint confirms that the application is running and connected to MySQL. Both deployed containers report a healthy status.
