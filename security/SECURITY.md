# Security & Recoverability Architecture — OrderFlow DevOps Platform

## 1. Shift-Left & CI/CD Security Gates
- **Static Application Security Testing (SAST)**: `bandit` scans `app/` on every push/PR; `flake8` enforces code hygiene.
- **IaC & Kubernetes Misconfiguration Scanning**: `trivy config .` blocks `CRITICAL` and `HIGH` misconfigurations before container build.
- **Container Vulnerability & SBOM Generation**: Trivy scans the built Docker image (`--ignore-unfixed`, failing on `CRITICAL/HIGH`), and Syft generates a CycloneDX SBOM (`orderflow-sbom.cdx.json`) for supply-chain traceability.

## 2. Container & Runtime Hardening
- Multi-stage `Dockerfile` minimizes image surface area and strips build tooling (`wheels` removed).
- Executes as non-root UID/GID `10001:10001` (`appuser`).
- Kubernetes `securityContext` enforces `runAsNonRoot: true`, `allowPrivilegeEscalation: false`, `readOnlyRootFilesystem: true`, and `capabilities.drop: ["ALL"]`.
- Namespace enforces Kubernetes Pod Security Standards (`pod-security.kubernetes.io/enforce: restricted`).

## 3. Cluster Isolation & Secrets
- **Least-Privilege RBAC**: Dedicated `ServiceAccount` (`orderflow-sa`) with read-only `Role` scoped strictly to `devops-capstone`.
- **Zero-Trust NetworkPolicy**: Default deny ingress, permitting traffic solely from the ingress controller (`ingress-nginx`) and Prometheus scraper (`monitoring`).
- **Secrets Management**: KMS envelope encryption at rest for EKS secrets and ECR images; Kubernetes Secret manifests serve as templates for SealedSecrets / External Secrets Operator in production.

## 4. Recoverability & Disaster Recovery (DR)
- **Automated Canary Rollback**: Argo Rollouts `AnalysisTemplate` automatically aborts and reverts traffic to `stable` if 5xx error rate exceeds 2% or p95 latency exceeds 350ms.
- **Blue-Green Instant Switch**: `scripts/blue_green_switch.sh` validates `/readyz` before switching service selector and preserves the previous slot for 1-command rollback.
- **High Availability**: `PodDisruptionBudget` (`minAvailable: 1`) + `HorizontalPodAutoscaler` (`2..6` replicas) + nightly Ansible DR manifest snapshots.
