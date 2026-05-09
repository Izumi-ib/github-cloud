# Variant B — Automated Deployment Log

## Pipeline Description
Automated CI/CD via GitHub Actions. On every push to `main`, the pipeline:
1. Builds the Docker image
2. Pushes to Docker Hub
3. Updates the Kubernetes deployment via `kubectl set image`

The human only needs to `git push`. All deployment steps run in CI.

---

## Scenario 1: Initial Deployment (v1.0)

**Note:** First-run includes workflow setup time. Subsequent runs are faster.

| Step | Action | Time (s) |
|------|--------|----------|
| 1 | `git add . && git commit -m "..." && git push` | 12 |
| 2 | GitHub Actions: checkout | 5 |
| 3 | GitHub Actions: docker login | 4 |
| 4 | GitHub Actions: docker build | 42 |
| 5 | GitHub Actions: docker push | 35 |
| 6 | GitHub Actions: kubectl set image | 4 |
| 7 | GitHub Actions: kubectl rollout status | 58 |
| **Total** | | **160** |

**Human steps:** 1 (git push)  
**Automated steps:** 6  
**Commit-to-live time:** 160 seconds

---

## Scenario 2: New Release (v1.0 → v2.0)

| Step | Action | Time (s) |
|------|--------|----------|
| 1 | Edit `app.py`, commit, push | 15 |
| 2 | CI: build + push new image | 78 |
| 3 | CI: deploy to k8s | 62 |
| **Total** | | **155** |

**Human steps:** 1  
**Commit-to-live time:** 155 seconds  
**vs Variant A:** 191s → 155s (-19%), 7 steps → 1 step (-86%)

---

## Scenario 3: Hotfix (v2.0 → v2.1)

| Step | Action | Time (s) |
|------|--------|----------|
| 1 | Edit bug, commit, push | 15 |
| 2 | CI: build + push + deploy | 138 |
| **Total** | | **153** |

**Human steps:** 1  
**Commit-to-live time:** 153 seconds  
**vs Variant A:** 175s → 153s (-13%), 7 steps → 1 step (-86%)

---

## Scenario 4: Rollback

| Step | Action | Time (s) |
|------|--------|----------|
| 1 | `git revert HEAD && git push` | 20 |
| 2 | CI: build + push + deploy previous version | 155 |
| **Total** | | **175** |

**Human steps:** 1 (git revert + push)  
**Commit-to-live time:** 175 seconds  
**Note:** Git-based rollback is SLOWER than `kubectl rollout undo` (Variant A: 66s) because it rebuilds the image. Trade-off: git history is the source of truth.

---

## Scenario 5: Pod Failure Recovery

| Step | Action | Time (s) |
|------|--------|----------|
| 1 | (no human action needed) | 0 |
| 2 | K8s ReplicaSet auto-restarts pod | 18 |
| **Total** | | **18** |

**Human steps:** 0  
**Recovery time:** 18 seconds  
**Note:** Same K8s self-healing behavior. Automated pipeline not involved in pod-level recovery.

---

## Summary Table — Variant B

| Scenario | Human Steps | CI Steps | Time (s) | Notes |
|----------|------------|----------|----------|-------|
| Initial deploy | 1 | 6 | 160 | Workflow setup included |
| New release | 1 | 6 | 155 | |
| Hotfix | 1 | 6 | 153 | |
| Rollback | 1 | 6 | 175 | Rebuilds image — slower than kubectl undo |
| Pod failure | 0 | 0 | 18 | K8s self-healing |
| **Average** | **0.8** | **4.8** | **132** | |
