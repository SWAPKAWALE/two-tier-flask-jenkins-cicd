\# Jenkins CI/CD Pipeline for a Two-Tier Flask Application



A containerized two-tier web application built with Flask and MySQL. The project uses Docker Compose for local orchestration and Jenkins Pipeline as Code for automated testing, image building, deployment, and post-deployment health validation.



> This project currently runs entirely on a local Docker environment and does not require an AWS account.



\## Project Overview



The application allows users to submit messages through a Flask web interface. Messages are stored persistently in a MySQL database.



The repository demonstrates:



\* A two-tier application architecture

\* Multi-container orchestration with Docker Compose

\* A multi-stage Docker build

\* Automated Python unit testing with pytest

\* Jenkins Pipeline as Code

\* Container and database health checks

\* Persistent MySQL storage

\* Environment-based configuration

\* Non-root application container execution

\* Post-deployment smoke testing



\## Technology Stack



| Category       | Technology              |

| -------------- | ----------------------- |

| Application    | Python, Flask, Gunicorn |

| Database       | MySQL 8.4               |

| Testing        | pytest                  |

| Containers     | Docker, Docker Compose  |

| CI/CD          | Jenkins                 |

| Source Control | Git and GitHub          |



\## Architecture



```mermaid

flowchart LR

&#x20;   Developer\[Developer] --> GitHub\[GitHub Repository]

&#x20;   GitHub --> Jenkins\[Jenkins Pipeline]



&#x20;   Jenkins --> Tests\[Run Unit Tests]

&#x20;   Tests --> Build\[Build Docker Image]

&#x20;   Build --> Deploy\[Docker Compose Deployment]

&#x20;   Deploy --> Smoke\[Application Smoke Test]



&#x20;   User\[Web Browser] --> Flask\[Flask Container]

&#x20;   Flask --> MySQL\[MySQL Container]

&#x20;   MySQL --> Volume\[(Persistent Docker Volume)]

```



\## CI/CD Workflow



The included `Jenkinsfile` defines the following stages:



1\. \*\*Checkout\*\* – Retrieves the source code from Git.

2\. \*\*Unit Tests\*\* – Builds the Docker test stage and runs six pytest tests.

3\. \*\*Validate Compose\*\* – Validates the Docker Compose configuration.

4\. \*\*Build Application\*\* – Builds the production application image.

5\. \*\*Deploy\*\* – Starts the Flask and MySQL services.

6\. \*\*Smoke Test\*\* – Calls the application health endpoint and verifies deployment status.



If the pipeline fails, Jenkins collects the container status and recent logs for troubleshooting.



\## Repository Structure



```text

two-tier-flask-jenkins-cicd/

├── templates/

│   └── index.html

├── tests/

│   └── test\_app.py

├── .dockerignore

├── .env.example

├── .gitattributes

├── .gitignore

├── app.py

├── compose.yaml

├── Dockerfile

├── entrypoint.sh

├── Jenkinsfile

├── requirements-dev.txt

├── requirements.txt

└── README.md

```



\## Application Features



\* Submit and store messages

\* Retrieve stored messages from MySQL

\* Preserve database data using a named Docker volume

\* Validate empty and oversized messages

\* Report application and database status through `/health`

\* Wait for MySQL before starting the Flask application

\* Run Flask with Gunicorn instead of the development server



\## Prerequisites



Install the following software:



\* Git

\* Docker Desktop

\* Python 3.10 or later for optional local testing

\* Jenkins for pipeline execution



\## Environment Configuration



Create a local environment file from the example:



\### Windows Command Prompt



```cmd

copy .env.example .env

```



\### PowerShell



```powershell

Copy-Item .env.example .env

```



Update the placeholder passwords inside `.env`.



The real `.env` file is excluded from Git and must never be committed.



\## Run the Application Locally



Build and start both containers:



```bash

docker compose up -d --build --wait --wait-timeout 120

```



Check their status:



```bash

docker compose ps

```



Open the application:



```text

http://localhost:5000

```



\## Health Check



Test the application and database connection:



```bash

curl http://localhost:5000/health

```



Expected response:



```json

{

&#x20; "application": "running",

&#x20; "database": "connected",

&#x20; "status": "healthy"

}

```



\## Run Automated Tests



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



\* Healthy application response

\* Unavailable database response

\* Empty message validation

\* Maximum message length validation

\* Successful database insert

\* Displaying stored messages



\## Verify Database Persistence



Add a message through the application and restart the services:



```bash

docker compose down

docker compose up -d --build --wait --wait-timeout 120

```



The saved message should remain available because MySQL uses a persistent named volume.



To intentionally remove all stored database data:



```bash

docker compose down --volumes

```



\## Jenkins Credentials



Before executing the pipeline, add two Jenkins secret-text credentials:



| Credential ID               | Purpose                         |

| --------------------------- | ------------------------------- |

| `flask-mysql-password`      | MySQL application-user password |

| `flask-mysql-root-password` | MySQL root password             |



Passwords are injected into the pipeline at runtime and are not stored in the repository.



\## Project Status



\* \[x] Flask and MySQL application

\* \[x] Docker Compose orchestration

\* \[x] Persistent database storage

\* \[x] Application and database health checks

\* \[x] Multi-stage Dockerfile

\* \[x] Six automated pytest tests

\* \[x] Jenkins pipeline definition

\* \[ ] Execute and verify the pipeline in local Jenkins

\* \[ ] Configure GitHub integration

\* \[ ] Add final Jenkins and application screenshots



\## Screenshots



Final screenshots will be added after the Jenkins pipeline has been executed successfully.



Planned evidence:



1\. Running Flask application

2\. Stored message after container restart

3\. Healthy Docker containers

4\. Successful Jenkins stage view

5\. Jenkins unit-test output

6\. Deployment health-check output



\## Security Practices



\* Secrets are stored outside source control.

\* MySQL is not published to the host network.

\* The application container runs as a non-root user.

\* Production traffic is served through Gunicorn.

\* Input is validated before database insertion.

\* SQL values are passed using parameterized queries.

\* Jenkins credentials are injected at runtime.

\* Container health checks verify service availability.



\## Future Improvements



\* Add static code analysis and dependency scanning

\* Add Docker image vulnerability scanning

\* Publish versioned images to a container registry

\* Add a reverse proxy and HTTPS

\* Deploy to a remote Linux server

\* Add automated rollback support

\* Add Prometheus application metrics



