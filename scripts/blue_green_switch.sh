#!/usr/bin/env bash
set -euo pipefail

NAMESPACE="${K8S_NAMESPACE:-devops-capstone}"
TARGET_SLOT="green"
DRY_RUN="false"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target)
      TARGET_SLOT="$2"
      shift 2
      ;;
    --dry-run)
      DRY_RUN="true"
      shift
      ;;
    *)
      echo "Unknown option: $1" >&2
      exit 1
      ;;
  esac
done

echo "[blue-green] Validating target slot '${TARGET_SLOT}' readiness in ${NAMESPACE}"
if [[ "${DRY_RUN}" != "true" ]]; then
  kubectl rollout status "deployment/orderflow-${TARGET_SLOT}" -n "${NAMESPACE}" --timeout=120s
  kubectl patch service orderflow-active -n "${NAMESPACE}" \
    -p "{\"spec\":{\"selector\":{\"app\":\"orderflow-api\",\"slot\":\"${TARGET_SLOT}\"}}}"
fi
echo "[blue-green] Active service switched to slot '${TARGET_SLOT}'."
