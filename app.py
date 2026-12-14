import os

import streamlit as st
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI

import cadenas
import config
import exportadores
import rag

st.set_page_config(page_title="101_SpecLab", page_icon="🧭", layout="wide")
st.title("101_SpecLab")
st.caption("Asistente para definir productos de software")

ETIQUETAS_FASE = {"producto": "Definición del producto", "tecnica": "Preferencias técnicas"}


def iniciar_estado() -> None:
    """Inicializa la información que vive solo durante esta sesión de Streamlit."""
    valores = {
        "mensajes": [{
            "rol": "assistant",
            "contenido": "Soy SpecLab, tu asistente para definir productos de software. Cuéntame qué aplicación quieres crear.",
            "fase": "producto"}],
        "fase": "producto",
        "mensaje_pendiente": None,
        "fase_pendiente": None,
        "preferencias_tecnicas": [],
        "prd": None,
        "prd_markdown": None,
        "documento_tecnico": None,
        "documento_tecnico_markdown": None,
        "historias_csv": None,
        "fuentes_recuperadas": [],
        "documento_tecnico_pendiente": False,
        "prd_pendiente": False,
        "error": None,
        "mensaje_exito": None}
    for clave, valor in valores.items():
        st.session_state.setdefault(clave, valor)


def _historial_a_mensajes(mensajes: list[dict]) -> list[BaseMessage]:
    """Convierte el historial de sesión (dicts con rol/contenido) a mensajes de LangChain."""
    convertidor = {"user": HumanMessage, "assistant": AIMessage}
    return [convertidor[m["rol"]](content=m["contenido"]) for m in mensajes if m["rol"] in convertidor]


def _etiqueta_fase(fase: str) -> str:
    """Traduce el valor interno de la fase a un texto legible para la interfaz."""
    return ETIQUETAS_FASE.get(fase, fase)


def _mensaje_amigable_chat(error: Exception) -> str:
    """Traduce un fallo de la conversación libre a un mensaje en castellano.

    `cadenas.responder_conversacion` no gestiona sus propios errores (a diferencia de
    `generar_prd`/`generar_documento_tecnico`), así que esta traducción vive en `app.py`.
    Reutiliza las marcas públicas de `cadenas` para no duplicar los literales.
    """
    texto = str(error)
    if any(marca in texto for marca in cadenas.MARCAS_LIMITE_CUOTA):
        return "Se agotó la cuota de la API de Google. Inténtalo de nuevo en unos segundos."
    if any(marca in texto for marca in cadenas.MARCAS_CLAVE_INVALIDA):
        return "La clave de API de Google no es válida o no tiene permisos para este modelo."
    return f"No se pudo obtener respuesta del modelo: {error}"


def _on_reintento_status(estado):
    """Crea un callback `on_reintento` que informa de los reintentos por cuota en un `st.status`."""
    def callback(intento: int, maximo: int, espera: float) -> None:
        estado.update(label=f"Límite de cuota alcanzado, reintentando ({intento}/{maximo}) en {espera:.0f} s…")
    return callback


iniciar_estado()

# 1. Barra lateral de configuración: lee los controles y construye el modelo con ellos.
with st.sidebar:
    st.header("Configuración")
    api_key = st.text_input(
        "API key de Google",
        type="password",
        value=os.environ.get("GOOGLE_API_KEY", ""),
        key="config_api_key",
    )
    modelo = st.selectbox(
        "Modelo",
        config.MODELOS,
        help="Modelo de Gemini usado para la conversación y la generación de documentos.",
        key="config_modelo",
    )
    k = st.number_input(
        "Documentos técnicos recuperados (K)",
        value=config.SEARCH_K,
        step=1,
        min_value=1,
        key="config_k",
    )
    temperatura = st.number_input(
        "Temperatura del modelo",
        value=config.TEMPERATURE,
        step=0.1,
        min_value=0.0,
        max_value=2.0,
        format="%.1f",
        key="config_temperatura",
    )
    st.divider()

    # Modelo creado una vez leída la configuración; None si falta la clave.
    llm = None
    if api_key.strip():
        llm = ChatGoogleGenerativeAI(
            model=modelo,
            google_api_key=api_key.strip(),
            temperature=float(temperatura),
        )

    generar_prd_clic = st.button("Generar PRD", disabled=(llm is None), width="stretch")
    generar_doc_clic = st.button("Generar documento técnico", disabled=(llm is None), width="stretch")
    generar_csv_clic = st.button("Generar CSV de historias", disabled=(llm is None), width="stretch")
    vaciar_clic = st.button("Vaciar sesión", width="stretch")

# 2. «Vaciar sesión» corta la ejecución aquí mismo: no tiene sentido procesar nada más.
if vaciar_clic:
    st.session_state.clear()
    iniciar_estado()
    st.rerun()

# 3. Botones de generación: se procesan antes de pintar las columnas para que la columna
#    derecha refleje el resultado en el mismo rerun.
if generar_prd_clic:
    st.session_state.error = None
    st.session_state.mensaje_exito = None
    historial = _historial_a_mensajes(st.session_state.mensajes)
    with st.status("Generando PRD…", expanded=False) as estado:
        resultado = cadenas.generar_prd(historial, llm, on_reintento=_on_reintento_status(estado))
        if resultado["error"]:
            st.session_state.error = resultado["error"]
            estado.update(label="Error al generar el PRD", state="error")
        else:
            st.session_state.prd = resultado["prd"]
            st.session_state.prd_markdown = exportadores.prd_a_markdown(resultado["prd"])
            st.session_state.prd_pendiente = False
            st.session_state.fase = "tecnica"
            st.session_state.mensaje_exito = "PRD generado correctamente."
            st.session_state.mensajes.append({
                "rol": "assistant",
                "contenido": "He generado el PRD con todo lo que hemos hablado hasta ahora; "
                             "puedes revisarlo y descargarlo justo debajo de este chat. Ahora "
                             "pasamos a la fase técnica: cuéntame las tecnologías, restricciones "
                             "o preferencias que quieras tener en cuenta y, cuando tengamos "
                             "suficiente, pulsa «Generar documento técnico».",
                "fase": "tecnica",
            })
            estado.update(label="PRD generado", state="complete")

if generar_doc_clic:
    st.session_state.error = None
    st.session_state.mensaje_exito = None
    if st.session_state.prd is None:
        st.session_state.error = "Genera primero el PRD antes del documento técnico."
    else:
        consulta = cadenas.construir_consulta_tecnica(
            st.session_state.prd, st.session_state.preferencias_tecnicas
        )
        with st.status("Consultando la base documental…", expanded=False) as estado:
            try:
                resultado_rag = rag.recuperar_documentos(
                    consulta, api_key, int(k), on_reintento=_on_reintento_status(estado)
                )
            except Exception as error:
                # Red de seguridad propia de app.py: cubre un fallo antes del try interno
                # de rag.py (p. ej. al crear el cliente de embeddings con una clave inválida).
                resultado_rag = rag.ResultadoRecuperacion(
                    contexto="", fuentes=[], error=f"No se pudo consultar la base documental: {error}"
                )
            if resultado_rag["error"]:
                estado.update(label="No se pudo recuperar contexto técnico", state="error")
            else:
                estado.update(label="Contexto recuperado", state="complete")

        if resultado_rag["error"]:
            # Camino explícito del criterio C5: base documental ausente o inaccesible.
            st.session_state.error = resultado_rag["error"]
        else:
            st.session_state.fuentes_recuperadas = resultado_rag["fuentes"]
            preferencias_texto = "\n".join(st.session_state.preferencias_tecnicas)
            with st.status("Generando documento técnico…", expanded=False) as estado2:
                resultado = cadenas.generar_documento_tecnico(
                    st.session_state.prd_markdown, preferencias_texto, resultado_rag["contexto"], llm,
                    on_reintento=_on_reintento_status(estado2),
                )
                if resultado["error"]:
                    st.session_state.error = resultado["error"]
                    estado2.update(label="Error al generar el documento técnico", state="error")
                else:
                    st.session_state.documento_tecnico = resultado["documento_tecnico"]
                    st.session_state.documento_tecnico_markdown = exportadores.documento_tecnico_a_markdown(
                        resultado["documento_tecnico"]
                    )
                    st.session_state.documento_tecnico_pendiente = False
                    st.session_state.mensaje_exito = "Documento técnico generado correctamente."
                    estado2.update(label="Documento técnico generado", state="complete")

if generar_csv_clic:
    st.session_state.error = None
    st.session_state.mensaje_exito = None
    if st.session_state.prd is None:
        st.session_state.error = "Genera primero el PRD antes de exportar el CSV."
    else:
        st.session_state.historias_csv = exportadores.historias_a_csv(st.session_state.prd)
        st.session_state.mensaje_exito = "CSV generado correctamente."

# 4. Cuerpo principal: conversación a la izquierda, documentos y fuentes a la derecha.
col_izq, col_der = st.columns([2, 1])

with col_izq:
    st.subheader("Conversación")
    st.caption(f"Fase actual: {_etiqueta_fase(st.session_state.fase)}")

    # Contenedor de altura fija: la conversación hace scroll dentro de su propia caja, sin
    # arrastrar el resto de la página al alargarse.
    contenedor_chat = st.container(height=480)
    with contenedor_chat:
        for mensaje in st.session_state.mensajes:
            avatar = "✨" if mensaje["rol"] == "assistant" else "👤"
            with st.chat_message(mensaje["rol"], avatar=avatar):
                st.markdown(mensaje["contenido"])

        # Si el turno anterior dejó una pregunta sin responder (ver más abajo: se guarda y
        # se fuerza un rerun inmediato para que el mensaje del usuario aparezca al
        # instante), la respondemos ahora, aquí mismo dentro del contenedor de la
        # conversación — nunca después de `st.chat_input` (ver la corrección de D-19: lo
        # escrito tras él queda fuera del hilo, por debajo del cuadro de texto).
        if st.session_state.mensaje_pendiente is not None:
            mensaje_a_responder = st.session_state.mensaje_pendiente
            fase_pendiente = st.session_state.fase_pendiente
            historial_previo = _historial_a_mensajes(st.session_state.mensajes[:-1])
            try:
                # `st.spinner` por sí solo es un aviso flotante (no ocupa sitio en el
                # propio hilo), así que puede acabar superpuesto a otros elementos. Dentro
                # de `st.skeleton()` ese mismo texto se dibuja sobre el hueco reservado del
                # propio *skeleton*, en su posición correcta dentro de la conversación; el
                # primer elemento visible que se escriba dentro del bloque (el
                # `chat_message` con la respuesta) sustituye al *skeleton* en ese mismo
                # sitio en cuanto está listo.
                with st.skeleton():
                    with st.spinner("Preparando la siguiente pregunta…"):
                        respuesta = "".join(
                            cadenas.responder_conversacion(
                                mensaje_a_responder, historial_previo, fase_pendiente, llm
                            )
                        )
                    with st.chat_message("assistant", avatar="✨"):
                        st.markdown(respuesta)
                st.session_state.error = None
                st.session_state.mensajes.append(
                    {"rol": "assistant", "contenido": respuesta, "fase": fase_pendiente}
                )
            except Exception as error:
                st.session_state.error = _mensaje_amigable_chat(error)
            st.session_state.mensaje_pendiente = None
            st.session_state.fase_pendiente = None

    nuevo_mensaje = st.chat_input(
        "Describe tu idea o responde a la pregunta…", disabled=(llm is None)
    )
    if nuevo_mensaje:
        st.session_state.mensaje_exito = None
        fase_actual = st.session_state.fase
        st.session_state.mensajes.append({"rol": "user", "contenido": nuevo_mensaje, "fase": fase_actual})

        # Correcciones (C2): una corrección tras generar un documento lo marca pendiente
        # en vez de regenerarlo automáticamente.
        if fase_actual == "producto" and st.session_state.prd is not None:
            st.session_state.prd_pendiente = True
        if fase_actual == "tecnica":
            st.session_state.preferencias_tecnicas.append(nuevo_mensaje)
            if st.session_state.documento_tecnico is not None:
                st.session_state.documento_tecnico_pendiente = True

        if llm is None:
            # Criterio C6: clave no disponible. No hay nada que generar.
            st.session_state.error = "Introduce tu API key de Google para comenzar."
        else:
            # No se responde aquí: se deja anotado y se fuerza un rerun ya mismo, para que
            # el mensaje del usuario se pinte de inmediato (vía el bucle de historial de
            # arriba) sin esperar a que el modelo termine. La respuesta en streaming se
            # genera al principio de este mismo bloque en el siguiente rerun.
            st.session_state.mensaje_pendiente = nuevo_mensaje
            st.session_state.fase_pendiente = fase_actual
        st.rerun()

    # Banner de estado: un único aviso visible, con prioridad error > sin clave > éxito.
    if st.session_state.error:
        st.error(st.session_state.error)
    elif llm is None:
        st.info("Introduce tu API key de Google para comenzar.")
    elif st.session_state.mensaje_exito:
        st.success(st.session_state.mensaje_exito)

    # Vista previa de los documentos: aquí hay mucho más ancho que en la columna derecha
    # (donde el desplegable se veía mal al abrirse), así que se coloca debajo del chat y
    # del banner de estado.
    if st.session_state.prd_markdown or st.session_state.documento_tecnico_markdown or st.session_state.historias_csv:
        st.divider()
        st.subheader("Vista previa de documentos")
        if st.session_state.prd_markdown:
            with st.expander("Ver PRD"):
                st.markdown(st.session_state.prd_markdown)
        if st.session_state.documento_tecnico_markdown:
            with st.expander("Ver documento técnico"):
                st.markdown(st.session_state.documento_tecnico_markdown)
        if st.session_state.historias_csv:
            with st.expander("Ver CSV"):
                st.code(st.session_state.historias_csv, language="text")

with col_der:
    st.subheader("Archivos generados")
    hay_archivos = any([
        st.session_state.prd_markdown,
        st.session_state.documento_tecnico_markdown,
        st.session_state.historias_csv,
    ])
    if not hay_archivos:
        st.caption("Los archivos aparecerán aquí cuando se generen.")
    else:
        if st.session_state.prd_markdown:
            st.markdown("**PRD**")
            if st.session_state.prd_pendiente:
                st.warning("Desactualizado: vuelve a pulsar «Generar PRD» para refrescarlo.")
            st.download_button(
                "Descargar PRD.md", st.session_state.prd_markdown,
                file_name="PRD.md", mime="text/markdown", key="descarga_prd",
            )
        if st.session_state.documento_tecnico_markdown:
            st.markdown("**Documento técnico**")
            if st.session_state.documento_tecnico_pendiente:
                st.warning("⚠️ Desactualizado: vuelve a pulsar «Generar documento técnico» para refrescarlo.")
            st.download_button(
                "Descargar docu_tech.md", st.session_state.documento_tecnico_markdown,
                file_name="docu_tech.md", mime="text/markdown", key="descarga_doc_tecnico",
            )
        if st.session_state.historias_csv:
            st.markdown("**Historias de usuario (CSV)**")
            st.download_button(
                "Descargar historias_usuario.csv", st.session_state.historias_csv,
                file_name="historias_usuario.csv", mime="text/csv", key="descarga_csv",
            )

    st.divider()
    st.subheader("Fuentes recuperadas")
    if not st.session_state.fuentes_recuperadas:
        st.caption("Se mostrarán al generar el documento técnico.")
    else:
        for fuente in st.session_state.fuentes_recuperadas:
            st.markdown(f"- {fuente}")
