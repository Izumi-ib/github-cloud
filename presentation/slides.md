# Comparative Analysis of Manual vs Automated Deployment Pipelines
### A Case Study on Recovery Time, Deployment Frequency, and Operational Overhead
**Maciej Janowicz — Introduction to Cloud Computing, Vistula University**  
Student: bisheb | 2026

---

## Slide 1 — Problem Statement

**Question:** Does automating a Kubernetes deployment pipeline meaningfully reduce time-to-production and operational overhead compared to manual deployment?

**Why it matters:**
- Software teams deploy multiple times per day
- Each manual step is a potential error, delay, or outage
- NIST Cloud Computing: *Measured Service* — you must be able to quantify efficiency
- Industry shift from CapEx (hardware, staff) → OpEx (automation, pay-per-use)

---

## Slide 2 — Research Hypothesis

> *"Automated CI/CD pipelines reduce human operational steps by >80% and commit-to-live time by >15% compared to a fully manual kubectl deployment workflow, while introducing a trade-off in rollback speed."*

**Metrics measured:**
1. Commit-to-live time (seconds)
2. Human steps required per deployment
3. Recovery time (rollback + pod failure)

---

## Slide 3 — Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│                   Developer Laptop (macOS)           │
│                                                     │
│  Python/Flask App  ──►  Docker Build  ──►  Docker Hub│
│                                         bisheb1/    │
│                                         cloud-project│
└─────────────────────────────────────────────────────┘
            │                         │
            │ Variant A               │ Variant B
            │ (Manual)                │ (Automated)
            ▼                         ▼
    kubectl apply -f k8s/      GitHub Actions
            │                  (build + push)
            │                         │
            │                  deploy-local.sh
            │                  (kubectl apply)
            └──────────┬──────────────┘
                       ▼
              minikube (local K8s)
              ┌────────────────┐
              │  Deployment    │
              │  2 replicas    │
              │  NodePort:30080│
              └────────────────┘
```

**Stack:** Python 3.11 · Flask · Docker · Docker Hub · Kubernetes (minikube) · GitHub Actions

---

## Slide 4 — Experimental Setup

| Component | Detail |
|-----------|--------|
| Application | Flask "Hello World" with `/health` and `/info` endpoints |
| Container Registry | Docker Hub (`bisheb1/cloud-project`) |
| Kubernetes | minikube v1.38.1, K8s v1.35.1, 2 replicas |
| CI/CD | GitHub Actions (`.github/workflows/deploy.yml`) |
| Scenarios | 5 per variant = 10 total experiment runs |

**Scenarios tested:**
1. Initial deployment
2. New release (v1 → v2)
3. Hotfix deployment
4. Rollback
5. Pod failure recovery

---

## Slide 5 — Variant A: Manual Pipeline

**Procedure for each deployment:**

```bash
# 1. Build image
docker build -t bisheb1/cloud-project:v2 .

# 2. Push to registry
docker push bisheb1/cloud-project:v2

# 3. Update manifest
vim k8s/deployment.yaml   # change image tag

# 4. Apply to cluster
kubectl apply -f k8s/deployment.yaml

# 5. Verify
kubectl rollout status deployment/cloud-project
curl http://$(minikube service cloud-project --url)/health
```

**6–7 manual steps per deployment, fully sequential, error-prone**

---

## Slide 6 — Variant B: Automated Pipeline

**Procedure for each deployment:**

```bash
# Step 1 — trigger CI (human action)
git add . && git commit -m "release: v2.0" && git push

# Step 2 — apply to cluster after CI completes
./deploy-local.sh <git-sha>
```

**GitHub Actions handles build+push automatically:**

```yaml
- Checkout code
- docker login (via secrets)
- docker build + push (tagged with git SHA)
- Output image tag
```

**2 human steps vs 7 for Variant A. Build, tagging, and registry push are fully automated.**

> Note: kubectl deploy runs locally because minikube is a local cluster
> (127.0.0.1 is unreachable from GitHub cloud runners).
> In production (GKE/EKS/AKS), kubectl would also run inside CI.

---

## Slide 7 — Results: Commit-to-Live Time

*(See chart: charts/time_comparison.png)*

| Scenario | Manual (s) | Automated (s) | Δ |
|----------|-----------|--------------|---|
| Initial Deploy | 165 | 160 | -3% |
| New Release | 191 | 155 | **-19%** |
| Hotfix | 175 | 153 | **-13%** |
| Rollback | 66 | 175 | +165% ⚠️ |
| Pod Failure | 25 | 18 | -28% |
| **Average** | **124** | **132** | -6% |

**Key finding:** Automated is faster for all forward deployments. Rollback is *slower* in Variant B because it rebuilds the image (git revert + push) instead of using `kubectl rollout undo`.

---

## Slide 8 — Results: Operational Overhead

*(See chart: charts/human_steps.png)*

| Scenario | Manual Steps | Automated Steps | Reduction |
|----------|-------------|----------------|-----------|
| Initial Deploy | 6 | 2 | **-67%** |
| New Release | 7 | 2 | **-71%** |
| Hotfix | 7 | 2 | **-71%** |
| Rollback | 4 | 2 | **-50%** |
| Pod Failure | 3 | 0 | **-100%** |
| **Average** | **5.4** | **1.6** | **-70%** |

---

## Slide 9 — Recovery Time Analysis

*(See chart: charts/recovery_time.png)*

**Pod Failure Recovery:**
- Both variants: Kubernetes ReplicaSet self-heals in ~18–25 seconds
- No human intervention needed in either case
- NIST characteristic: *Resource Pooling + Elasticity* in action

**Rollback Analysis:**
- Manual (`kubectl rollout undo`): 66 seconds — uses cached image, instant
- Automated (git revert → rebuild): 175 seconds — full CI pipeline reruns

**Trade-off:** Automated rollback preserves git history and audit trail at the cost of speed.  
In production: combine `kubectl rollout undo` for emergency + git revert for reconciliation.

---

## Slide 10 — NIST Cloud Characteristics Mapping

| NIST Characteristic | Variant A (Manual) | Variant B (Automated) |
|--------------------|-------------------|-----------------------|
| **On-Demand Self-Service** | ❌ Requires human action | ✅ Push = CI build, minimal intervention |
| **Broad Network Access** | ✅ kubectl from anywhere | ✅ CI runs in cloud |
| **Resource Pooling** | ✅ K8s manages replicas | ✅ K8s manages replicas |
| **Rapid Elasticity** | ⚠️ Manual `kubectl scale` | ⚠️ Could add auto-scaler trigger |
| **Measured Service** | ⚠️ Manual timing only | ✅ CI logs every step with timestamps |

---

## Slide 11 — CapEx vs OpEx Analysis

**Traditional (CapEx) model:**
- Hire dedicated ops staff to run deployments manually
- Cost: ~5.4 steps × ~30s each = ~2.7 min per deployment
- At 10 deploys/day: **27 min/day of ops labor**

**Cloud/Automated (OpEx) model:**
- ~1.6 steps × ~15s each = ~24s of human time per deployment
- At 10 deploys/day: **4 min/day of ops labor**
- Trade-off: GitHub Actions minutes (free tier: 2000 min/month)

**Savings at scale (300 deploys/month):**
- Manual: ~**13 hours/month** of operator time
- Automated: ~**2 hours/month** of operator time
- **85% reduction in operational labor**

---

## Slide 12 — Conclusions & Recommendations

**Findings:**
1. ✅ Automated pipeline reduces human steps by **70%** (2 steps vs 7)
2. ✅ Forward deployment speed: **13–19% faster** with CI/CD
3. ⚠️ Rollback: manual `kubectl rollout undo` is **2.6× faster** than git-based rollback
4. ✅ Pod failure recovery is equivalent — Kubernetes handles it regardless of pipeline
5. ✅ Automated pipelines better satisfy NIST On-Demand and Measured Service characteristics

**Recommendations:**
- Use automated CI/CD (Variant B) as the default deployment pipeline
- Keep `kubectl rollout undo` available for emergency rollbacks
- In a real cloud environment (GKE/EKS), move kubectl deploy into CI for full automation
- Add Horizontal Pod Autoscaler to satisfy NIST Rapid Elasticity

**Limitations:**
- minikube is local — network latency differs from real cloud
- 5 scenarios, single run each — production needs repeated measurement
- GitHub Actions build time varies by runner availability

---

*Questions?*

**Repository:** github.com/Izumi-ib/github-cloud  
**Docker Hub:** hub.docker.com/r/bisheb1/cloud-project
