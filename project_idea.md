Guía de Desarrollo - Proyecto 1: Explorador de Hiperparámetros de Inferencia
1. Fundamentos Teóricos (Basado en "Hands-On Large Language Models")
Este proyecto está diseñado para pasar de la teoría a la práctica, consolidando conceptos específicos abordados en la primera mitad del libro de Jay Alammar y Maarten Grootendorst:

Capítulo 2 (Tokens y Embeddings): Aprenderás empíricamente cómo los modelos no generan "palabras", sino tokens. La telemetría de tu aplicación calculará la velocidad de inferencia basándose estrictamente en la métrica de Tokens por Segundo (TPS).

Capítulo 6 (Prompt Engineering): Observarás cómo un mismo prompt puede producir resultados drásticamente diferentes dependiendo de la semántica de entrada y las restricciones aplicadas.

Capítulo 7 (Técnicas Avanzadas de Generación de Texto): Este es el núcleo del proyecto. Pondrás en práctica los conceptos de muestreo. Comprenderás matemáticamente cómo el parámetro de Temperatura altera la distribución de probabilidad de los siguientes tokens (forzando determinismo o inyectando aleatoriedad/entropía) y cómo el muestreo Top_p restringe el grupo de tokens candidatos.

2. Fase 1: Configuración del Entorno Local (Hardware y Backend)
Dado que cuentas con un hardware excelente (Ryzen 9 5900X, 32GB RAM y AMD RX 6800 de 12GB), usaremos Docker y Ollama con soporte nativo ROCm para tarjetas AMD (arquitectura RDNA2, clasificada como gfx1030).

Checklist de Ejecución:

[ ] Instalar Dependencias de Python: Crea un entorno virtual (venv o conda) e instala las bibliotecas necesarias: pip install streamlit ollama pandas.

[ ] Desplegar Ollama (Modo GPU AMD): Inicia el contenedor Docker mapeando los dispositivos gráficos para que la RX 6800 acelere la inferencia.

Comando de referencia: docker run -d --device /dev/kfd --device /dev/dri -v ollama:/root/.ollama -p 11434:11434 --name ollama_gpu ollama/ollama:rocm.

Nota: Si estás en Linux y la tarjeta no es detectada, puedes forzar la versión GFX pasando la variable de entorno -e HSA_OVERRIDE_GFX_VERSION=10.3.0 al contenedor.

[ ] Desplegar Ollama (Modo CPU puro): Para realizar las pruebas de benchmarking contra tu Ryzen 9, inicia un segundo contenedor en un puerto distinto sin mapear los dispositivos de video.

Comando de referencia: docker run -d -v ollama_cpu:/root/.ollama -p 11435:11434 --name ollama_cpu ollama/ollama

[ ] Descargar Modelos: Ejecuta dentro del contenedor GPU la descarga de un modelo ligero (ej. Llama 3.2 de 8B o 3B parámetros) que cabe perfectamente en tus 12GB de VRAM: docker exec -it ollama_gpu ollama run llama3.2.

Recursos / Documentación:

Documentación de Ollama para GPUs AMD Radeon:

Imagen oficial en Docker Hub: ollama/ollama:rocm

3. Fase 2: Motor de Parámetros y Telemetría en Python
En esta fase construirás el núcleo lógico de tu aplicación. El objetivo es comunicarse con la API de Ollama, enviar configuraciones específicas y recuperar las métricas de rendimiento.

Checklist de Ejecución:

[ ] Crear el cliente API: Escribe una función en Python (usando la librería oficial de ollama o la librería requests) que apunte al endpoint local (http://localhost:11434/api/generate).

[ ] Inyectar Hiperparámetros: Modifica tu función para que acepte un diccionario de opciones (options) que incluya variables dinámicas para temperature, top_p y max_tokens.

[ ] Capturar Telemetría de Ollama: La respuesta JSON de Ollama devuelve datos cruciales. Debes extraer y almacenar en tu script los siguientes valores:

eval_count: Número total de tokens generados en la respuesta.

eval_duration: Tiempo (en nanosegundos) que tomó la generación.

[ ] Calcular Velocidad Real: Crea una función matemática en tu código que convierta el eval_duration a segundos y lo divida por el eval_count para obtener la métrica estándar de la industria: Tokens por Segundo (TPS).

Recursos / Documentación:

Documentación de la API REST de Ollama (sección "Generate a completion").

Conceptos de muestreo probabilístico del Capítulo 7 de Hands-On Large Language Models.

4. Fase 3: Interfaz Gráfica (Frontend) con Streamlit
Aquí es donde el proyecto se vuelve visual e interactivo para que cualquier reclutador o líder técnico pueda usarlo y probar tus conocimientos.

Checklist de Ejecución:

[ ] Diseñar la barra lateral (Sidebar): Crea un formulario de configuración usando st.sidebar. Añade controles deslizantes (st.slider) para la "Temperatura Modelo A" y "Temperatura Modelo B" (rango de 0.0 a 1.0). Añade un selector para elegir si la prueba va al puerto de GPU (11434) o de CPU (11435).

[ ] Diseñar el área de Prompt: Crea un área de texto grande (st.text_area) en el centro de la pantalla para el prompt del usuario.

[ ] Ejecución Paralela: Al presionar el botón de "Generar", el script de Python debe hacer dos llamadas asíncronas o secuenciales a la API de Ollama, una con la configuración A y otra con la B.

[ ] Renderizar Comparativa: Utiliza st.columns(2) para mostrar las respuestas del modelo lado a lado.

[ ] Renderizar Tarjetas de Métricas: Debajo de cada respuesta, usa st.metric para mostrar visualmente:

Temperatura utilizada.

Tiempo total de latencia.

Velocidad (TPS).

Recursos / Documentación:

Documentación oficial de Streamlit (st.columns, st.metric).

5. Fase 4: Experimentos y Documentación (El Portafolio)
El código por sí solo no te conseguirá la entrevista; tus conclusiones técnicas sí lo harán. El archivo README.md es el componente más importante de este proyecto.

Checklist de Ejecución:

[ ] Experimento 1 (Comportamiento Generativo): Ejecuta un prompt estructurado (ej. "Extrae el nombre y la fecha de este texto como un JSON") con temperatura 0.0 y con temperatura 0.9. Toma capturas de pantalla de cómo el modelo a 0.9 falla o alucina, demostrando tu comprensión del Capítulo 7 del libro.

[ ] Experimento 2 (CPU vs GPU): Utiliza un prompt largo que genere mucha respuesta. Ejecútalo apuntando al contenedor de tu CPU (Ryzen 9) y luego al de tu GPU (RX 6800).

[ ] Escribir el README.md: Tu documento debe contener:

Título profesional del proyecto y arquitectura (Streamlit + Ollama Docker ROCm).

Tabla de Benchmarks: Muestra claramente la diferencia de "Tokens por Segundo" (TPS) obtenida entre el Ryzen 9 5900X y la Radeon RX 6800 al usar un modelo Llama 3 de 8B.

Análisis Teórico: Explica, utilizando el vocabulario del libro Hands-On LLMs, por qué los desarrolladores deben ajustar la temperatura a 0 para tareas de "extracción" determinista y aumentarla a 0.7 para tareas de "creación".
