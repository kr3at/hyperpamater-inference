import streamlit as st
from config import (
    OLLAMA_ENDPOINTS,
    AVAILABLE_MODELS,
    COMPARISON_MODES,
    DEFAULT_CONFIG,
    PARAM_RANGES
)
from inference_engine import InferenceEngine
import time


st.set_page_config(
    page_title="Explorador de Hiperparámetros LLM",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)


def get_engine(hardware: str) -> InferenceEngine:
    """Obtiene o crea un motor de inferencia para el hardware especificado."""
    if hardware == "CPU":
        host = OLLAMA_ENDPOINTS.get(hardware, "http://localhost:11436")
    else:
        host = OLLAMA_ENDPOINTS.get(hardware, "http://localhost:11434")
    return InferenceEngine(host=host)


def clear_prompt_input():
    """Limpia el contenido del prompt en session state."""
    st.session_state["prompt_input"] = ""


def render_metrics(result: dict, title: str = "Métricas"):
    """Renderiza las métricas de un resultado de inferencia."""
    st.markdown(f"#### {title}")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="TPS (Tokens/seg)",
            value=f"{result['tps']:.2f}",
            delta=None
        )
    
    with col2:
        st.metric(
            label="Latencia",
            value=f"{result['latency_seconds']:.2f}s",
            delta=None
        )
    
    with col3:
        st.metric(
            label="Tokens Generados",
            value=result['generated_tokens'],
            delta=None
        )
    
    with col4:
        st.metric(
            label="Prompt Tokens",
            value=result['prompt_tokens'],
            delta=None
        )
    
    col5, col6, col7 = st.columns(3)
    
    with col5:
        st.metric(
            label="Temperatura",
            value=f"{result['temperature']:.1f}",
            delta=None
        )
    
    with col6:
        st.metric(
            label="Top P",
            value=f"{result['top_p']:.2f}",
            delta=None
        )
    
    with col7:
        st.metric(
            label="Total Tokens",
            value=result['total_tokens'],
            delta=None
        )


def render_result_panel(result: dict, panel_title: str, model: str, hardware: str):
    """Renderiza un panel de resultado completo."""
    st.markdown(f"### {panel_title}")
    st.markdown(f"**Modelo:** `{model}` | **Hardware:** `{hardware}`")
    st.markdown("---")
    
    if not result["success"]:
        st.error(f"Error en la inferencia: {result['error']}")
        return
    
    st.markdown("#### Respuesta")
    st.markdown(f"""
    <div style="background-color: #1e1e1e; padding: 15px; border-radius: 8px; 
                border-left: 4px solid #4CAF50; min-height: 200px; max-height: 400px; 
                overflow-y: auto; color: #ffffff;">
        {result['response'].replace(chr(10), '<br>')}
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    render_metrics(result, "Métricas de Rendimiento")


def apply_mode_settings(mode: str):
    """Aplica configuraciones según el modo de comparación seleccionado."""
    if mode == "Hiperparámetros":
        st.session_state.model_b = st.session_state.model_a
        st.session_state.hw_b = st.session_state.hw_a
    elif mode == "Modelos Diferentes":
        st.session_state.hw_b = st.session_state.hw_a
    elif mode == "Hardware (GPU vs CPU)":
        st.session_state.model_b = st.session_state.model_a
        st.session_state.temp_b = st.session_state.temp_a
        st.session_state.top_p_b = st.session_state.top_p_a
        st.session_state.mt_b = st.session_state.mt_a
        if st.session_state.hw_a == "GPU (ROCm)":
            st.session_state.hw_b = "CPU"
        else:
            st.session_state.hw_b = "GPU (ROCm)"


def main():
    st.title("🔬 Explorador de Hiperparámetros de Inferencia")
    st.markdown("""
    Compara el comportamiento de modelos LLM con diferentes configuraciones de hiperparámetros.
    Basado en conceptos de *Hands-On Large Language Models*.
    """)
    st.markdown("---")
    
    with st.sidebar:
        st.header("⚙️ Configuración")
        
        mode = st.selectbox(
            "Modo de Comparación",
            list(COMPARISON_MODES.keys()),
            format_func=lambda x: f"{x} - {COMPARISON_MODES[x][:30]}...",
            on_change=lambda: apply_mode_settings(mode)
        )
        
        st.markdown(f"**{COMPARISON_MODES[mode]}**")
        st.markdown("---")
        
        st.markdown("### 📦 Panel A")
        
        if mode == "Hiperparámetros":
            model_a = st.selectbox("Modelo", AVAILABLE_MODELS, key="model_a")
            hardware_a = st.selectbox("Hardware", list(OLLAMA_ENDPOINTS.keys()), key="hw_a")
        elif mode == "Modelos Diferentes":
            model_a = st.selectbox("Modelo A", AVAILABLE_MODELS, key="model_a")
            hardware_a = st.selectbox("Hardware", list(OLLAMA_ENDPOINTS.keys()), key="hw_a")
        elif mode == "Hardware (GPU vs CPU)":
            model_a = st.selectbox("Modelo", AVAILABLE_MODELS, key="model_a")
            hardware_a = st.selectbox("Hardware A", list(OLLAMA_ENDPOINTS.keys()), key="hw_a")
        else:
            model_a = st.selectbox("Modelo A", AVAILABLE_MODELS, key="model_a")
            hardware_a = st.selectbox("Hardware A", list(OLLAMA_ENDPOINTS.keys()), key="hw_a")
        
        temp_a = st.slider(
            "Temperatura A",
            PARAM_RANGES["temperature"]["min"],
            PARAM_RANGES["temperature"]["max"],
            DEFAULT_CONFIG["temperature"],
            PARAM_RANGES["temperature"]["step"],
            key="temp_a",
            help="Control de aleatoriedad. 0.0 = determinista, 2.0 = muy creativo"
        )
        
        top_p_a = st.slider(
            "Top P A",
            PARAM_RANGES["top_p"]["min"],
            PARAM_RANGES["top_p"]["max"],
            DEFAULT_CONFIG["top_p"],
            PARAM_RANGES["top_p"]["step"],
            key="top_p_a",
            help="Nucleus sampling. Restringe tokens candidatos"
        )
        
        max_tokens_a = st.slider(
            "Max Tokens A",
            PARAM_RANGES["max_tokens"]["min"],
            PARAM_RANGES["max_tokens"]["max"],
            DEFAULT_CONFIG["max_tokens"],
            key="mt_a",
            help="Máximo de tokens a generar"
        )
        
        st.markdown("---")
        st.markdown("### 📦 Panel B")
        
        if mode == "Hiperparámetros":
            model_b = model_a
            hardware_b = hardware_a
            st.info(f"Modelo: `{model_b}` | Hardware: `{hardware_b}`")
        elif mode == "Modelos Diferentes":
            model_b = st.selectbox("Modelo B", AVAILABLE_MODELS, key="model_b")
            hardware_b = hardware_a
            st.info(f"Hardware: `{hardware_b}`")
        elif mode == "Hardware (GPU vs CPU)":
            model_b = model_a
            if hardware_a == "GPU (ROCm)":
                hardware_b = "CPU"
            else:
                hardware_b = "GPU (ROCm)"
            st.info(f"Modelo: `{model_b}` | Hardware B: `{hardware_b}`")
        else:
            model_b = st.selectbox("Modelo B", AVAILABLE_MODELS, key="model_b")
            hardware_b = st.selectbox("Hardware B", list(OLLAMA_ENDPOINTS.keys()), key="hw_b")
        
        if mode in ["Hiperparámetros", "Modelos Diferentes", "Hardware (GPU vs CPU)", "Personalizado"]:
            temp_b = st.slider(
                "Temperatura B",
                PARAM_RANGES["temperature"]["min"],
                PARAM_RANGES["temperature"]["max"],
                DEFAULT_CONFIG["temperature"],
                PARAM_RANGES["temperature"]["step"],
                key="temp_b",
                help="Control de aleatoriedad. 0.0 = determinista, 2.0 = muy creativo"
            )
            
            top_p_b = st.slider(
                "Top P B",
                PARAM_RANGES["top_p"]["min"],
                PARAM_RANGES["top_p"]["max"],
                DEFAULT_CONFIG["top_p"],
                PARAM_RANGES["top_p"]["step"],
                key="top_p_b",
                help="Nucleus sampling. Restringe tokens candidatos"
            )
            
            max_tokens_b = st.slider(
                "Max Tokens B",
                PARAM_RANGES["max_tokens"]["min"],
                PARAM_RANGES["max_tokens"]["max"],
                DEFAULT_CONFIG["max_tokens"],
                key="mt_b",
                help="Máximo de tokens a generar"
            )
    
    if "prompt_input" not in st.session_state:
        st.session_state.prompt_input = ""

    st.markdown("### 💬 Prompt")
    prompt = st.text_area(
        "Ingresa tu prompt:",
        height=150,
        placeholder="Escribe aquí el texto que quieres procesar...",
        key="prompt_input"
    )
    
    col_btn1, col_btn2, col_btn3 = st.columns([2, 1, 1])
    
    with col_btn1:
        generate_button = st.button("🚀 Generar Comparación", type="primary", use_container_width=True)

    with col_btn2:
        st.button("🗑️ Limpiar", use_container_width=True, on_click=clear_prompt_input)
    
    st.markdown("---")
    
    if generate_button:
        if not prompt.strip():
            st.warning("⚠️ Por favor ingresa un prompt antes de generar.")
            return
        
        progress_bar = st.progress(0, text="Iniciando inferencia...")
        
        engine_a = get_engine(hardware_a)
        engine_b = get_engine(hardware_b)
        
        progress_bar.progress(25, text=f"Ejecutando Panel A ({model_a} en {hardware_a})...")
        start_time_a = time.time()
        result_a = engine_a.generate(
            model=model_a,
            prompt=prompt,
            temperature=temp_a,
            top_p=top_p_a,
            max_tokens=max_tokens_a
        )
        elapsed_a = time.time() - start_time_a
        
        progress_bar.progress(75, text=f"Ejecutando Panel B ({model_b} en {hardware_b})...")
        start_time_b = time.time()
        result_b = engine_b.generate(
            model=model_b,
            prompt=prompt,
            temperature=temp_b,
            top_p=top_p_b,
            max_tokens=max_tokens_b
        )
        elapsed_b = time.time() - start_time_b
        
        progress_bar.progress(100, text="Completado")
        time.sleep(0.5)
        progress_bar.empty()
        
        st.markdown("## 📊 Resultados de la Comparación")
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            with st.container(border=True):
                render_result_panel(result_a, "Panel A", model_a, hardware_a)
        
        with col2:
            with st.container(border=True):
                render_result_panel(result_b, "Panel B", model_b, hardware_b)
        
        st.markdown("---")
        st.markdown("### 📈 Resumen Comparativo")
        
        comparison_col1, comparison_col2, comparison_col3 = st.columns(3)
        
        with comparison_col1:
            tps_diff = result_a['tps'] - result_b['tps']
            st.metric(
                "Diferencia TPS",
                f"{abs(tps_diff):.2f}",
                delta=f"{'Panel A' if tps_diff > 0 else 'Panel B'} más rápido" if tps_diff != 0 else "Igual"
            )
        
        with comparison_col2:
            latency_diff = result_a['latency_seconds'] - result_b['latency_seconds']
            st.metric(
                "Diferencia Latencia",
                f"{abs(latency_diff):.2f}s",
                delta=f"{'Panel A' if latency_diff < 0 else 'Panel B'} más rápido" if latency_diff != 0 else "Igual",
                delta_color="inverse"
            )
        
        with comparison_col3:
            tokens_diff = result_a['generated_tokens'] - result_b['generated_tokens']
            st.metric(
                "Diferencia Tokens",
                f"{abs(tokens_diff)}",
                delta=f"Panel A +{tokens_diff}" if tokens_diff > 0 else f"Panel B +{abs(tokens_diff)}"
            )
    
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #888; font-size: 0.9em;">
        <p>Proyecto inspirado en <em>Hands-On Large Language Models</em> - Jay Alammar & Maarten Grootendorst</p>
        <p>Desarrollado con Streamlit + Ollama + Docker ROCm</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    if "model_a" not in st.session_state:
        st.session_state.model_a = AVAILABLE_MODELS[0]
    if "model_b" not in st.session_state:
        st.session_state.model_b = AVAILABLE_MODELS[1]
    if "hw_a" not in st.session_state:
        st.session_state.hw_a = list(OLLAMA_ENDPOINTS.keys())[0]
    if "hw_b" not in st.session_state:
        st.session_state.hw_b = list(OLLAMA_ENDPOINTS.keys())[1]
    if "temp_a" not in st.session_state:
        st.session_state.temp_a = DEFAULT_CONFIG["temperature"]
    if "temp_b" not in st.session_state:
        st.session_state.temp_b = DEFAULT_CONFIG["temperature"]
    if "top_p_a" not in st.session_state:
        st.session_state.top_p_a = DEFAULT_CONFIG["top_p"]
    if "top_p_b" not in st.session_state:
        st.session_state.top_p_b = DEFAULT_CONFIG["top_p"]
    if "mt_a" not in st.session_state:
        st.session_state.mt_a = DEFAULT_CONFIG["max_tokens"]
    if "mt_b" not in st.session_state:
        st.session_state.mt_b = DEFAULT_CONFIG["max_tokens"]
    
    main()
