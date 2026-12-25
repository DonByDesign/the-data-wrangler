# Running on Kubernetes (free, on your own computer)

Production stays on Render. These manifests run the same hardened container on a local cluster at no cost, and the CI
pipeline deploys them to a throwaway cluster on every push.

You need Docker Desktop with **Kubernetes** switched on (Settings > Kubernetes). Run one line at a time from the repo folder:

```
docker build -t data-wrangler-api:ci .
kubectl apply -f k8s/base/namespace.yaml
kubectl -n data-wrangler create secret generic data-wrangler-secrets --from-env-file=.env
kubectl apply -k k8s/overlays/local
kubectl -n data-wrangler rollout status deployment/data-wrangler-api
kubectl -n data-wrangler port-forward service/data-wrangler-api 8000:80
```

Then open http://127.0.0.1:8000/api/v1/health. `.env` is your copy of `.env.example`; it is never committed.

If Docker Desktop's cluster cannot find the image, it is using the `kind` provisioner: install `kind` and run
`kind load docker-image data-wrangler-api:ci --name <cluster>`, or choose the `kubeadm` provisioner.

Remove everything: `kubectl delete namespace data-wrangler`
