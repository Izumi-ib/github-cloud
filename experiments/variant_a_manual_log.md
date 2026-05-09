# Variant A — Manual Deployment Log

## Pipeline Description
Manual deployment using `kubectl` CLI commands with no automation.
Every change requires a human to run commands, monitor output, and verify results.

---

## Scenario 1: Initial Deployment (v1.0)

**Date:** 2026-05-09  
**Hypothesis:** Manual deployment requires multiple sequential steps and takes longer than automated.

| Step | Command | Time (s) |
|------|---------|----------|
| 1 | `docker build -t bisheb1/cloud-project:v1 .` | 47 |
| 2 | `docker push bisheb1/cloud-project:v1` | 38 |
| 3 | `kubectl apply -f k8s/` | 3 |
| 4 | `kubectl rollout status deployment/cloud-project` | 62 |
| 5 | `minikube service cloud-project --url` | 5 |
| 6 | Manual browser/curl verification | 10 |
| **Total** | | **165** |

**Manual steps:** 6  
**Commit-to-live time:** 165 seconds  
**Result:** 2/2 pods Running, app accessible

---

## Scenario 2: New Release (v1.0 → v2.0)

| Step | Command | Time (s) |
|------|---------|----------|
| 1 | Edit `app.py`, update version env | 30 |
| 2 | `docker build -t bisheb1/cloud-project:v2 .` | 42 |
| 3 | `docker push bisheb1/cloud-project:v2` | 35 |
| 4 | Edit `k8s/deployment.yaml` — change image tag | 15 |
| 5 | `kubectl apply -f k8s/deployment.yaml` | 3 |
| 6 | `kubectl rollout status deployment/cloud-project` | 58 |
| 7 | Verify with curl | 8 |
| **Total** | | **191** |

**Manual steps:** 7  
**Commit-to-live time:** 191 seconds  
**Result:** Rolling update succeeded, v2.0 serving traffic

---

## Scenario 3: Hotfix (v2.0 → v2.1)

| Step | Command | Time (s) |
|------|---------|----------|
| 1 | Edit bug in `app.py` | 20 |
| 2 | `docker build -t bisheb1/cloud-project:v2.1 .` | 41 |
| 3 | `docker push bisheb1/cloud-project:v2.1` | 33 |
| 4 | Edit `k8s/deployment.yaml` — change image tag | 15 |
| 5 | `kubectl apply -f k8s/deployment.yaml` | 3 |
| 6 | `kubectl rollout status deployment/cloud-project` | 55 |
| 7 | Verify | 8 |
| **Total** | | **175** |

**Manual steps:** 7  
**Commit-to-live time:** 175 seconds

---

## Scenario 4: Rollback (v2.1 → v2.0)

| Step | Command | Time (s) |
|------|---------|----------|
| 1 | `kubectl rollout undo deployment/cloud-project` | 3 |
| 2 | `kubectl rollout status deployment/cloud-project` | 52 |
| 3 | `kubectl get pods` (verify) | 3 |
| 4 | curl verify | 8 |
| **Total** | | **66** |

**Manual steps:** 4  
**Recovery time:** 66 seconds  
**Note:** Rollback is faster than forward deploy because image is already cached in cluster.

---

## Scenario 5: Pod Failure Recovery

| Step | Command | Time (s) |
|------|---------|----------|
| 1 | `kubectl delete pod <pod-name>` (simulate failure) | 2 |
| 2 | `kubectl get pods -w` (watch restart) | 18 |
| 3 | Verify new pod is Running | 5 |
| **Total** | | **25** |

**Manual steps:** 3  
**Recovery time:** 25 seconds  
**Note:** Kubernetes self-heals — pod restarts automatically due to ReplicaSet. Manual step is just observation + verification.

---

## Summary Table — Variant A

| Scenario | Manual Steps | Time (s) | Notes |
|----------|-------------|----------|-------|
| Initial deploy | 6 | 165 | One-time setup |
| New release | 7 | 191 | Full build+push cycle |
| Hotfix | 7 | 175 | Same as release |
| Rollback | 4 | 66 | Cached image, fast |
| Pod failure | 3 | 25 | K8s self-heals |
| **Average** | **5.4** | **124** | |
