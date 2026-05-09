#!/bin/bash
# Local deploy script — Variant B (automated) step 2
# Pulls the latest image tag from Docker Hub and applies it to minikube.
# Run this after GitHub Actions completes the build+push step.
#
# Usage: ./deploy-local.sh [git-sha]
#   If no SHA given, uses 'latest'.

set -euo pipefail

DOCKERHUB_USER="bisheb1"
IMAGE="${DOCKERHUB_USER}/cloud-project"
SHA="${1:-latest}"

echo "==> Deploying ${IMAGE}:${SHA} to minikube..."

# Ensure minikube is running
if ! minikube status | grep -q "Running"; then
  echo "==> Starting minikube..."
  minikube start --driver=docker
fi

# Pull latest image into minikube's docker daemon
echo "==> Pulling image into minikube..."
minikube image pull "${IMAGE}:${SHA}"

# Update deployment
kubectl set image deployment/cloud-project \
  cloud-project="${IMAGE}:${SHA}"

# Wait for rollout
echo "==> Waiting for rollout..."
kubectl rollout status deployment/cloud-project --timeout=120s

echo "==> Deployed successfully."
kubectl get pods -l app=cloud-project
echo ""
echo "==> App URL:"
minikube service cloud-project --url
