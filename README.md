# Kubernetes Delivery Platform

An end-to-end project that takes a small web app from code to a running, monitored release on Kubernetes. A Git push triggers a Jenkins pipeline that tests, builds, and deploys the app with Helm. Terraform creates the local Kubernetes cluster, Ansible checks the cluster is ready before delivery, Gateway API splits traffic between two versions (an 80/20 canary release), and Prometheus and Grafana monitor everything.

The app being delivered is **Kubee**, my animated resume site. I built this platform to put hands-on, end-to-end practice behind the tools I learned on my own (Terraform, Jenkins, Helm, Ansible), alongside my professional Kubernetes operations experience.

> **Status:** in progress. See the [phase checklist](#project-status) below.

## Architecture

```mermaid
flowchart LR
    Dev["Developer"] --> Git["GitHub repo"]
    Git --> Jenkins["Jenkins pipeline"]
    Jenkins -->|"push image"| Hub["Docker Hub"]
    Jenkins -->|"helm deploy"| Cluster
    Hub -->|"pull image"| Cluster
    TF["Terraform"] --> Cluster
    ANS["Ansible readiness checks"] --> Cluster
    MON["Prometheus and Grafana"] --> Cluster
    subgraph Cluster["Local kind cluster"]
        GW["Gateway API"] -->|"80%"| V1["Kubee v1"]
        GW -->|"20%"| V2["Kubee v2"]
    end
```

## Tech stack

| Area | Tools |
|---|---|
| Application | Python, Flask, pytest |
| Containers | Docker, Docker Hub |
| Orchestration | Kubernetes (kind), Helm |
| Infrastructure as code | Terraform |
| CI/CD | Jenkins |
| Traffic management | Gateway API (80/20 canary) |
| Readiness checks | Ansible |
| Monitoring | Prometheus, Grafana |

## Repository structure

```
.
├── app/            # Flask app, static site, tests, Dockerfile
├── manifests/      # Raw Kubernetes manifests (Phase 1)
├── helm/           # Helm chart for the app
├── argocd/         # Argo CD Application (GitOps, auto-sync + self-heal)
├── jenkins/        # Jenkinsfile (test, build, load, Helm deploy, verify) and Jenkins image
├── terraform/      # Planned: Terraform for the local cluster and installs
├── ansible/        # Planned: readiness check playbook
└── monitoring/     # Planned: Prometheus and Grafana configuration
```

## Project status

- [x] **Phase 1:** App, Docker image, local cluster with kind
- [x] **Phase 2:** Helm chart (install, upgrade, rollback) and a Jenkins pipeline: test, build, load into kind, Helm deploy, verify rollout
- [x] **GitOps:** Argo CD Application with automated sync and self-heal (a manual scale to 5 replicas was reverted; a Git change from 2 to 3 replicas rolled out automatically)
- [ ] **Phase 3:** Terraform creates the local cluster and installs components
- [ ] **Phase 4:** Pipeline deploys to the cluster, Gateway API 80/20 canary, Ansible readiness checks
- [ ] **Phase 5:** Prometheus, Grafana dashboard, and an alert
- [ ] **Phase 6:** Documentation, demo recording, final cleanup

## Prerequisites

- Docker Desktop, kubectl, kind, Git, Python 3
- Later phases: Terraform, Helm, Ansible

## Quick start (Phase 1: run locally)

**Run the app:**

```bash
cd app
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

In another terminal:

```bash
curl localhost:8080/health
curl localhost:8080/version
```

Then open http://localhost:8080 in a browser.

**Run the tests:**

```bash
cd app
pytest
```

**Build and run the container:**

```bash
cd app
docker build -t delivery-app:v1 .
docker run -p 8080:8080 delivery-app:v1
```

**Deploy to a local kind cluster:**

```bash
kind create cluster --name dev
kind load docker-image delivery-app:v1 --name dev
kubectl apply -f manifests/deployment.yaml
kubectl port-forward svc/delivery-app 8080:80
```

## Phase 2: Helm and Jenkins

```bash
# Install, upgrade, and roll back with Helm
helm upgrade --install delivery-app helm/delivery-app --set image.tag=v1
helm history delivery-app
helm rollback delivery-app 1
```

The pipeline in `jenkins/Jenkinsfile` runs the tests, builds the image tagged with the Jenkins build number, loads it into kind, deploys it with Helm, and waits for the rollout to finish.

## GitOps with Argo CD

```bash
kubectl apply -f argocd/application.yaml
```

Argo CD watches `helm/delivery-app` on the `main` branch. With `selfHeal: true`, any manual change in the cluster is reverted to what Git says.

## Later phases

Instructions for Terraform, the canary release, Ansible checks, and monitoring will be added here as each phase is completed.

## Where this ran

Everything runs locally on a kind cluster on a MacBook Air (M1). No cloud resources are used, so there is no cloud cost. _Update this section if that changes._

## Screenshots

_Add: Jenkins pipeline run, 80/20 traffic split output, Ansible readiness check result, Grafana dashboard, and the alert firing._

## What I learned

_Add 3 to 5 real lessons, including at least one thing that broke and how you fixed it._

## Author

Sravani Ella | Cloud Engineer | [LinkedIn](https://www.linkedin.com/in/sravani-ella) | [GitHub](https://github.com/Sravani205)
