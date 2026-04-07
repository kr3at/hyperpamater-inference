OLLAMA_ENDPOINTS = {
    "GPU (ROCm)": "http://localhost:11434",
    "CPU": "http://localhost:11436"
}

AVAILABLE_MODELS = [
    "llama3.2:latest",
    "llama3.2:1b",
    "qwen2.5:7b-instruct"
]

COMPARISON_MODES = {
    "Hiperparámetros": "Compara mismo modelo con diferentes temperaturas/top_p",
    "Modelos Diferentes": "Compara dos modelos distintos",
    "Hardware (GPU vs CPU)": "Compara rendimiento de GPU vs CPU",
    "Personalizado": "Configura todo independientemente"
}

DEFAULT_CONFIG = {
    "temperature": 0.7,
    "top_p": 0.9,
    "max_tokens": 256
}

PARAM_RANGES = {
    "temperature": {"min": 0.0, "max": 2.0, "step": 0.1},
    "top_p": {"min": 0.0, "max": 1.0, "step": 0.05},
    "max_tokens": {"min": 1, "max": 4096, "step": 1}
}
