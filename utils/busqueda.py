from langchain_core.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun






@tool
def buscar_informacion(tema: str) -> str:
    """Busca papers matemáticos relacionados con el tema dado."""
    search = DuckDuckGoSearchRun()
    return search.run(tema)