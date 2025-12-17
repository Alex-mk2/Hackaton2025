from datetime import datetime
from langchain_core.messages import HumanMessage, SystemMessage
import json
import os
from langchain_core.tools import tool
from langchain_core.messages import AIMessage, ToolMessage
import uuid


def registrar_auditoria(prompt: str, modelo: str, herramientas: str, pasos_intermedios: str, respuesta_final: str, tokens_utilizados: int, costo_estimado_usd: float) -> None:
    """Registra la auditoria de la consulta en un archivo de texto."""

    registro_eventos = {
        "id_evento": str(uuid.uuid4()),
        "timestamp": datetime.now().isoformat(),
        "prompt": prompt,
        "modelo": modelo,
        "pasos_intermedios": pasos_intermedios,
        "respuesta_final": respuesta_final,
        "tokens_utilizados": tokens_utilizados, 
        "costo_estimado_usd": costo_estimado_usd 
    }
    with open("data/auditoria_eventos.txt", "a") as archivo:
        archivo.write(json.dumps(registro_eventos) + "\n")




def procesar_trazabilidad(messages) -> str:
    """Procesa los mensajes para extraer la trazabilidad de las herramientas usadas."""
    logs = []
    tools_usadas = set()
    for message in messages:
        if isinstance(message, SystemMessage) and 'tool_calls' in message.additional_kwargs:
            tool_calls = message.additional_kwargs['tool_calls']
            for call in tool_calls:
                tools_usadas.add(call['tool_name'])
                logs.append(f"Herramienta usada: {call['tool_name']}, Argumentos: {call['tool_input']}, Resultado: {call['tool_output']}")
    
    pasos_intermedios = "\n".join(logs)
    herramientas = ", ".join(tools_usadas)
    modelo = os.getenv("MODEL_NAME")
    return modelo, herramientas, pasos_intermedios    


@tool 
def obtener_flujo(prompt: str, modelo: str, herramientas: str, pasos_intermedios: str, respuesta_final: str) -> str:
    """Obtiene el flujo completo de la consulta incluyendo prompt, modelo, herramientas, pasos intermedios y respuesta final."""
    flujo = f"Prompt: {prompt}\nModelo: {modelo}\nHerramientas: {herramientas}\nPasos Intermedios: {pasos_intermedios}\nRespuesta Final: {respuesta_final}"
    return flujo


def detectar_pasos_intermedios(messages) -> str:
    """Detecta pasos intermedios o indica si se respondió con conocimiento interno."""
    pasos = []
    
    for message in messages:
        if isinstance(message, AIMessage) and message.tool_calls:
            for call in message.tool_calls:
                pasos.append(f"INTENCIÓN: Usar herramienta '{call['name']}' con args: {call['args']}")

        
        elif isinstance(message, ToolMessage):
            resultado_corto = str(message.content)[:100] + "..." 
            pasos.append(f"RESULTADO: {resultado_corto}")

    
    if not pasos:
        return "Sin uso de herramientas: El modelo respondió usando su conocimiento interno."
        
    return "\n".join(pasos)