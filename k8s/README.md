# VANA Kubernetes manifests (future deployment)

These manifests are a starting point for a separate Kubernetes deployment path.
They do not change the existing Docker Compose / VM deployment pipeline.

## Architecture

- `vana-db`: PostgreSQL + PostGIS StatefulSet with a persistent volume claim.
- `vana-masterdb`: Group 1 MasterDB API (`bhiv/vana-masterdb`).
- `vana-auth`: Auth/SANSKAR runtime (`bhiv/vana-auth`).
- `vana-frontend`: Nginx frontend/gateway (`bhiv/vana-frontend`).
- `Ingress`: routes the public hostname to the frontend service.

The MasterDB deployment is intentionally kept at one replica because its image
startup currently performs database initialization/migration work. Review that
startup behavior before increasing replicas or changing rollout strategy.

## Before applying

1. Confirm the cluster has a default StorageClass, or set `storageClassName` in
   `postgres.yaml` to the approved class.
2. Install an Ingress controller. Change `ingressClassName` if the cluster does
   not use `nginx`.
3. Replace `vana.example.com` in `ingress.yaml` and `VANA_CORS_ORIGINS` in
   `configmap.yaml` with the approved public hostname/origin.
4. Provision the TLS Secret `vana-tls` in namespace `vana`, or configure the
   cluster's approved cert-manager flow.
5. Replace `REPLACE_WITH_COMMIT_SHA` in all three application image fields with
   the same commit SHA tag published by the existing GitHub Actions workflow.
   Confirm that the image names match the registry repositories.
6. Create the required secret before applying the application resources.

## Required Kubernetes Secret

Create a secret named `vana-secrets` in namespace `vana` with these keys:

- `POSTGRES_PASSWORD`
- `VANA_DATABASE_URL`

`VANA_DATABASE_URL` must point to the in-cluster database service, for example:

`postgresql://vana:URL_ENCODED_PASSWORD@vana-db:5432/vana_masterdb`

Use URL encoding for special characters in the password (`@` becomes `%40`,
`#` becomes `%23`, `:` becomes `%3A`).

Example (run from a secure terminal; do not commit real credentials):

```bash
kubectl create namespace vana
kubectl -n vana create secret generic vana-secrets \
  --from-literal=POSTGRES_PASSWORD='REPLACE_ME' \
  --from-literal=VANA_DATABASE_URL='postgresql://vana:URL_ENCODED_PASSWORD@vana-db:5432/vana_masterdb'
```

If the application requires admin/role account passwords at runtime, add the
corresponding keys from the production Compose environment to this Secret and
map them explicitly into the relevant container `env` sections after verifying
the exact variable names expected by the code. Do not put credentials in the
ConfigMap or Git repository.

## Validate and apply

```bash
kubectl kustomize k8s
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
# Create vana-secrets as described above.
kubectl apply -k k8s

kubectl -n vana get pods,services,pvc,ingress
kubectl -n vana rollout status statefulset/vana-db
kubectl -n vana rollout status deployment/vana-masterdb
kubectl -n vana rollout status deployment/vana-auth
kubectl -n vana rollout status deployment/vana-frontend
```

For a quick in-cluster frontend check:

```bash
kubectl -n vana port-forward svc/vana-frontend 8080:80
curl -i http://127.0.0.1:8080/
```

## Operational cautions

- This is a future-deployment baseline, not a production approval. Validate
  environment variables, health routes, image startup behavior, ingress, and
  storage against the target cluster before use.
- Back up the database and test restore procedures before production rollout.
- Do not delete the `vana-postgres-data` PVC to troubleshoot pods; it contains
  persistent database data.
- Keep PostgreSQL and MasterDB at one replica unless a reviewed HA/replication
  design is implemented.
- Resource requests/limits are initial conservative values and should be tuned
  from observed usage.
- The Auth probes use TCP checks so they do not depend on an unverified HTTP
  health endpoint. Frontend probes use `/`; adjust if the Nginx image exposes a
  dedicated health endpoint.
- The manifests assume both backend services use the `VANA_DATABASE_URL`
  variable and that the MasterDB `/health` endpoint is available.
- Review whether frontend upstream variables are consumed at container runtime
  by the Nginx template/entrypoint in the built image.
- Do not switch the existing VM Compose pipeline to Kubernetes until cluster,
  registry access, storage, ingress, DNS/TLS, secrets, database migration,
  rollback, and operational ownership are approved.

## Files

- `namespace.yaml`: namespace
- `configmap.yaml`: non-sensitive runtime configuration
- `postgres.yaml`: PostGIS StatefulSet, service, and PVC
- `masterdb.yaml`: Group 1 API deployment and service
- `auth.yaml`: Auth/SANSKAR deployment and service
- `frontend.yaml`: frontend deployment and service
- `ingress.yaml`: public ingress and TLS reference
- `kustomization.yaml`: applies the complete stack
