# 🏗️ Tomokun Deployment Guide

## Quick Start

### Prerequisites

- Kubernetes cluster (v1.25+)
- kubectl configured for your cluster
- Helm 3 (optional)

### Basic Deployment

1. **Deploy the backend**:

```bash
kubectl apply -f kubernetes/backend-deployment.yaml
kubectl apply -f kubernetes/backend-service.yaml
```

2. **Deploy the frontend**:

```bash
kubectl apply -f kubernetes/frontend-deployment.yaml
kubectl apply -f kubernetes/frontend-service.yaml
```

3. **Expose the services**:

```bash
kubectl port-forward svc/frontend 8080:80
kubectl port-forward svc/backend 8001:8000
```

## Configuration

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `AI_BASE_URL` | Yes | OpenAI-compatible API endpoint |
| `AI_API_KEY` | Yes | API key for authentication |
| `STT_BASE_URL` | No | STT override URL |
| `LLM_BASE_URL` | No | LLM override URL |
| `TTS_BASE_URL` | No | TTS override URL |
| `STT_MODEL` | Yes | Whisper model name |
| `LLM_MODEL` | Yes | Chat model name |
| `TTS_MODEL` | Yes | TTS model name |
| `FRONTEND_ORIGIN` | Yes | CORS allowed origin |

## Kubernetes GPU Acceleration

### Node Configuration

Ensure your node has AMD GPU resources available:

```yaml
# Example node labels
labels:
  k8s.amazonaws.com/accelerator: amd-gpu
  amd.com/gpu: "1"
```

### Pod Configuration

```yaml
resources:
  requests:
    amd.com/gpu: "1"
  limits:
    amd.com/gpu: "1"

volumeMounts:
  - name: dev-dri
    mountPath: /dev/dri
  - name: dev-kfd
    mountPath: /dev/kfd

volumes:
  - name: dev-dri
    hostPath:
      path: /dev/dri
  - name: dev-kfd
    hostPath:
      path: /dev/kfd
```

### Container Image

Use the `server-vulkan` image for GPU acceleration:

```yaml
image: ghcr.io/ggml-org/llama.cpp:server-vulkan
args:
  - "--n-gpu-layers"
  - "999"
  - "--host"
  - "0.0.0.0"
  - "--port"
  - "8001"
```

### Known Issues

#### GPU Detection Failure

**Symptom**: Logs show `"no usable GPU found, --gpu-layers option will be ignored"`

**Root Cause**: The `libggml.so.1.0.0` library lacks Vulkan linkage despite `libggml-vulkan.so` presence

**Status**: Requires container image rebuild or environment variable adjustment

**Workarounds**:
1. Use a custom-built image with proper Vulkan linkage
2. Set `LD_LIBRARY_PATH` to include Vulkan libraries
3. Use CPU fallback mode for development/testing

## Troubleshooting

### Pod Not Starting

```bash
# Check pod status
kubectl get pods -l app=tomokun-backend
kubectl describe pod <pod-name>

# Check logs
kubectl logs <pod-name>
```

### Connection Issues

```bash
# Verify services are running
kubectl get svc
kubectl get endpoints

# Test connectivity
kubectl run -it --rm debug --image=curlimages/curl --restart=Never -- curl -s http://backend:8000/api/health
```

### GPU Issues

```bash
# Verify GPU resources
kubectl describe node <node-name> | grep -A 5 "Resources:"

# Check for device mounts
kubectl exec -it <pod-name> -- ls -la /dev/dri /dev/kfd
```