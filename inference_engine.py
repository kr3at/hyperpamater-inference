import ollama
from typing import Dict, Any


class InferenceEngine:
    """
    Motor de inferencia para Ollama con captura de telemetría.
    Permite ejecutar inferencias y obtener métricas detalladas de rendimiento.
    """
    
    def __init__(self, host: str = "http://localhost:11434"):
        """
        Inicializa el motor de inferencia.
        
        Args:
            host: URL del endpoint de Ollama (ej: http://localhost:11434)
        """
        self.host = host
        self.client = ollama.Client(host=host)
    
    def generate(
        self,
        model: str,
        prompt: str,
        temperature: float = 0.7,
        top_p: float = 0.9,
        max_tokens: int = 256
    ) -> Dict[str, Any]:
        """
        Ejecuta inferencia y retorna respuesta con métricas de telemetría.
        
        Args:
            model: Nombre del modelo (ej: "llama3.2:latest")
            prompt: Texto de entrada para el modelo
            temperature: Control de aleatoriedad (0.0 = determinista, 2.0 = muy aleatorio)
            top_p: Nucleus sampling (0.0 - 1.0)
            max_tokens: Máximo de tokens a generar
            
        Returns:
            Diccionario con respuesta y métricas:
            {
                "response": str,           # Texto generado
                "model": str,              # Modelo utilizado
                "temperature": float,      # Temperatura usada
                "top_p": float,            # Top P usado
                "prompt_tokens": int,      # Tokens del input
                "generated_tokens": int,   # Tokens generados
                "total_tokens": int,       # Total de tokens
                "latency_seconds": float,  # Tiempo total en segundos
                "tps": float               # Tokens por segundo
            }
        """
        try:
            response = self.client.generate(
                model=model,
                prompt=prompt,
                options={
                    "temperature": temperature,
                    "top_p": top_p,
                    "num_predict": max_tokens
                }
            )
            
            eval_count = response.get("eval_count", 0)
            eval_duration_ns = response.get("eval_duration", 0)
            prompt_eval_count = response.get("prompt_eval_count", 0)
            
            tps = self._calculate_tps(eval_count, eval_duration_ns)
            latency_seconds = eval_duration_ns / 1_000_000_000 if eval_duration_ns > 0 else 0
            
            return {
                "response": response.get("response", ""),
                "model": model,
                "temperature": temperature,
                "top_p": top_p,
                "prompt_tokens": prompt_eval_count,
                "generated_tokens": eval_count,
                "total_tokens": prompt_eval_count + eval_count,
                "latency_seconds": round(latency_seconds, 3),
                "tps": round(tps, 2),
                "success": True,
                "error": None
            }
            
        except Exception as e:
            return {
                "response": "",
                "model": model,
                "temperature": temperature,
                "top_p": top_p,
                "prompt_tokens": 0,
                "generated_tokens": 0,
                "total_tokens": 0,
                "latency_seconds": 0,
                "tps": 0,
                "success": False,
                "error": str(e)
            }
    
    def _calculate_tps(self, eval_count: int, eval_duration_ns: int) -> float:
        """
        Calcula Tokens Por Segundo (TPS).
        
        Args:
            eval_count: Número de tokens generados
            eval_duration_ns: Duración en nanosegundos
            
        Returns:
            TPS (tokens por segundo)
        """
        if eval_duration_ns <= 0 or eval_count <= 0:
            return 0.0
        
        duration_seconds = eval_duration_ns / 1_000_000_000
        return eval_count / duration_seconds
    
    def list_models(self) -> list:
        """
        Lista los modelos disponibles en el servidor Ollama.
        
        Returns:
            Lista de nombres de modelos disponibles
        """
        try:
            models = self.client.list()
            return [model["model"] for model in models.get("models", [])]
        except Exception:
            return []
    
    def check_connection(self) -> bool:
        """
        Verifica si la conexión con Ollama está activa.
        
        Returns:
            True si la conexión es exitosa, False en caso contrario
        """
        try:
            self.client.list()
            return True
        except Exception:
            return False
