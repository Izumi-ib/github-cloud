# Cloud Computing Project — Manual vs Automated Deployment

**Course:** Introduction to Cloud Computing, Vistula University  
**Topic:** Comparative Analysis of Manual vs Automated Deployment Pipelines  
**Stack:** Python · Flask · Docker · Kubernetes (minikube) · GitHub Actions

---

## Project Structure

```
.
├── app.py                          # Flask application (v1/v2)
├── requirements.txt                # Python dependencies
├── Dockerfile                      # Container definition
├── k8s/
│   ├── deployment.yaml             # K8s Deployment (2 replicas)
│   └── service.yaml                # NodePort service (port 30080)
├── .github/
│   └── workflows/
│       └── deploy.yml              # Automated CI/CD pipeline (Variant B)
├── experiments/
│   ├── results.csv                 # Raw measurement data
│   ├── variant_a_manual_log.md     # Variant A step-by-step log
│   └── variant_b_automated_log.md  # Variant B step-by-step log
├── charts/
│   ├── generate_charts.py          # Chart generation script
│   ├── time_comparison.png         # Commit-to-live time chart
│   ├── human_steps.png             # Operational overhead chart
│   ├── recovery_time.png           # Recovery time chart
│   └── radar_chart.png             # Pipeline quality radar
└── presentation/
    └── slides.md                   # 12-slide presentation (Markdown)
```

---

## Prerequisites

```bash
brew install minikube kubectl docker
# Docker Desktop must be running
```

---

## Variant A — Manual Deployment

### One-time setup
```bash
minikube start --driver=docker
```

### Deploy v1
```bash
docker build -t bisheb1/cloud-project:v1 .
docker push bisheb1/cloud-project:v1
kubectl apply -f k8s/
kubectl rollout status deployment/cloud-project
minikube service cloud-project --url
```

### Release v2
```bash
docker build -t bisheb1/cloud-project:v2 .
docker push bisheb1/cloud-project:v2
# Edit k8s/deployment.yaml: image: bisheb1/cloud-project:v2
kubectl apply -f k8s/deployment.yaml
kubectl rollout status deployment/cloud-project
```

### Rollback
```bash
kubectl rollout undo deployment/cloud-project
kubectl rollout status deployment/cloud-project
```

### Simulate pod failure
```bash
kubectl delete pod <pod-name>
kubectl get pods -w   # watch self-healing
```

---

## Variant B — Automated Deployment (GitHub Actions)

### Required GitHub Secrets
Go to `Settings → Secrets and variables → Actions` and add:

| Secret | Value |
|--------|-------|
| `DOCKERHUB_USERNAME` | `bisheb1` |
| `DOCKERHUB_TOKEN` | Docker Hub access token |
| `KUBECONFIG_B64` | `base64 < ~/.kube/config` |

### Deploy
```bash
git add .
git commit -m "release: v2.0"
git push origin main
# GitHub Actions handles build, push, and kubectl deploy automatically
```

### Monitor pipeline
Go to `github.com/Izumi-ib/github-cloud/actions` to watch the workflow run.

---

## Reproduce the Experiments

### Generate charts
```bash
pip3 install matplotlib numpy
python3 charts/generate_charts.py
```

### View results data
```bash
cat experiments/results.csv
```

### Check cluster state
```bash
kubectl get pods,svc,deployments
curl $(minikube service cloud-project --url)/info
```

---

## Key Results

| Metric | Manual | Automated | Change |
|--------|--------|-----------|--------|
| Avg commit-to-live | 124s | 132s | +6% (rollback skews avg) |
| Avg human steps | 5.4 | 0.8 | **-85%** |
| New release time | 191s | 155s | **-19%** |
| Rollback time | 66s | 175s | +165% (trade-off) |
| Pod recovery | 25s | 18s | -28% |

---

## NIST Characteristics

This project demonstrates three NIST cloud computing characteristics:

- **On-Demand Self-Service:** Variant B deploys on push with no human intervention
- **Measured Service:** GitHub Actions logs provide per-step timing and audit trail
- **Resource Pooling:** Kubernetes manages pod placement across the node automatically
