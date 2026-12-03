# Local Kubernetes lab

Use replay for a demo without infrastructure. Use live mode to observe workloads and validate real Kubernetes actions. Commands below assume PowerShell, an active project Python environment and an existing local cluster reachable by `kubectl`.

## Prepare the workload and monitoring

1. Start Docker Desktop or the runtime hosting your local cluster. Check the context before applying manifests. On the original Docker-backed lab, existing node containers were named `desktop-control-plane`, `desktop-worker` and `desktop-worker2`. Use `docker ps -a` to identify your own lab's containers.
2. Install the sample deployments or use compatible lab workloads in `hipster`. The supplied samples are lightweight Python containers emitting example logs. They require a separately applied workload for a CPU or memory experiment.
3. Install or reuse Prometheus with kube-state-metrics and container CPU/memory metrics. The collector looks for pods named after the tracked service and containers named `server` with resource limits.

```powershell
kubectl config current-context
kubectl get nodes
kubectl apply -f k8s_manifests/sample_microservices.yaml
kubectl get deployments,pods -n hipster
```

For a fresh monitoring install, create the namespace and provision a Grafana credential. Retain the generated password in your password manager. If the Secret already exists, use the existing credential.

```powershell
kubectl create namespace monitoring --dry-run=client -o yaml | kubectl apply -f -
$grafanaPassword = python -c "import secrets; print(secrets.token_urlsafe(32))"
kubectl -n monitoring create secret generic kintsugi-grafana-admin --from-literal=admin-user=admin --from-literal="admin-password=$grafanaPassword"
```

Install the monitoring stack using that Secret.

```powershell
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm upgrade --install monitoring prometheus-community/kube-prometheus-stack --namespace monitoring --create-namespace -f k8s_manifests/prom-values.yaml
kubectl get services -n monitoring
```

For an existing release installed with the earlier fixed password, rotate the active Grafana administrator password and set the same credential in `kintsugi-grafana-admin` before upgrading. Changing Helm values alone does not rotate a password stored in an existing Grafana database.

## Run the backend on the host

Forward the Prometheus service in a separate terminal. Adjust the service name if the Helm release has another name.

```powershell
kubectl -n monitoring port-forward svc/monitoring-kube-prometheus-prometheus 9090:9090
```

The backend uses the current kubeconfig on the host. Use credentials scoped to the lab. Generate a fresh token for this session, retain its value privately for the dashboard operator prompt and start the backend.

```powershell
$env:KINTSUGI_MODE = "live"
$env:PROMETHEUS_URL = "http://127.0.0.1:9090"
$env:KINTSUGI_OPERATOR_TOKEN = python -c "import secrets; print(secrets.token_urlsafe(32))"
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

In a second terminal, inspect `Invoke-RestMethod http://127.0.0.1:8000/api/status`. Confirm `live_mode`, `is_k8s_connected` and `prometheus_reachable` are true. Live mode starts in human approval. Keep workloads healthy for the first three consecutive minute buckets per service. A prediction can appear on the following eligible bucket. [Dashboard](http://127.0.0.1:8000/app/)

## Run the agent in Kubernetes

The [deployment](../k8s_manifests/kintsugi_agent.yaml) expects the application image to be accessible to the cluster. Build from the repository Dockerfile and load it into your local cluster or point the deployment at your own accessible image tag. Apply the [namespaced RBAC](../k8s_manifests/rbac.yaml) after creating `hipster`. For an upgrade from the older cluster-wide role, remove the obsolete `kintsugi-remediation-binding` ClusterRoleBinding after confirming the replacement RoleBinding is present.

The agent uses the `kintsugi-sre-agent` service account to read pod logs and make authorized Kubernetes changes. The ten sample deployments write their logs to stdout and inherit the cluster’s service account token mounting policy. The shipped agent image runs as a non-root user. The deployment manifests leave container security settings to the image and cluster policy.

The deployment reads its operator token from key `token` in Secret `kintsugi-operator`. With the token environment variable set in the current shell, use the following on the intended lab context.

```powershell
kubectl apply -f k8s_manifests/rbac.yaml
kubectl -n hipster create secret generic kintsugi-operator --from-literal="token=$env:KINTSUGI_OPERATOR_TOKEN" --dry-run=client -o yaml | kubectl apply -f -
kubectl apply -f k8s_manifests/kintsugi_agent.yaml
kubectl -n hipster rollout status deployment/kintsugi-ai-agent
kubectl -n hipster port-forward svc/kintsugi-ai-service 8000:8000
```

After starting the agent port-forward, open `http://127.0.0.1:8000/app/`. This serves the dashboard, API and telemetry through the same origin. If a reverse proxy returns a browser-origin error, check that FastAPI sees the public host, port and scheme on both HTTP requests and WebSocket upgrades.

Run one active agent during an experiment. The host backend, an in-cluster backend and the benchmark runner each maintain independent in-memory state and cooldowns.

## Interpret runtime states

| Observation | What to check |
| --- | --- |
| Backend responds but cluster is disconnected | Check the selected kubeconfig, API reachability and permission to list deployments in `hipster`. Restart the backend after restoring its startup connection. |
| Prometheus is unreachable | Check the service or port-forward from the backend's network namespace. Inside a pod, use the monitoring service DNS name. |
| Waiting for telemetry | Confirm consecutive minute buckets, CPU and memory limits, matching pod/container names and readable logs. |
| Approval fails or expires | Inspect the latest plan, token, confidence, freshness, cooldown and server-side dry-run result. |
| Patch succeeds but recovery is unverified | Inspect rollout generation, desired/updated/available replicas and fresh post-action samples. |
| Scaling or resource increases are rejected | The live executor requires an increase from the current value within bounds. Disk relocation and traffic shaping are unsupported live. |

To pause the lab, stop the backend and its port-forward in their respective terminals with Ctrl+C. Stop only the node containers or local cluster runtime belonging to this lab. Start a new server session with `KINTSUGI_MODE=replay` for offline use.

[Paired live benchmark](REMEDIATION_BENCHMARK.md) · [Project setup](../README.md)
