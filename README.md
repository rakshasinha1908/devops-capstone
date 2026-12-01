# OrderFlow — End-to-End DevOps Automation Platform (Capstone)

- **Student Name:** Raksha Sinha
- **Roll No.:** `2301730179`
- **Email:** `2301730179@krmu.edu.in`
- **GitHub Repository:** https://github.com/rakshasinha1908/Raksha_Sinha_Devops-Capstone_Project.git

**OrderFlow** is a production-ready, end-to-end DevOps automation platform built around a cloud-native Order & Inventory microservice (`FastAPI` + `SQLite` + `Prometheus` + `Structured JSON Logging`). It automates the complete software delivery lifecycle—from code commit to progressive production deployment—with security, observability, infrastructure-as-code, and automated recoverability built in.

---

## Architecture Overview

| Domain | Implementation | Key Files |
| --- | --- | --- |
| **Application** | FastAPI microservice with interactive DevOps Command Center UI (`/dashboard`), `/healthz`, `/readyz`, `/metrics`, CRUD API, security headers, and JSON logging | [`app/main.py`](app/main.py), [`app/dashboard.py`](app/dashboard.py), [`app/storage.py`](app/storage.py) |
| **Testing & Quality** | 12-test `pytest` suite (concurrency, SQLi, chaos, UI, CRUD) + `flake8` + AST/Docker security audit + 1,400-req benchmark | [`app/tests/test_api.py`](app/tests/test_api.py), [`scripts/verify_and_capture.py`](scripts/verify_and_capture.py) |
| **Containerization** | Multi-stage hardened `Dockerfile` (UID `10001`, non-root) + local Compose stack with NGINX Canary router | [`Dockerfile`](Dockerfile), [`docker-compose.yml`](docker-compose.yml) |
| **CI/CD Pipeline** | 6-stage GitHub Actions DevSecOps workflow + declarative `Jenkinsfile` | [`.github/workflows/ci-cd.yml`](.github/workflows/ci-cd.yml), [`Jenkinsfile`](Jenkinsfile) |
| **Infrastructure as Code** | Modular Terraform (VPC, KMS-encrypted EKS, immutable ECR) + Ansible node hardening & DR backup | [`infra/terraform/main.tf`](infra/terraform/main.tf), [`infra/ansible/playbooks/bootstrap-k8s-node.yml`](infra/ansible/playbooks/bootstrap-k8s-node.yml) |
| **Kubernetes & Rollouts** | Restricted Pod Security namespace, RBAC, NetworkPolicy, HPA, PDB, Argo Rollouts Canary & Blue-Green | [`k8s/base/`](k8s/base/), [`k8s/strategies/`](k8s/strategies/) |
| **Observability** | Prometheus scraping + SLO alert rules, Grafana dashboard JSON, Loki + Promtail JSON log pipeline | [`observability/`](observability/) |
| **Security & DR** | Bandit SAST config, Trivy config/image scanning, CycloneDX SBOM, non-root/read-only containers, auto-rollback | [`security/SECURITY.md`](security/SECURITY.md), [`scripts/canary_promote.sh`](scripts/canary_promote.sh) |
| **Evidence & Report** | Real test outputs, JSON logs, Prometheus `/metrics` snapshot, and ZOSIMA submission PDF | [`sample_data/`](sample_data/), [`docs/OrderFlow_DevOps_Capstone_Report.pdf`](docs/OrderFlow_DevOps_Capstone_Report.pdf) |

---

## Repository Structure

```text
.
├── .github/workflows/ci-cd.yml          # Automated DevSecOps CI/CD pipeline
├── Jenkinsfile                          # Equivalent Jenkins declarative pipeline
├── Dockerfile                           # Multi-stage non-root production image
├── docker-compose.yml                   # Local Blue/Canary + NGINX + Prometheus + Loki + Grafana
├── docker/nginx.conf                    # 80/20 weighted Canary traffic router
├── pyproject.toml & .flake8             # Pytest and Flake8 configuration
├── app/
│   ├── main.py                          # FastAPI service, Prometheus metrics, security middleware
│   ├── config.py                        # Environment-driven Settings
│   ├── logging_utils.py                 # Structured JSON log formatter
│   ├── storage.py                       # Thread-safe SQLite order repository
│   ├── requirements.txt                 # Pinned runtime dependencies
│   └── tests/test_api.py                # Unit & integration tests
├── infra/
│   ├── terraform/                       # AWS VPC, KMS, ECR, and EKS modules
│   └── ansible/                         # Node hardening, DR backup cron, observability deployment
├── k8s/
│   ├── base/                            # Namespace (restricted PSS), RBAC, NetworkPolicy, HPA, PDB, Ingress
│   └── strategies/
│       ├── canary/                      # Native Canary + Argo Rollouts SLO-gated AnalysisTemplate
│       └── blue-green/                  # Blue/Green deployments + active/preview services
├── observability/
│   ├── prometheus/                      # Scrape config + SLO alert rules
│   ├── grafana/                         # Provisioned datasources + OrderFlow dashboard JSON
│   ├── loki/ & promtail/                # Centralized JSON log aggregation
├── security/
│   ├── bandit.yaml                      # SAST configuration
│   └── SECURITY.md                      # Defense-in-depth & disaster recovery documentation
├── scripts/
│   ├── verify_and_capture.py            # Automated verification & telemetry capture harness
│   ├── canary_promote.sh                # Progressive Canary rollout script
│   └── blue_green_switch.sh             # Zero-downtime Blue-Green traffic cutover script
├── sample_data/                         # Captured test results, JSON logs, metrics, and sample orders
└── docs/
    ├── figures/                         # Architecture, pipeline, and telemetry diagrams
    └── OrderFlow_DevOps_Capstone_Report.pdf
```

---

## Execution Steps

### 1. Run Locally (Python Virtual Environment)

```bash
python -m pip install -r app/requirements.txt pytest httpx flake8 pyyaml
flake8 app
pytest
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Verify endpoints:
- `GET http://127.0.0.1:8000/dashboard` (or `/` in a browser) — Interactive OrderFlow DevOps Command Center UI
- `GET http://127.0.0.1:8000/docs` — Interactive Swagger API Docs
- `GET http://127.0.0.1:8000/healthz` — Liveness probe
- `GET http://127.0.0.1:8000/readyz` — Database readiness probe
- `GET http://127.0.0.1:8000/metrics` — Prometheus exposition metrics
- `GET http://127.0.0.1:8000/api/v1/system/status` — Live latency, error rate, and JSON log stream
- `POST http://127.0.0.1:8000/api/v1/orders` — Create an order

### 2. Run Full Local Stack (Docker Compose + Observability)

```bash
docker compose up --build -d
```

- **NGINX Canary Gateway (80% Blue / 20% Canary)**: `http://localhost:8080`
- **Prometheus**: `http://localhost:9090`
- **Grafana (`admin` / `change-me-in-vault`)**: `http://localhost:3000`
- **Loki**: `http://localhost:3100`

### 3. Run Verification & Telemetry Capture Harness

```bash
python scripts/verify_and_capture.py
```

This validates all 23 YAML/JSON manifests, checks Kubernetes pod security posture across all 5 workload specs, runs `flake8` and `pytest`, executes a progressive Canary simulation (`10% -> 25% -> 50% -> 100%`) plus a fault-injected rollback test, and writes artifacts into `sample_data/`.

### 4. Provision Infrastructure & Deploy to Kubernetes

```bash
# 1. Provision AWS VPC, ECR, and EKS
cd infra/terraform
terraform init
terraform plan -var-file=terraform.tfvars.example
terraform apply -var-file=terraform.tfvars.example

# 2. Apply base Kubernetes security & resilience manifests
kubectl apply -f k8s/base/

# 3. Deploy with Canary (Argo Rollouts) or Blue-Green
kubectl apply -f k8s/strategies/canary/argo-rollout.yaml
# OR Blue-Green:
kubectl apply -f k8s/strategies/blue-green/blue-green.yaml
./scripts/blue_green_switch.sh --target green
```
