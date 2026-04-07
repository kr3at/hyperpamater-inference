# Hyperparameter Inference Explorer (Local LLM)

This project is a local-first playground to compare LLM inference behavior under different generation settings and hardware backends. It uses Streamlit as UI, Ollama as local inference runtime, and Docker for reproducible GPU (ROCm) and CPU execution.

The app is intentionally focused on hands-on learning from *Hands-On Large Language Models* (Jay Alammar, Maarten Grootendorst), especially:
- Chapter 2: tokens and embeddings
- Chapter 6: prompt engineering
- Chapter 7: sampling (temperature, top_p)

## Why this project

- Run LLM inference fully local (no cloud API dependency)
- Compare GPU vs CPU performance with the same model and prompt
- Understand how `temperature`, `top_p`, and output length affect generation
- Capture telemetry and expose standard throughput metric: Tokens Per Second (TPS)

## Local-first guarantee

All model inference runs on your machine through local Ollama endpoints:
- GPU endpoint: `http://localhost:11434`
- CPU endpoint: `http://localhost:11436`

No external model provider is required once models are pulled locally.

## Tech stack

- Python 3 + virtual environment
- Streamlit
- Ollama Python client (`ollama`)
- Docker
- Ollama containers:
  - `ollama/ollama:rocm` for AMD GPU
  - `ollama/ollama` for CPU

## Project architecture

```text
User Prompt (Streamlit)
        |
        v
app.py (mode + panel A/B config)
        |
        v
inference_engine.py (Ollama client + telemetry)
        |
        +--> http://localhost:11434 (GPU container)
        |
        +--> http://localhost:11436 (CPU container)
        |
        v
Metrics UI: TPS, latency, generated tokens, prompt tokens, total tokens
```

## Repository structure

```text
.
|- app.py                # Streamlit UI and comparison logic
|- config.py             # Endpoints, available models, defaults, ranges
|- inference_engine.py   # Ollama calls + telemetry parsing + TPS calculation
|- requirements.txt
|- project_idea.md       # Original plan and learning goals
`- README.md
```

## Replication guide (step by step)

### 1) Prerequisites

- Linux host recommended for ROCm workflow
- Docker installed and running
- Python 3 installed
- AMD GPU users: `/dev/kfd` and `/dev/dri` available

Optional for some AMD cards (if detection fails):
- `HSA_OVERRIDE_GFX_VERSION=10.3.0`

### 2) Python environment

From project root:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3) Start Ollama containers (GPU + CPU)

This setup uses one shared Docker volume (`ollama_data`) so models are downloaded once and reused by both containers.

GPU container (ROCm):

```bash
docker run -d \
  --device /dev/kfd \
  --device /dev/dri \
  -v ollama_data:/root/.ollama \
  -p 11434:11434 \
  --name ollama-rocm \
  ollama/ollama:rocm
```

CPU container:

```bash
docker run -d \
  -v ollama_data:/root/.ollama \
  -p 11436:11434 \
  --name ollama-cpu \
  ollama/ollama
```

Important: CPU mapping must be `11436:11434` (host:container).

### 4) Pull models locally

Pull from one container (shared volume makes them visible to both):

```bash
docker exec -it ollama-rocm ollama pull llama3.2:latest
docker exec -it ollama-rocm ollama pull llama3.2:1b
docker exec -it ollama-rocm ollama pull qwen2.5:7b-instruct
```

### 5) Verify endpoints

```bash
curl http://localhost:11434/api/tags
curl http://localhost:11436/api/tags
```

Both should return model lists in JSON.

### 6) Run the app

```bash
source venv/bin/activate
streamlit run app.py
```

Open the local URL printed by Streamlit (usually `http://localhost:8501`).

## Features

- Side-by-side output comparison (Panel A vs Panel B)
- 4 comparison modes:
  - Hyperparameters
  - Different Models
  - Hardware (GPU vs CPU)
  - Custom
- Configurable generation controls per panel:
  - model
  - hardware endpoint
  - `temperature`
  - `top_p`
  - `max_tokens` (`num_predict` in Ollama)
- Telemetry cards:
  - TPS
  - latency (seconds)
  - generated tokens
  - prompt tokens
  - total tokens

## Parameter behavior and affected subprocess

### temperature

- Controls randomness by scaling logits before softmax.
- Lower values (`0.0` to `0.2`) are more deterministic.
- Higher values increase diversity and potential hallucination risk.
- Affects sampling distribution (Chapter 7 concepts).

### top_p

- Nucleus sampling: keep the smallest token set whose cumulative probability reaches `p`.
- Lower `top_p` is more conservative.
- Common robust baseline: `top_p = 0.9`.
- Affects candidate-token filtering during sampling (Chapter 7 concepts).

### max_tokens

- Upper bound for generated output length.
- Directly affects latency and total generated tokens.

## Telemetry formulas

From Ollama response:
- `eval_count`: generated output tokens
- `eval_duration`: generation time in nanoseconds
- `prompt_eval_count`: prompt tokens

Formula used by the app:

```text
latency_seconds = eval_duration / 1_000_000_000
TPS = eval_count / latency_seconds
```

## Suggested benchmark protocol (GPU vs CPU)

To produce fair and repeatable results:

1. Use the same model in both panels
2. Use the same prompt and same max token limit
3. Use deterministic settings (`temperature=0.0`, `top_p=0.9`)
4. Run each test 3 times
5. Report average TPS and average latency

Example table template:

```text
| Model               | Hardware | Run 1 TPS | Run 2 TPS | Run 3 TPS | Avg TPS | Avg Latency (s) |
|---------------------|----------|-----------|-----------|-----------|---------|-----------------|
| llama3.2:1b         | GPU      |           |           |           |         |                 |
| llama3.2:1b         | CPU      |           |           |           |         |                 |
| qwen2.5:7b-instruct | GPU      |           |           |           |         |                 |
| qwen2.5:7b-instruct | CPU      |           |           |           |         |                 |
```

## Troubleshooting

### CPU endpoint does not respond

- Check Docker mapping:
  - Must be `-p 11436:11434`
- Verify with:

```bash
docker ps --format "table {{.Names}}\t{{.Ports}}"
```

### Model not found in app

- Verify model exists in Ollama:

```bash
curl http://localhost:11434/api/tags
curl http://localhost:11436/api/tags
```

- If missing, pull again:

```bash
docker exec -it ollama-rocm ollama pull <model_name>
```

### First call is slow

- Expected behavior: first request loads model weights into memory/VRAM.
- Benchmark after warm-up for stable numbers.

### Streamlit button "Clear" not working

- Current implementation uses `st.session_state` callback to clear `prompt_input`.
- If behavior looks stale, refresh browser tab once and retry.

## Learning mapping to the book

- Chapter 2: Observe token-centric telemetry (`prompt_eval_count`, `eval_count`)
- Chapter 6: Compare prompt variants and instruction style
- Chapter 7: Experiment with `temperature` and `top_p` to see probability shaping in practice

## License

This project is intended for learning and portfolio use.
