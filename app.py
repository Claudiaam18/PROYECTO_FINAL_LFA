# app.py - Interfaz Streamlit del proyecto LFA 

import streamlit as st
import os
import time

from Grammar import Grammar
from GrammarParser import GrammarParser
from Classifier import GrammarClassifier

from Automaton import Automaton
from AutomatonAnalyzer import AutomatonAnalyzer

from MachineParserMT import MachineParserMT
from TuringMachine import TuringMachine

from Converter import Converter
from Visualizer import Visualizer
from Tutor import Tutor
from ReportGenerator import ReportGenerator  # versión mejorada con custom_dir

# ----------------------------------------------------------
# CONFIG STREAMLIT
# ----------------------------------------------------------

st.set_page_config(
    page_title="Chomsky Classifier AI",
    page_icon="📘",
    layout="wide"
)

OUT_DIR = "out"
os.makedirs(OUT_DIR, exist_ok=True)

conv = Converter()
viz = Visualizer()
tutor = Tutor()


# --------------------------
# Helpers
# --------------------------
def _show_image_or_message(result):
    """
    Viz puede devolver una ruta de archivo (ej. out/automaton.png)
    o un mensaje de texto. Mostrar apropiadamente en Streamlit.
    """
    try:
        if not result:
            st.write("No se generó diagrama.")
            return
        # si es ruta existente
        if isinstance(result, str) and os.path.exists(result):
            st.image(result)
            return
        # si es mensaje que contiene extensión
        for ext in (".png", ".svg", ".jpg", ".jpeg"):
            if isinstance(result, str) and result.strip().endswith(ext):
                st.image(result)
                return
        # si es una cadena informativa
        st.write(result)
    except Exception as e:
        st.write("Error mostrando imagen/resultado:", e)


def _save_and_offer_download(reporter: ReportGenerator, display_name="reporte.pdf"):
    """
    Guarda usando el ReportGenerator (ya maneja out/ y Descargas y custom_dir)
    y ofrece el botón de descarga en Streamlit.
    """
    try:
        pdf_path = reporter.save()
    except Exception as e:
        st.error(f"Error guardando PDF: {e}")
        return

    st.success(f"Reporte generado: {pdf_path}")

    try:
        with open(pdf_path, "rb") as f:
            st.download_button("Descargar PDF", f, file_name=display_name, mime="application/pdf")
    except Exception as e:
        st.error(f"No se pudo preparar descarga: {e}")


# ----------------------------------------------------------
# SECCIÓN 1 — CLASIFICAR GRAMÁTICA
# ----------------------------------------------------------

def ui_gramatica():
    st.header("Clasificar Gramática")

    text = st.text_area("Ingresa la gramática (usa → o ->). Finaliza cuando quieras.")

    col1, col2 = st.columns([2, 1])
    with col1:
        if st.button("Analizar Gramática"):
            if not text.strip():
                st.error("Debes escribir una gramática.")
                return

            parser = GrammarParser()
            try:
                g = parser.parse(text)
            except Exception as e:
                st.error(f"Error en la gramática: {e}")
                return

            classifier = GrammarClassifier(g)
            result = classifier.classify()

            # Guardar en session para posible generación de reportes posteriores
            st.session_state["last_grammar"] = g
            st.session_state["last_classification"] = result

            st.subheader("Resultado")
            st.write(f"**Tipo:** {result['type']} — {result['name']}")
            st.write("### Explicación")
            if isinstance(result.get("explanation"), list):
                for line in result["explanation"]:
                    st.write(f"- {line}")
            else:
                st.write(result.get("explanation", ""))

            # Diagrama
            st.subheader("Diagrama de Gramática")
            try:
                filename = viz.draw_grammar(g, filename=f"grammar_{int(time.time())}")
            except Exception as e:
                filename = f"Error generando diagrama: {e}"
            _show_image_or_message(filename)

        # Si hay un análisis previo, mostrar resumen rápido
        if "last_grammar" in st.session_state:
            if st.button("Mostrar último análisis"):
                g_prev = st.session_state.get("last_grammar")
                res_prev = st.session_state.get("last_classification")
                st.write("Última gramática analizada:")
                st.text(g_prev.summary())
                st.write("Última clasificación:")
                st.write(f"{res_prev['type']} - {res_prev['name']}")

    with col2:
        st.markdown("### Generar reporte PDF")
        st.write("Si quieres guardar un reporte del último análisis, selecciona opciones y presiona generar.")
        custom_dir = st.text_input("Carpeta personalizada (opcional):", value="")
        filename_input = st.text_input("Nombre de archivo (sin extensión)", value=f"reporte_{int(time.time())}")

        if st.button("Generar Reporte PDF del último análisis"):
            if "last_grammar" not in st.session_state or "last_classification" not in st.session_state:
                st.warning("No hay análisis previo. Primero analiza una gramática.")
            else:
                g = st.session_state["last_grammar"]
                result = st.session_state["last_classification"]

                # Construir nombre de archivo y report generator
                filename = f"{filename_input}.pdf" if not filename_input.endswith(".pdf") else filename_input
                custom_dir_arg = custom_dir.strip() if custom_dir and custom_dir.strip() else None

                try:
                    reporter = ReportGenerator(filename=filename, custom_dir=custom_dir_arg)
                    reporter.add_title("Reporte de Análisis de Gramática")
                    reporter.add_grammar(g)
                    reporter.add_classification(result)
                    reporter.add_metadata("Usuario")
                except Exception as e:
                    st.error(f"Error preparando reporte: {e}")
                    return

                _save_and_offer_download(reporter, display_name=filename)


# ----------------------------------------------------------
# SECCIÓN 2 — AUTÓMATAS
# ----------------------------------------------------------

def ui_automata():
    st.header("Analizar Autómata Finito / AP / AFN")

    text = st.text_area("Ingresa transiciones en formato: q, a -> p")

    col1, col2 = st.columns([2, 1])

    with col1:
        if st.button("Analizar Autómata"):
            if not text.strip():
                st.error("Debes ingresar transiciones.")
                return

            auto = Automaton(automaton_type="AFD")
            auto.start_state = None

            # Parsear líneas
            for line in text.splitlines():
                line = line.strip()
                if "->" not in line:
                    continue

                left, right = line.split("->", 1)
                left = left.strip()
                right = right.strip()

                if "," not in left:
                    st.error(f"Línea incorrecta: {line}")
                    return

                q, symbol = [x.strip() for x in left.split(",", 1)]
                auto.add_transition(q, symbol, right)

                if auto.start_state is None:
                    auto.start_state = q

            # Analizar autómata
            analyzer = AutomatonAnalyzer(auto)
            analysis = analyzer.analyze()

            # Guardar en session para PDF
            st.session_state["last_automaton"] = auto
            st.session_state["last_automaton_analysis"] = analysis

            # Mostrar resultado
            st.subheader("Resultado")
            st.write(f"**Tipo detectado:** {analysis.get('automaton_type')}")
            st.write(f"**Chomsky:** {analysis.get('name')}")

            st.write("### Explicación")
            for e in analysis.get("explanation", []):
                st.write(f"- {e}")

            # Diagrama del autómata
            st.subheader("Diagrama del Autómata")
            try:
                diagram_path = viz.draw_automaton(auto, filename=f"automaton_{int(time.time())}")
            except Exception as e:
                diagram_path = f"Error generando diagrama: {e}"

            _show_image_or_message(diagram_path)

    # -----------------------------
    # Columna derecha: Botón de generar PDF
    # -----------------------------
    with col2:
        st.subheader("Generar Reporte PDF del autómata")

        if st.session_state.get("last_automaton") and st.session_state.get("last_automaton_analysis"):
            filename_input = st.text_input("Nombre del archivo (sin extensión)", value=f"reporte_automata_{int(time.time())}")
            custom_dir = st.text_input("Carpeta personalizada (opcional)", value="")

            if st.button("Generar Reporte PDF"):
                auto = st.session_state["last_automaton"]
                analysis = st.session_state["last_automaton_analysis"]

                filename = f"{filename_input}.pdf" if not filename_input.endswith(".pdf") else filename_input
                custom_dir_arg = custom_dir.strip() if custom_dir.strip() else None

                try:
                    reporter = ReportGenerator(filename=filename, custom_dir=custom_dir_arg)
                    reporter.add_title("Reporte de Análisis de Autómata")
                    reporter.add_automaton(auto)
                    reporter.add_classification({
                        "type": analysis.get("type"),
                        "name": analysis.get("name"),
                        "explanation": analysis.get("explanation", []),
                        "evidences": analysis.get("evidences", [])
                    })
                    reporter.add_metadata("Usuario")
                    _save_and_offer_download(reporter, display_name=filename)
                except Exception as e:
                    st.error(f"Error generando reporte: {e}")
        else:
            st.info("Primero analiza un autómata para generar el PDF.")

# ----------------------------------------------------------
# SECCIÓN 3 — MÁQUINA DE TURING
# ----------------------------------------------------------

def ui_turing():
    st.header("Analizar y Simular Máquina de Turing")

    text = st.text_area("Ingresa la MT en formato: (q0,a) -> (q1,b,R)")

    if st.button("Cargar MT"):
        parser = MachineParserMT()
        try:
            info = parser.parse(text)
        except Exception as e:
            st.error(f"Error al parsear MT: {e}")
            return

        tm = TuringMachine(
            states=info["states"],
            tape_alphabet=info["tape_alphabet"],
            transitions=info["transitions"],
            start_state="q0" if "q0" in info["states"] else list(info["states"])[0],
            accept_states={"qf"} if "qf" in info["states"] else set()
        )

        st.session_state["last_tm"] = tm
        st.success("Máquina cargada exitosamente.")

        # Mostrar diagrama
        st.subheader("Diagrama de la Máquina de Turing")
        try:
            filename = viz.draw_turing_machine(tm, filename=f"mt_{int(time.time())}")
        except Exception as e:
            filename = f"Error generando diagrama: {e}"
        _show_image_or_message(filename)

    # Si ya hay máquina cargada → permitir simulación
    if "last_tm" in st.session_state:
        tm = st.session_state["last_tm"]

        inp = st.text_input("Cadena de entrada:")

        if st.button("Simular"):
            try:
                accepted, trace = tm.simulate(inp)
                st.subheader("Resultado de Simulación")
                st.write("✔ Aceptada" if accepted else "✘ Rechazada")

                st.write("### Trazas")
                for t in trace:
                    st.write(f"- {t}")

            except Exception as e:
                st.error(f"Error durante simulación: {e}")

        # PDF de la MT
        if st.button("Generar Reporte PDF de la MT"):
            try:
                reporter = ReportGenerator(filename=f"mt_{int(time.time())}.pdf")
                reporter.add_title("Reporte de Máquina de Turing")
                reporter.add_text(tm.summary())
                reporter.add_metadata("Usuario")

                pdf_path = reporter.save()
                with open(pdf_path, "rb") as f:
                    st.download_button("Descargar PDF", f, file_name="mt.pdf", mime="application/pdf")

            except Exception as e:
                st.error(f"Error generando reporte MT: {e}")

# ----------------------------------------------------------
# SECCIÓN 4 — CONVERSORES
# ----------------------------------------------------------

def ui_convert():
    st.header("Conversores LFA")

    # Selector de tipo de conversión
    conversion_option = st.selectbox(
        "Selecciona la conversión deseada:",
        [
            "Regex → AFN",
            "AFN → AFD",
            "AFD → Gramática Regular",
            "Gramática Regular → AFD"
        ]
    )

    conv = Converter() 

    # Dependiendo de la opción, mostrar input
    if conversion_option == "Regex → AFN":
        regex = st.text_input("Ingresa la expresión regular (ej: (a|b)*abb):")
        if st.button("Convertir Regex → AFN"):
            try:
                afn = conv.regex_to_afn(regex)
                st.success("AFN generado con éxito.")
                st.write(afn.summary())
                st.session_state["last_converted_afn"] = afn
            except Exception as e:
                st.error(f"Error: {e}")

    elif conversion_option == "AFN → AFD":
        afn_obj = st.session_state.get("last_converted_afn")
        if afn_obj is None:
            st.warning("Primero debes generar o cargar un AFN.")
        else:
            if st.button("Convertir AFN → AFD"):
                try:
                    afd = conv.afn_to_afd(afn_obj)
                    st.success("AFD generado con éxito.")
                    st.write(afd.summary())
                    st.session_state["last_converted_afd"] = afd
                except Exception as e:
                    st.error(f"Error: {e}")

    elif conversion_option == "AFD → Gramática Regular":
        afd_obj = st.session_state.get("last_converted_afd")
        if afd_obj is None:
            st.warning("Primero debes generar o cargar un AFD.")
        else:
            if st.button("Convertir AFD → Gramática"):
                try:
                    grammar = conv.afd_to_grammar(afd_obj)
                    st.success("Gramática generada con éxito.")
                    for A, rhs_list in grammar.productions.items():
                        for rhs in rhs_list:
                            st.write(f"{A} → {rhs}")
                    st.session_state["last_converted_grammar"] = grammar
                except Exception as e:
                    st.error(f"Error: {e}")

    elif conversion_option == "Gramática Regular → AFD":
        grammar_obj = st.session_state.get("last_converted_grammar")
        if grammar_obj is None:
            st.warning("Primero debes generar o cargar una Gramática Regular.")
        else:
            if st.button("Convertir Gramática → AFD"):
                try:
                    afd = conv.grammar_to_afn(grammar_obj)  # Primero genera AFN
                    # Convertir a AFD automáticamente
                    afd_final = conv.afn_to_afd(afd)
                    st.success("AFD generado con éxito a partir de la gramática.")
                    st.write(afd_final.summary())
                    st.session_state["last_converted_afd"] = afd_final
                except Exception as e:
                    st.error(f"Error: {e}")

    # -----------------------------
    # Botón de Generar PDF
    # -----------------------------
    st.subheader("Generar Reporte PDF de la conversión")
    if (
        st.session_state.get("last_converted_afn") or 
        st.session_state.get("last_converted_afd") or 
        st.session_state.get("last_converted_grammar")
    ):

        filename_input = st.text_input("Nombre del archivo (sin extensión)", value=f"reporte_conv_{int(time.time())}")
        custom_dir = st.text_input("Carpeta personalizada (opcional)", value="")

        if st.button("Generar Reporte PDF"):
            afd_obj = st.session_state.get("last_converted_afd")
            afn_obj = st.session_state.get("last_converted_afn")
            grammar_obj = st.session_state.get("last_converted_grammar")

            filename = f"{filename_input}.pdf" if not filename_input.endswith(".pdf") else filename_input
            custom_dir_arg = custom_dir.strip() if custom_dir.strip() else None

            try:
                reporter = ReportGenerator(filename=filename, custom_dir=custom_dir_arg)
                reporter.add_title("Reporte Conversión Regex → AFN → AFD → Gramática")

                if afn_obj:
                    reporter.add_automaton(afn_obj)
                if afd_obj:
                    reporter.add_automaton(afd_obj)
                if grammar_obj:
                    reporter.add_grammar(grammar_obj)

                reporter.add_metadata("Usuario")

                pdf_path = reporter.save()
                st.success(f"Reporte generado: {pdf_path}")

                with open(pdf_path, "rb") as f:
                    st.download_button("Descargar PDF", f, file_name=filename, mime="application/pdf")

            except Exception as e:
                st.error(f"Error generando reporte: {e}")
    else:
        st.info("Primero realiza alguna conversión para generar el PDF.")

# ----------------------------------------------------------
# SECCIÓN 5 — TUTOR
# ----------------------------------------------------------

def ui_tutor():
    st.header("Tutor de Gramáticas y Autómatas")

    if st.button("Obtener una pregunta"):
        q, correct, expl = tutor.ask_question()
        st.session_state["quiz"] = (q, correct, expl)

    if "quiz" in st.session_state:
        q, correct, expl = st.session_state["quiz"]

        st.subheader("Pregunta:")
        st.write(q)

        answer = st.text_input("Tu respuesta:")

        if st.button("Responder"):
            ok = tutor.evaluate(answer, correct)
            if ok:
                st.success("Correcto ✔")
            else:
                st.error("Incorrecto ✘")

            st.write("### Explicación")
            for e in expl:
                st.write("- " + e)

            st.write("### Puntuación")
            st.write(tutor.summary())

# ----------------------------------------------------------
# SECCIÓN 6 — ANALIZADOR DE EQUIVALENCIAS
# ----------------------------------------------------------

from Comparator import Comparator
from GrammarParser import GrammarParser
from ReportGenerator import ReportGenerator  # Usamos tu clase de reportes
import streamlit as st
import time
import os

def ui_equivalence():
    st.header("Analizador de Equivalencias de Gramáticas")

    g1_text = st.text_area("Gramática 1 (usa → o ->):", key="g1_text")
    g2_text = st.text_area("Gramática 2 (usa → o ->):", key="g2_text")

    max_len = st.number_input(
        "Longitud máxima de derivaciones para comparación:", 
        min_value=1, max_value=10, value=5, step=1
    )

    col1, col2 = st.columns([2, 1])

    with col1:
        if st.button("Comparar Gramáticas"):
            if not g1_text.strip() or not g2_text.strip():
                st.warning("Debes ingresar ambas gramáticas.")
                return

            parser = GrammarParser()
            try:
                g1 = parser.parse(g1_text)
                g2 = parser.parse(g2_text)
            except Exception as e:
                st.error(f"Error al parsear gramáticas: {e}")
                return

            comp = Comparator()
            result = comp.comparar_gramaticas(g1, g2, n=max_len)

            # Guardar en session para generar PDF después
            st.session_state["last_equivalence"] = {
                "g1": g1,
                "g2": g2,
                "result": result,
                "max_len": max_len
            }

            st.subheader("Resumen de comparación")
            st.write(result["resumen"])

            st.subheader("Evidencias")
            for e in result["evidences"]:
                st.write("- " + e)

            st.subheader("Cadenas en común")
            if result["comunes"]:
                st.write(", ".join(sorted(result["comunes"])))
            else:
                st.write("No se encontraron coincidencias hasta la longitud especificada.")

            st.subheader("Cadenas solo en Gramática 1")
            if result["solo_g1"]:
                st.write(", ".join(sorted(result["solo_g1"])))
            else:
                st.write("Ninguna.")

            st.subheader("Cadenas solo en Gramática 2")
            if result["solo_g2"]:
                st.write(", ".join(sorted(result["solo_g2"])))
            else:
                st.write("Ninguna.")

    with col2:
        st.subheader("Generar Reporte PDF")

        custom_dir = st.text_input("Carpeta personalizada (opcional):", value="")
        filename_input = st.text_input("Nombre de archivo (sin extensión):", value=f"reporte_equivalencia_{int(time.time())}")

        if st.button("Generar Reporte PDF"):
            if "last_equivalence" not in st.session_state:
                st.warning("Primero realiza una comparación de gramáticas.")
                return

            data = st.session_state["last_equivalence"]
            g1 = data["g1"]
            g2 = data["g2"]
            result = data["result"]

            filename = f"{filename_input}.pdf" if not filename_input.endswith(".pdf") else filename_input
            custom_dir_arg = custom_dir.strip() if custom_dir.strip() else None

            try:
                reporter = ReportGenerator(filename=filename, custom_dir=custom_dir_arg)
                reporter.add_title("Reporte de Equivalencia de Gramáticas")
                reporter.add_text("Gramática 1:")
                reporter.add_grammar(g1)
                reporter.add_text("Gramática 2:")
                reporter.add_grammar(g2)
                reporter.add_text("Resumen de comparación:")
                reporter.add_text(result["resumen"])
                reporter.add_text("Evidencias:")
                for e in result["evidences"]:
                    reporter.add_text("- " + e)
                reporter.add_metadata("Usuario")

                # Guardar y ofrecer descarga
                pdf_path = reporter.save()
                st.success(f"Reporte generado: {pdf_path}")
                with open(pdf_path, "rb") as f:
                    st.download_button("Descargar PDF", f, file_name=filename, mime="application/pdf")

            except Exception as e:
                st.error(f"Error generando reporte: {e}")


# ----------------------------------------------------------
# CONTENEDOR
# ----------------------------------------------------------

menu = st.sidebar.selectbox(
    "Selecciona una sección",
    [
        "Clasificar Gramática",
        "Analizar Autómata",
        "Máquina de Turing",
        "Conversores",
        "Tutor",
        "Comparación de Gramáticas"  # <-- Nueva sección
    ]
)

if menu == "Clasificar Gramática":
    ui_gramatica()
elif menu == "Analizar Autómata":
    ui_automata()
elif menu == "Máquina de Turing":
    ui_turing()
elif menu == "Conversores":
    ui_convert()
elif menu == "Tutor":
    ui_tutor()
elif menu == "Comparación de Gramáticas":
    ui_equivalence() 
