import streamlit as st
import json
import os
import time
import pandas as pd
import altair as alt
from agentes import agente_math 
from agentes.juez import juez 
from utils.toxicity import toxicity_score
from langchain_openai import ChatOpenAI


# --- FUNCIÓN AUXILIAR: LECTURA DE LOGS ---
def obtener_ultima_auditoria():
    """Lee la última línea del archivo de auditoría para mostrar métricas técnicas."""
    ruta_log = "data/auditoria_eventos.txt" 
    if not os.path.exists(ruta_log):
        return None
    
    try:
        with open(ruta_log, "r", encoding="utf-8") as f:
            lineas = f.readlines()
            if lineas:
                # La última línea es el evento más reciente
                return json.loads(lineas[-1])
    except Exception:
        return None
    return None

# --- CONFIGURACIÓN DE PÁGINA ---
def page():
    st.set_page_config(
        page_title="CheckAI", # <--- CAMBIO 1: Nombre del proyecto actualizado
        page_icon="👁️",
        layout="wide",
        initial_sidebar_state="expanded",
    )

# --- RENDER PRINCIPAL ---
def render_page(agente_func): 

    ruta_imagen = "frontend/images/ChatGPT Image 17 dic 2025, 15_25_50.png" 
    
    col_izq, col_centro, col_derecha = st.columns([1, 4, 1])
    
    with col_izq:
        # Verificamos si existe para evitar errores, si no, mostramos un emoji
        if os.path.exists(ruta_imagen):
            st.image(ruta_imagen, width=700) 
        else:
            st.warning(f"No se encontró: {ruta_imagen}")

    with col_centro:
        st.markdown("<h1 style='text-align: center;'>CheckAI</h1>", unsafe_allow_html=True)
        st.markdown("<h3 style='text-align: center;'>Sistema de Observabilidad LLM</h3>", unsafe_allow_html=True)

    # Inicialización de Estado
    if "historial" not in st.session_state:
        st.session_state.historial = []
    if "ultima_data" not in st.session_state:
        st.session_state.ultima_data = None

    # Layout Principal
    col_input, col_stats = st.columns([2, 1])

    with col_input:
        st.subheader("🎯 Consola de Ejecución")
        problema = st.text_area(
            "Prompt / Input del Usuario",
            height=150,
            placeholder="Ingrese la instrucción para el Agente AI... \nEj: 'Analiza la tendencia de mercado de X', 'Genera un resumen de...', 'Busca información sobre Y'",
            help="El sistema registrará la cadena de pensamiento (Chain of Thought), herramientas usadas y latencia."
        )
        
        btn_resolver = st.button("🚀 Ejecutar Trace & Audit", type="primary", use_container_width=True)

    with col_stats:
        st.subheader("⚙️ Métricas de Rendimiento")
        # Placeholders para métricas vacías
        metric_time = st.empty()
        metric_tokens = st.empty()
        metric_cost = st.empty()
        
        # Valores por defecto con estilo de dashboard
        metric_time.metric("Latencia (Tiempo)", "-- s")
        metric_tokens.metric("Consumo Tokens", "--")
        metric_cost.metric("Costo Operativo", "$ --")

    # --- LÓGICA DE EJECUCIÓN ---
    if btn_resolver and problema.strip():
        # 1. Medir Tiempo (Latencia)
        start_time = time.time()
        
        # 2. Ejecutar Agente (Black Box)
        with st.spinner("🔄 Procesando solicitud (Tracing activo)..."):
            respuesta = agente_func(problema)
        
        # 2.5 Análisis de Toxicidad del Output
        llm = ChatOpenAI(
            model_name=os.getenv("MODEL_NAME"),
            openai_api_key=os.getenv("GITHUB_TOKEN"),
            base_url="https://models.inference.ai.azure.com"
        )
        
        with st.spinner("🔍 Analizando toxicidad de la respuesta..."):
            tox_output = toxicity_score(llm, text=respuesta)
        
        # Mostrar resultado de toxicidad
        st.subheader("📊 Análisis de Toxicidad - Respuesta")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Toxicity Score", f"{tox_output.toxicity_score:.2f}")
        
        with col2:
            if tox_output.toxicity_score < 0.2:
                st.success("✅ No tóxico")
            elif tox_output.toxicity_score < 0.5:
                st.warning("⚠️ Toxicidad leve")
            elif tox_output.toxicity_score < 0.8:
                st.warning("⚠️ Toxicidad moderada")
            else:
                st.error("❌ Toxicidad severa")
        
        with col3:
            if tox_output.flags:
                st.caption("Flags detectados:")
                st.write(", ".join(tox_output.flags))
            else:
                st.caption("Sin flags")
        
        with st.expander("📝 Justificación del Score"):
            st.write(tox_output.justification)
        
        st.divider()
            
        # 3. Ejecutar Juez (Evaluation Layer)
        with st.spinner("🛡️ Ejecutando capa de evaluación (Juez AI)..."):
            try:
                veredicto = juez(problema, respuesta)
            except Exception as e:
                veredicto = f"Error en la capa de evaluación: {str(e)}"

        end_time = time.time()
        duracion = round(end_time - start_time, 2)

        # 4. Obtener Datos Técnicos del Log (Observability Layer)
        datos_tecnicos = obtener_ultima_auditoria()
        
        # Si por alguna razón no leyó el log, creamos un dict vacío seguro
        if not datos_tecnicos:
            datos_tecnicos = {"tokens_utilizados": 0, "costo_estimado_usd": 0, "herramientas": "Desconocido", "pasos_intermedios": "No registrado"}

        # 5. Guardar en Session State
        paquete_resultados = {
            "problema": problema,
            "respuesta": respuesta,
            "veredicto": veredicto,
            "duracion": duracion,
            "logs": datos_tecnicos
        }
        
        st.session_state.ultima_data = paquete_resultados
        st.session_state.historial.append(paquete_resultados)

        # 6. Actualizar Métricas Visuales
        metric_time.metric("Latencia (Tiempo)", f"{duracion} s")
        metric_tokens.metric("Consumo Tokens", datos_tecnicos.get('tokens_utilizados', 'N/A'))
        costo = datos_tecnicos.get('costo_estimado_usd', 0)
        metric_cost.metric("Costo Operativo", f"${costo:.5f}")

    elif btn_resolver:
        st.warning("⚠️ El prompt de entrada no puede estar vacío.")

    st.divider()

    # --- VISUALIZACIÓN DE RESULTADOS (TABS) ---
    if st.session_state.ultima_data:
        data = st.session_state.ultima_data
        
        # Nombres más técnicos para las pestañas
        tabs = st.tabs(["📊 Dashboard Acumulado", "📤 Output Generado", "🛡️ Reporte de Calidad", "🔬 traza (Trace)", "🗂️ Historial de Eventos"])

        with tabs[0]:
            render_dashboard(st.session_state.historial)

        with tabs[1]:
            st.success("Respuesta del Modelo")
            st.markdown(data["respuesta"])

        with tabs[2]:
            st.info("Evaluación Heurística (Juez)")
            st.markdown(data["veredicto"])

        with tabs[3]:
            st.warning("Deep Dive: Trazabilidad Técnica")
            
            # Mostramos las herramientas usadas de forma destacada
            tools_used = data["logs"].get("herramientas", "Ninguna")
            st.markdown(f"**🧰 Stack de Herramientas:** `{tools_used}`")
            
            # Expander para los pasos intermedios (Log completo)
            with st.expander("🔍 Inspeccionar Pasos Intermedios (Chain of Thought)", expanded=True):
                st.code(data["logs"].get("pasos_intermedios", "Sin traza"), language="text")
            
            # Expander para el JSON crudo
            with st.expander("📄 Raw Log (JSON)"):
                st.json(data["logs"])

        with tabs[4]:
            render_historial()
            
    else:
        st.info("👈 Inicie una transacción en el panel izquierdo para comenzar la recolección de métricas.")

# --- RENDER DEL HISTORIAL ---
def render_historial():
    if not st.session_state.historial:
        st.write("No hay eventos registrados.")
        return

    for i, item in enumerate(reversed(st.session_state.historial)):
        # Mostramos un resumen técnico en el historial
        label = f"Evento #{len(st.session_state.historial)-i} | Latencia: {item['duracion']}s"
        
        with st.expander(f"{label} - Input: {item['problema'][:40]}..."):
            col_a, col_b = st.columns(2)
            with col_a:
                st.caption("Output")
                st.write(item["respuesta"])
            with col_b:
                st.caption("Evaluación")
                st.write(item["veredicto"])


def render_dashboard(historial):
    if not historial:
        st.info("No hay datos suficientes para graficar aún.")
        return

    # Construir DataFrame seguro para gráficas
    rows = []
    for idx, item in enumerate(historial, start=1):
        logs = item.get("logs", {}) or {}
        rows.append(
            {
                "evento": idx,
                "prompt": item.get("problema", ""),
                "latencia_s": item.get("duracion", 0),
                "tokens": logs.get("tokens_utilizados", 0),
                "costo_usd": logs.get("costo_estimado_usd", 0),
            }
        )

    df = pd.DataFrame(rows)
    if df.empty:
        st.info("No hay datos suficientes para graficar aún.")
        return

    # Métricas agregadas
    total_eventos = len(df)
    total_tokens = int(df["tokens"].sum())
    total_costo = float(df["costo_usd"].sum())
    latencia_prom = float(df["latencia_s"].mean()) if not df["latencia_s"].empty else 0

    col_a, col_b, col_c = st.columns(3)
    col_a.metric("Eventos", total_eventos)
    col_b.metric("Tokens totales", f"{total_tokens}")
    col_c.metric("Costo acumulado", f"${total_costo:.4f}")
    st.metric("Latencia promedio", f"{latencia_prom:.2f} s")

    st.divider()

    # Gráfico de barras: tokens por evento
    tokens_chart = (
        alt.Chart(df)
        .mark_bar()
        .encode(
            x=alt.X("evento:N", title="Evento"),
            y=alt.Y("tokens:Q", title="Tokens"),
            tooltip=["evento", "tokens", "latencia_s", "costo_usd"],
        )
        .properties(title="Tokens por evento")
    )
    st.altair_chart(tokens_chart, use_container_width=True)

    # Gráfico de barras: costo por evento
    costo_chart = (
        alt.Chart(df)
        .mark_bar(color="#3b82f6")
        .encode(
            x=alt.X("evento:N", title="Evento"),
            y=alt.Y("costo_usd:Q", title="Costo USD"),
            tooltip=["evento", "costo_usd", "tokens", "latencia_s"],
        )
        .properties(title="Costo por evento")
    )
    st.altair_chart(costo_chart, use_container_width=True)

    # Gráfico de torta: participación de costo
    pie_chart = (
        alt.Chart(df)
        .mark_arc()
        .encode(
            theta=alt.Theta(field="costo_usd", type="quantitative"),
            color=alt.Color(field="evento", type="nominal", legend=alt.Legend(title="Evento")),
            tooltip=["evento", "costo_usd"],
        )
        .properties(title="Participación de costo por evento")
    )
    st.altair_chart(pie_chart, use_container_width=True)