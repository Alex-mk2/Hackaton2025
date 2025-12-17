from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate
from langchain.agents import create_agent
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_community.callbacks import get_openai_callback
from langchain_community.callbacks.openai_info import get_openai_token_cost_for_model

from calculo_de_metricas.calculo_metricas import calcular_groundness 
import os
from langchain_community.callbacks import get_openai_callback 
from dotenv import load_dotenv
from utils import procesar_trazabilidad
from utils import registrar_auditoria
from utils import obtener_flujo
from utils import guardar_pasos_csv
from utils import buscar_informacion
from utils import detectar_pasos_intermedios


#Carga de datos
load_dotenv()


#Herramientas del agente
tool_list = [buscar_informacion, guardar_pasos_csv, obtener_flujo]


#Agente principal conectado a un juez
def agente_math(query):
    api_key = os.getenv("GITHUB_TOKEN")
    if not api_key:
        raise ValueError("La variable de entorno GITHUB_TOKEN no está configurada.")
    
    
    llm = ChatOpenAI(model_name = os.getenv("MODEL_NAME"), openai_api_key=api_key, temperature=0.7,
                     base_url = "https://models.inference.ai.azure.com")
    

    #Obtener tokens y costo estimado para auditoria del modelo
    with get_openai_callback() as cb:
        agent = create_agent(model=llm,tools=tool_list)
        resultado_dict = agent.invoke({"messages": [HumanMessage(content=query)]})
        tokens_utilizados = cb.total_tokens
        costo_estimado_usd = cb.total_cost
    
    
    messages = resultado_dict['messages']
    respuesta_final = messages[-1].content
    pasos_intermedios = detectar_pasos_intermedios(messages)
    procesar_trazabilidad(messages)
    modelo, herramientas, pasos_intermedios = procesar_trazabilidad(messages)
    

    registrar_auditoria(prompt=query, modelo=modelo, herramientas=herramientas, pasos_intermedios=pasos_intermedios, respuesta_final=respuesta_final, tokens_utilizados=tokens_utilizados, costo_estimado_usd=costo_estimado_usd)
    
    calcular_groundness(respuesta_final,llm)

    
    return respuesta_final

