"""
Módulo: main.py
Propósito: Servidor FastAPI para el análisis y evaluación de fórmulas lógicas.
           Escucha por defecto en el puerto 8001 para evitar conflictos con el proyecto base.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Optional

from core.analizador import AnalizadorSintactico
from core.evaluador import EvaluadorLógico
from core.thompson import generar_thompson_completo

app = FastAPI(
    title="Logical Formula Parser & Evaluator API",
    description="API para análisis léxico-sintáctico y evaluación paso a paso de fórmulas lógicas complejas.",
    version="1.0.0"
)

# Permitir CORS desde cualquier origen para desarrollo local
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ExpressionRequest(BaseModel):
    expression: str
    variables: Optional[Dict[str, bool]] = None

@app.post("/api/parse")
def parse_expression(request: ExpressionRequest):
    """
    Tokeniza, parsea y evalúa una fórmula lógica con variables A, B y C.
    """
    try:
        # 1. Crear el analizador y tokenizar
        analizador = AnalizadorSintactico(request.expression)
        
        # 2. Analizar sintácticamente (construye el árbol)
        arbol = analizador.analizar()
        
        # 3. Evaluar el árbol sintáctico
        evaluador = EvaluadorLógico(arbol, request.variables)
        eval_result = evaluador.evaluar()
        
        return {
            "valid": True,
            "tokens": analizador.obtener_tokens(),
            "derivation": analizador.obtener_derivacion(arbol),
            "tree": arbol.to_dict(),
            "evaluation": eval_result
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/thompson")
def thompson_construction(request: ExpressionRequest):
    """
    Aplica la Construcción de Thompson sobre la expresión regular del lenguaje de tokens.
    
    Devuelve:
    - NFA serializado (estados + transiciones incluyendo ε)
    - Estadísticas del autómata
    - Simulación del NFA sobre cada token de la expresión ingresada
    """
    try:
        # Tokenizar la expresión primero para obtener los lexemas
        analizador = AnalizadorSintactico(request.expression)
        tokens = analizador.obtener_tokens()
        
        # Construir el NFA por Thompson y simular sobre los tokens
        resultado = generar_thompson_completo(tokens)
        return resultado

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
