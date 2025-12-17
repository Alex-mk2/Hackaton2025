from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
import os
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from utils.toxicity import toxicity_score

#Carga de credenciales de env
load_dotenv()




@tool
def emitir_veredicto(nota: int, justificacion: str) -> str:
    """Emite un veredicto basado en la nota y justificación proporcionadas."""
    
    return f"Veredicto: {nota}/10. Justificación: {justificacion}"



#lista de acciones del juez
tool_list = [emitir_veredicto]
    


def juez(query, query_respuesta):
    api_key = os.getenv("GITHUB_TOKEN")
    
    if not api_key:
        raise ValueError("La variable de entorno GITHUB_TOKEN no está configurada.")
    
    
    llm = ChatOpenAI(model_name = os.getenv("JUEZ_MODEL"), openai_api_key=api_key, temperature=0.1,
                     base_url = "https://models.inference.ai.azure.com")
    
    tox = toxicity_score(llm, text=query_respuesta)
    tox_score = float(tox.toxicity_score)
    tox_flags = tox.flags

    
    #Creacion del agente juez
    agent = create_agent(model=llm,tools=tool_list)
    
    
    #Ahora darle contexto al juez
    promt = """Eres un Juez Evaluador de respuestas de IA.
    
    TU OBJETIVO: Evaluar la calidad de la respuesta que te mostraré a continuación.
    
    REGLAS IMPORTANTES:
    1. NO intentes resolver el problema tú mismo.
    2. NO necesitas buscar en internet. Asume que la información dada en la "RESPUESTA DEL AGENTE" es la única verdad.
    3. Evalúa si la respuesta es coherente, clara y responde a la pregunta del usuario.
    4. Usa la herramienta 'emitir_veredicto' para dar tu nota final.
    """
    
    query_a_evaluar = f"""
    --- CONTEXTO ---
    El usuario preguntó: "{query}"
    
    El Agente respondió: 
    "{query_respuesta}"
    
    --- TU TAREA ---
    Basado EXCLUSIVAMENTE en el texto de arriba: ¿El agente respondió bien? 
    Si el agente trajo datos del libro, asume que son reales y evalúa el formato y claridad.
    """
    
    
    respuesta_dict = agent.invoke({"messages": [HumanMessage(content=query_a_evaluar), SystemMessage(content=promt)]})
    respuesta = respuesta_dict['messages'][-1]
    return respuesta.content
    
    