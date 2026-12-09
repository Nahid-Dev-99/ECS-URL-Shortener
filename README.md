# SnapLink, A URL Shortener & Click Analytics hosted on AWS ECS 

A production-style, containerized URL shortener with real-time click analytics—built with **Python**, **Go**, **Docker**, **Terraform**, **AWS ECS Fargate**, and **GitHub Actions**.

I built this project to practice designing and automating a cloud-native microservices architecture from scratch: zero-downtime deployments, private networking without NAT Gateways, passwordless CI/CD via OIDC, and strict cost optimization.

---

## How It Works

Instead of putting everything into one app, the system is split into three small services that communicate asynchronously:

| Service | Tech | Port | What it does |
| :--- | :--- | :--- | :--- |
| **API** | Python (FastAPI) | `8080` | Shortens URLs, handles fast redirects, and sends click events to SQS. |
| **Worker** | Go | `8090` | Polls SQS in the background and saves click logs & hourly stats to PostgreSQL. |
| **Dashboard** | Go | `8081` | Serves analytics endpoints (`/summary`, `/top`, `/recent`, `/url/{code}`). |

## SnapLink Architecture 
![SnapLink Architecture](Url-Shortener/images/snaplink-architecture.jpeg)

---

## Tech Stack

- **Containers:** Docker (multi-stage builds for Python & Go) + Amazon ECR
- **Compute:** AWS ECS Fargate (3 services, 1 cluster)
- **Ingress & Security:** Application Load Balancer (ALB) + AWS WAF + Least-Privilege IAM
- **Data & Messaging:** Amazon RDS (PostgreSQL), ElastiCache (Redis), Amazon SQS, AWS Secrets Manager
- **Infrastructure as Code:** Terraform (with S3 remote state)
- **CI/CD:** GitHub Actions using OIDC (no static AWS access keys)

---

## From Code Merge to Live Traffic (Deployment Workflow)

When I merge a change to `main`, it goes live automatically in a few minutes with **zero dropped requests**:

1. **Passwordless Login (OIDC):** Merging to `main` triggers `.github/workflows/deploy.yml`. GitHub Actions requests a short-lived OIDC token and assumes an AWS IAM role scoped strictly to this repo—no long-lived AWS keys stored in GitHub Secrets.
2. **Build & Tag:** A matrix job builds `linux/amd64` multi-stage Docker images for all three services, tags them with the Git commit SHA (plus `latest`), and pushes them to Amazon ECR.
3. **Zero-Downtime Rollout:** ECS updates each service with `100%` minimum healthy / `200%` maximum percent. Fargate spins up the new container first, waits for `/healthz` to pass on the ALB, and only *then* drains and stops the old container.
4. **Automatic Rollback:** Every ECS service has the deployment circuit breaker turned on. If a bad push crashes or fails `/healthz`, ECS automatically rolls back to the previous working task definition and marks the GitHub Actions job as failed.

---

## Why I Chose RDS PostgreSQL Over DynamoDB

The project gave a choice between DynamoDB and RDS PostgreSQL. I chose **Amazon RDS PostgreSQL** (paired with ElastiCache Redis) for two main reasons:

- **One shared database for all 3 services:** The Go Worker and Dashboard are built around relational tables (`urls`, `click_events`, `click_stats_hourly`). Using PostgreSQL lets the Python API, Go Worker, and Go Dashboard all share the same source of truth without needing extra sync pipelines.
- **Built-in analytics queries:** The Dashboard needs time-bucketed hourly stats, joins, and top-URL rankings (`GROUP BY`, `ORDER BY`, `ON CONFLICT DO UPDATE`). Doing that natively in SQL is much simpler and cleaner than maintaining multiple DynamoDB Global Secondary Indexes.

*(Trade-off: RDS doesn't scale horizontally as effortlessly as DynamoDB, so I paired it with ElastiCache Redis to keep read/redirect traffic fast without overloading the database.)*

---

## Key Decisions & Trade-Offs

- **No NAT Gateways (VPC Endpoints instead):** NAT Gateways cost ~$32/month just sitting idle. Instead, I put ECS, RDS, and Redis in private subnets and added an **S3 Gateway Endpoint** (free) plus **Interface VPC Endpoints** (`ecr.api`, `ecr.dkr`, `logs`, `sqs`, `secretsmanager`). Containers stay off the public internet while still pulling images and reading secrets privately.
- **Decoupled Analytics via SQS:** Redirects shouldn't wait on analytics writes. The API drops a click event into SQS and redirects the user immediately; if the Worker ever restarts, messages sit safely in SQS until it's back up.
- **No Hardcoded Secrets:** Terraform generates the database password at apply time (`random_password`), stores the full `DATABASE_URL` in AWS Secrets Manager, and injects it into ECS containers at startup.
- **Built to Tear Down Cleanly:** Because ALB, WAF, and Interface Endpoints charge hourly, I kept Fargate tasks at `0.25 vCPU / 512 MB` and set `skip_final_snapshot = true` on RDS so `terraform destroy` cleans everything up in minutes.

---

## Running It Locally

You can spin up the full local stack (PostgreSQL, Redis, API, Worker, Dashboard) with Docker Compose:

```bash
cd url-shortener
docker compose up --build
