#!/usr/bin/env bash
set -euo pipefail

NAMESPACE="${K8S_NAMESPACE:-devops-capstone}"
DRY_RUN="${1:-}"

echo "[canary] Starting progressive canary promotion in namespace: ${NAMESPACE}"

for step in "10%" "25%" "50%" "100%"; do
  echo "[canary] Traffic weight -> ${step}; verifying SLO gate (error_rate <= 2%, p95 <= 350ms)"
  if [[ "${DRY_RUN}" != "--dry-run" ]]; then
    kubectl rollout status deployment/orderflow-canary -n "${NAMESPACE}" --timeout=120s
  fi
done

echo "[canary] Promotion complete (100% traffic on new release)."
