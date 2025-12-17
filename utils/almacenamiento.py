from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate
from langchain.agents import create_agent
from langchain_community.tools import DuckDuckGoSearchRun
import os
from dotenv import load_dotenv
import csv
import json
import uuid
from datetime import datetime



@tool
def guardar_pasos_csv(pasos: str, nombre_archivo: str) -> None:
    """Guarda los pasos intermedios en un archivo CSV."""
    with open(nombre_archivo, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(["Paso"])
        for paso in pasos.split('\n'):
            writer.writerow([paso])