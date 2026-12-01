# 🚀 Kubernetes Deployment for Tomokun

This directory contains Kubernetes manifests for deploying Tomokun.

## Prerequisites

- Kubernetes cluster (v1.25+)
- kubectl configured for your cluster
- (Optional) Helm 3 for package management

## Files

| File | Description |
|------|-------------|
| `backend-deployment.yaml` | Backend deployment and GPU backend configuration |
| `backend-service.yaml` | Service definitions for backend pods |
| `frontend-deployment.yaml` | Frontend React app deployment |
| `frontend-service.yaml` | Service definition for frontend pods |
| `gpu-deployment.yaml` | GPU-accelerated llama.cpp backend (requires AMD GPU operator) |

## Quick Start

### 1. Deploy Backend

```bash
kubectl apply -f backend-deployment.yaml
kubectl apply -f backend-service.yaml
```

### 2. Deploy Frontend

```bash
kubectl apply -f frontend-deployment.yaml
kubectl apply -f frontend-service.yaml
```

### 3. Verify Deployment

```bash
kubectl get pods
kubectl get svc

# Check logs
kubectl logs -l app=tomokun-backend
kubectl logs -l app=tomokun-frontend
```

### 4. Port Forward for Testing

```bash
# Access frontend
kubectl port-forward svc/tomokun-frontend 8080:80

# Access backend
kubectl port-forward svc/tomokun-backend 8000:8000
```

## GPU Acceleration

The GPU deployment uses `ghcr.io/ggml-org/llama.cpp:server-vulkan` image for AMD GPU acceleration.

### Prerequisites

1. **AMD GPU Operator** installed on your cluster:
   ```bash
   kubectl apply -f https://raw.githubusercontent.com/RadeonOpenCompute/k8s-device-plugin/master/deployments/kubernetes/rocm-device-plugin.yml
   ```

2. **Node Labels**: Ensure nodes have AMD GPU resources:
   ```bash
   kubectl label nodes <node-name> k8s.amazonaws.com/accelerator=amd-gpu
   ```

### GPU Node Verification

```bash
# Check GPU resources on nodes
kubectl describe node | grep -A 5 "amd.com/gpu"

# Verify device nodes are accessible
kubectl get nodes -o jsonpath='{.items[*].status.capacity.amd\.com/gpu}'
```

### GPU Backend Deployment

```bash
kubectl apply -f backend-deployment.yaml
```

The GPU backend uses:
- Node selector: `k8s.amazonaws.com/accelerator: amd-gpu`
- Resource requests: `amd.com/gpu: "1"`
- Device mounts: `/dev/dri`, `/dev/kfd`

## Known Issues

### GPU Detection Failure

**Symptom**:
```
"no usable GPU found, --gpu-layers option will be ignored"
```

**Root Cause**:
The `libggml.so.1.0.0` library lacks Vulkan linkage despite `libggml-vulkan.so` presence.

**Status**: Environmental issue requiring container image rebuild

**Workarounds**:
1. Build a custom image with proper Vulkan linkage
2. Set `LD_LIBRARY_PATH` to include Vulkan libraries
3. Use CPU fallback mode for development/testing

## Configuration

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `AI_BASE_URL` | Yes | OpenAI-compatible API endpoint |
| `AI_API_KEY` | Yes | API key for authentication |
| `STT_BASE_URL` | No | STT override URL |
| `LLM_BASE_URL` | No | LLM override URL |
| `TTS_BASE_URL` | No | TTS override URL |

### ConfigMap

Edit the ConfigMap in `backend-deployment.yaml` to configure:

- `AI_BASE_URL`: Default `http://localhost:8001/v1`
- `AI_API_KEY`: Default `not-needed`
- `STT_MODEL`: Default `whisper-1`
- `LLM_MODEL`: Default `your-chat-model`
- `TTS_MODEL`: Default `your-tts-model`
- `FRONTEND_ORIGIN`: Default `http://tomokun-frontend:80`

## Troubleshooting

### Pod Not Starting

```bash
kubectl describe pod <pod-name>
kubectl logs <pod-name>
```

### GPU Not Available

```bash
kubectl describe node | grep -A 5 "Resources:"
kubectl exec -it <pod-name> -- ls -la /dev/dri /dev/kfd
```

### Connection Issues

```bash
kubectl run -it --rm debug --image=curlimages/curl --restart=Never -- curl -s http://tomokun-backend:8000/api/health
```