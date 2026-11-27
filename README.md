# FleetOps — live fleet telemetry + GitOps

Starter for a DevOps portfolio. Synthetic data only. FastAPI, Leaflet/vanilla JS, Redis, PostgreSQL, WebSockets, Docker Compose, Kubernetes/Kustomize, GitHub Actions, GHCR, Argo CD, Prometheus metrics. No authentication or public ingress in this starter. Use local port forwarding or SSH tunnel; production security and HA are future work.

## Local

```sh
printf 'POSTGRES_PASSWORD=%s\n' "$(openssl rand -hex 24)" > .env
chmod 600 .env
docker compose up --build -d
docker compose ps
curl http://localhost:8000/healthz
curl http://localhost:8000/readyz
```

Open http://localhost:8000 (simulated map and live data), /docs, /metrics. Simulator publishes live snapshots every three seconds and stores history every 30 seconds with 24-hour retention. `docker compose down` stops it; `docker compose down -v` destroys stored history. Map tiles require an internet connection.

## Local Kubernetes before GitHub

```sh
docker compose down
minikube start --driver=docker --cpus=2 --memory=4096
kubectl config current-context
docker build -t fleetops:dev .
minikube image load fleetops:dev
kubectl create namespace fleetops
kubectl -n fleetops create secret generic fleetops-secrets --from-literal=POSTGRES_PASSWORD="$(openssl rand -hex 24)"
kubectl apply -k k8s
kubectl -n fleetops rollout status deployment/api --timeout=180s
kubectl -n fleetops get pods,svc,pvc
kubectl -n fleetops port-forward svc/api 8000:8000
```

Use fresh GitHub public repository named fleetops. Ensure workflow has permission to publish packages and commit to main (branch protection can block the starter workflow). After first green publish, change the GHCR package visibility to public; public image pulls require no cluster secret. The workflow scans and rejects fixable high/critical findings. Remediate scan failures rather than disabling the gate. Commit SHA tags identify releases. `git pull --ff-only` after CI adds the desired image commit.

## Argo CD

Install in the selected cluster, create the fleetops namespace and secret once if not present. Never commit the secret. For a demo public Git repository with no private data, set your actual GitHub repo URL in the manifest template below, then apply.

```sh
kubectl create namespace argocd
kubectl apply -n argocd --server-side --force-conflicts -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl -n argocd rollout status deployment/argocd-server --timeout=300s
```

Create `argo-app.yaml` **outside** the k8s directory (the included example is `argo-app.example.yaml`). Replace YOUR_GITHUB_USERNAME. `kubectl apply -f argo-app.yaml`. Check `kubectl -n argocd get applications` and `kubectl -n fleetops get pods`. Roll back by reverting the GitOps image commit (keep the previous image in GHCR). Do not delete/recreate the database secret with a different password while preserving its PVC.

## Monitoring (optional, after CI/CD works)

With Helm installed:

```sh
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm upgrade --install prometheus prometheus-community/prometheus -n monitoring --create-namespace -f monitoring/values.yaml
kubectl -n monitoring port-forward svc/prometheus-server 9090:80
```

PromQL examples: `max(fleetops_vehicles)`, `max(fleetops_alerts)`, `sum(rate(fleetops_http_requests_total[5m]))`. The max avoids double-counting the same fleet across API replicas. Add Grafana and connect it to `http://prometheus-server.monitoring.svc.cluster.local`.

## Scope and limitations

Unit tests cover deterministic synthetic telemetry and motion, not end-to-end deployments. Docker, Kubernetes and AWS need to be tested on your machine. App uses no real GPS; no user accounts, public access, TLS, multi-node HA or managed production database. The starter uses a lightweight frontend rather than React. Add a protected HTTPS ingress, auth, React, Terraform, ECR, network policies, HPA, Grafana and logging incrementally. Public GitHub repo and image contain source code only, not `.env` or actual telemetry data. Review all downloaded dependencies and pin actions to verified full commit SHAs before production use.
