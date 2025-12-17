from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate
from langchain.agents import create_agent
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_community.callbacks import get_openai_callback
from langchain_community.callbacks.openai_info import get_openai_token_cost_for_model

from calculo_de_metricas.calculo_metricas import extraer_claims,extract_context_from_file,judge_claim,compute_groundedness_metrics
import os
from dotenv import load_dotenv



#Aqui realizamos la carga de la configuracion que definimos en env
load_dotenv()


@tool
def multiplicar(a: float, b: float)-> int:
    """Multiplica dos números reales (a * b)."""
    return a * b


@tool
def dividir(a: float, b: float)-> int:
    """Divide dos números reales (a / b)."""
    if b == 0:
        return "Error: División por cero no está definida."
    return a / b


@tool
def sumar(a: float, b: float)-> int:
    """Suma dos números reales (a + b)."""
    return a + b


@tool
def restar(a: float, b: float)-> int:
    """Resta dos números reales (a - b)."""
    return a - b



@tool
#Funcion que permite realizar busqueda en internet de papers matematicos
def buscar_papers(tema: str) -> str:
    """Busca papers matemáticos relacionados con el tema dado."""
    search = DuckDuckGoSearchRun()
    return search.run(tema)



tool_list = [multiplicar, dividir, sumar, restar, buscar_papers]


#Definimos una funcion para el llamado de datos a traves de los agentes procesados en tools
def agente_math(query):
    api_key = os.getenv("GITHUB_TOKEN")
    
    if not api_key:
        raise ValueError("La variable de entorno GITHUB_TOKEN no está configurada.")
    
    
    #Aqui realizamos el llamado a un modelo LLM
    #La url se encuentra dentro del instructivo que esta aqui
    
    llm = ChatOpenAI(model_name = os.getenv("MODEL_NAME"), openai_api_key=api_key, temperature=0.7,
      base_url = "https://models.inference.ai.azure.com")

    agent = create_agent(model=llm,tools=tool_list)

    
    with get_openai_callback() as cb:
        respuesta_dict = agent.invoke({"messages": [HumanMessage(content=query)]})

    respuesta = respuesta_dict['messages'][-1]
    claims=extraer_claims(respuesta,llm)
    resultado=extract_context_from_file(claims)
    resultado_final=compute_groundedness_metrics(resultado)
    print(resultado_final)

    return respuesta.content


