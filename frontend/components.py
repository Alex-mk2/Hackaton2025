import streamlit as st
from agentes import agente_math
from agentes import juez



#Generar componentes de la pagina con streamlit (vere que tal funciona)
def page():
    st.set_page_config(
        page_title="Agente Matemático",
        page_icon=":rocket:",
        layout="wide",
        initial_sidebar_state="expanded",
)
    
    

#Ahora se debe generar el renderizado de la pagina
def render_page(agente):
    st.title("Agente Matemático")
    st.write("Este agente puede resolver problemas matemáticos complejos y auditarlos.")
    problema = st.text_area("Ingrese su problema matemático aquí: ", height=100)
    if st.button("Resolver"):
        if problema:
            respuesta = agente_math(problema)
            st.subheader("Respuesta del agente matemático:")
            st.write(respuesta)
            st.divider()
            
            st.subheader("Evaluación del Juez:")
            veredicto = juez(problema, respuesta)
            st.info(veredicto)
            
        else:
            st.warning("Por favor, ingrese un problema matemático.")
    
    
#Ahora para hacer envio del mensaje
def message_sender(rol, contenido):
    if rol == "user":
        st.write(f"Usuario: {contenido}")
    
    elif rol == "agent":
        st.write(f"Agente: {contenido}")
    else:
        st.write(f"{rol.capitalize()}: {contenido}")
        
