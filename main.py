# main.py
import os
import sys
import time
import random

from Grammar import Grammar, GrammarParser
from Classifier import GrammarClassifier
from Automaton import Automaton
from AutomatonAnalyzer import AutomatonAnalyzer
from MachineParserMT import MachineParserMT
from TuringMachine import TuringMachine
from Converter import Converter
from Visualizer import Visualizer
from Tutor import Tutor
from ReportGenerator import ReportGenerator
from Comparator import Comparator

# ===============================
# Ajustes / rutas
# ===============================
OUT_DIR = "out"
os.makedirs(OUT_DIR, exist_ok=True)

conv = Converter()
tutor = Tutor()
viz = Visualizer()
reporter = ReportGenerator(filename=os.path.join(OUT_DIR, "reporte.pdf"))

# ===============================
# Helpers de I/O
# ===============================
def input_multiline(prompt="Introduce (termina con 'END'):\n"):
    print(prompt)
    lines = []
    while True:
        line = input()
        if line.strip().upper() == "END":
            break
        lines.append(line)
    return "\n".join(lines)

# ===============================
# Funciones de gramática
# ===============================
def cargar_gramatica_desde_texto():
    print("Pega la gramática (usa '->' o '→', termina con 'END'):")
    text = input_multiline()
    parser = GrammarParser()
    try:
        g = parser.parse(text)
        print("Gramática cargada correctamente.")
        return g
    except Exception as e:
        print("Error al parsear la gramática:", e)
        return None

def clasificar_gramatica(g: Grammar):
    if not g:
        print("No hay gramática cargada.")
        return
    classifier = GrammarClassifier(g)
    res = classifier.classify()
    print("Tipo detectado:", res["type"])
    if isinstance(res["explanation"], list):
        print("\nTRAZA EXPLICATIVA:")
        for line in res["explanation"]:
            print(" -", line)
    else:
        print(res["explanation"])
    return res

# ===============================
# Funciones de autómata
# ===============================
def cargar_automata_desde_texto():
    print("Formato para AFD/AFN: q0,a -> q1. Termina con 'END'.")
    text = input_multiline()
    a = Automaton(automaton_type="AFD")
    a.start_state = None
    for line in text.splitlines():
        line = line.strip()
        if not line: continue
        if "->" in line:
            left, right = line.split("->")
            left = left.strip()
            right = right.strip()
            if "," in left:
                q, sym = [x.strip() for x in left.split(",", 1)]
                a.add_transition(q, sym, right)
                if a.start_state is None:
                    a.start_state = q
    if a.start_state is None and a.states:
        a.start_state = sorted(a.states)[0]
    print("Autómata cargado (tipo AFD/NFA por defecto).")
    return a

def analizar_automata(a: Automaton):
    if not a:
        print("No hay autómata cargado.")
        return
    analyzer = AutomatonAnalyzer(a)
    res = analyzer.analyze()
    print("Autómata detectado como:", res["automaton_type"])
    print("Clasificación Chomsky:", res["type"], "-", res["name"])
    print("Explicación:")
    for s in res["explanation"]:
        print(" -", s)
    return res

# ===============================
# Funciones Máquina de Turing
# ===============================
def parsear_mt_desde_texto():
    print("Pega transiciones MT, ejemplo: (q0,a) -> (q1,b,R). Termina con 'END'.")
    text = input_multiline()
    parser = MachineParserMT()
    try:
        info = parser.parse(text)
        print("Parser MT OK. Estados:", info["states"])
        return info
    except Exception as e:
        print("Error parseando MT:", e)
        return None

def crear_mt_desde_info(info):
    if not info:
        print("Info inválida.")
        return None
    states = info["states"]
    tape_alph = info["tape_alphabet"]
    transitions = info["transitions"]
    start = sorted(states)[0] if states else "q0"
    accept = {"qf"} if "qf" in states else set()
    tm = TuringMachine(states, tape_alph, transitions, start_state=start, accept_states=accept)
    print("Máquina de Turing creada.")
    return tm

def simular_mt(tm: TuringMachine):
    if not tm:
        print("No hay MT cargada.")
        return
    inp = input("Cadena de entrada: ")
    accepted, trace = tm.simulate(inp, max_steps=500)
    print("Aceptada?", accepted)
    print("Trazas:")
    for line in trace:
        print(" -", line)
    return accepted, trace

# ===============================
# Conversores
# ===============================
def convertir_regex_a_afd():
    regex = input("Ingresa la regex (ej: (a|b)*abb): ")
    try:
        nfa = conv.regex_to_afn(regex)
        print("AFN generado. Estados:", nfa.states)
        afd = conv.afn_to_afd(nfa)
        print("AFD generado. Estados:", afd.states)
        # visualizar
        try:
            fname = viz.dibujar_automata(
                list(afd.states),
                list(afd.alphabet),
                build_trans_dict(afd),
                afd.start_state,
                list(afd.accept_states),
                out_dir=OUT_DIR,
                name_prefix=f"afd_regex_{int(time.time())}"
            )
            print("Diagrama AFD creado:", fname)
        except Exception as e:
            print("No se pudo crear diagrama (Graphviz):", e)
        return afd
    except Exception as e:
        print("Error en conversión:", e)
        return None

def build_trans_dict(aut: Automaton):
    trans = {}
    for (src, sym), dests in aut.transitions.items():
        for dst in dests:
            key = (src, dst)
            trans.setdefault(key, []).append(sym)
    return trans

def afd_to_grammar_flow(afd: Automaton):
    if not afd:
        print("No hay AFD.")
        return
    grammar = conv.afd_to_grammar(afd)
    print("Gramática generada. Producciones:")
    for A, rhs in grammar.productions.items():
        for r in rhs:
            print(f"{A} -> {r}")
    return grammar

# ===============================
# Reporte
# ===============================
def guardar_reporte_de_analisis(subject, analysis_result):
    reporter = ReportGenerator(filename=os.path.join(OUT_DIR, f"reporte_{int(time.time())}.pdf"))
    reporter.add_title("Reporte de Chomsky Classifier AI")
    if subject["type"] == "grammar":
        reporter.add_grammar(subject["obj"])
    elif subject["type"] == "automaton":
        reporter.add_automaton(subject["obj"])
    elif subject["type"] == "mt":
        reporter.add_text(subject["obj"].summary())
    reporter.add_classification({
        "type": analysis_result.get("type"),
        "name": analysis_result.get("name"),
        "explanation": analysis_result.get("explanation"),
        "evidences": analysis_result.get("evidences", [])
    })
    reporter.add_metadata()
    path = reporter.save()
    print("Reporte guardado en:", path)
    return path

# ===============================
# Comparador de Gramáticas
# ===============================
def comparar_gramaticas_console():
    print("=== Comparador de Gramáticas ===")
    print("Ingresa Gramática 1:")
    g1_text = input_multiline()
    print("Ingresa Gramática 2:")
    g2_text = input_multiline()
    parser = GrammarParser()
    try:
        g1 = parser.parse(g1_text)
        g2 = parser.parse(g2_text)
    except Exception as e:
        print("Error parseando gramáticas:", e)
        return

    max_len = input("Longitud máxima de derivaciones a considerar (ej: 5): ").strip()
    try:
        max_len = int(max_len)
    except:
        max_len = 5

    comp = Comparator()
    result = comp.comparar_gramaticas(g1, g2, n=max_len)

    print("\nResumen de comparación:")
    print(result["resumen"])
    print("\nEvidencias:")
    for e in result["evidences"]:
        print(" -", e)

    print("\nCadenas en común:")
    print(", ".join(sorted(result["comunes"])) if result["comunes"] else "Ninguna")

    print("\nCadenas solo en Gramática 1:")
    print(", ".join(sorted(result["solo_g1"])) if result["solo_g1"] else "Ninguna")

    print("\nCadenas solo en Gramática 2:")
    print(", ".join(sorted(result["solo_g2"])) if result["solo_g2"] else "Ninguna")

    return {"g1": g1, "g2": g2, "result": result}

# ===============================
# Menú principal
# ===============================
def menu():
    current_grammar = None
    current_automaton = None
    current_tm = None

    while True:
        print("\n=== CHOMSKY CLASSIFIER AI - MENÚ ===")
        print("1) Cargar y clasificar gramática (texto)")
        print("2) Cargar y analizar autómata (texto simple)")
        print("3) Parsear / crear Máquina de Turing (texto)")
        print("4) Simular Máquina de Turing")
        print("5) Convertir regex → AFD → Gramática")
        print("6) Ejecutar Tutor (quiz)")
        print("7) Generar reporte del último análisis")
        print("8) Analizador de equivalencias de gramáticas")
        print("0) Salir")
        opt = input("Elige opción: ").strip()

        if opt == "1":
            g = cargar_gramatica_desde_texto()
            if g:
                current_grammar = g
                res = clasificar_gramatica(g)

        elif opt == "2":
            a = cargar_automata_desde_texto()
            if a:
                current_automaton = a
                res = analizar_automata(a)

        elif opt == "3":
            info = parsear_mt_desde_texto()
            if info:
                tm = crear_mt_desde_info(info)
                current_tm = tm
                print("MT lista (estado inicial asumido):", tm.start_state)

        elif opt == "4":
            simular_mt(current_tm)

        elif opt == "5":
            afd = convertir_regex_a_afd()
            if afd:
                g = afd_to_grammar_flow(afd)

        elif opt == "6":
            enun, correct, expl = tutor.ask_question()
            print("\nEJERCICIO:")
            print(enun)
            ans = input("Tu respuesta (0/1/2/3): ").strip()
            ok = tutor.evaluate(ans, correct)
            print("Correcto?" , ok)
            print("Explicación:")
            for l in expl:
                print(" -", l)
            print(tutor.summary())

        elif opt == "7":
            if current_grammar:
                analysis = clasificar_gramatica(current_grammar)
                subj = {"type":"grammar", "obj": current_grammar}
                guardar_reporte_de_analisis(subj, analysis)
            elif current_automaton:
                analysis = analizar_automata(current_automaton)
                subj = {"type":"automaton", "obj": current_automaton}
                guardar_reporte_de_analisis(subj, analysis)
            elif current_tm:
                accepted, trace = current_tm.simulate("", max_steps=1)
                subj = {"type":"mt", "obj": current_tm}
                analysis = {"type": 0, "name":"MT", "explanation": trace, "evidences": []}
                guardar_reporte_de_analisis(subj, analysis)
            else:
                print("No hay análisis previo para generar reporte.")

        elif opt == "8":
            eq_data = comparar_gramaticas_console()
            if eq_data:
                choice = input("¿Generar reporte PDF? (s/n): ").strip().lower()
                if choice == "s":
                    filename = f"reporte_equivalencia_{int(time.time())}.pdf"
                    reporter = ReportGenerator(filename=os.path.join(OUT_DIR, filename))
                    reporter.add_title("Reporte de Equivalencia de Gramáticas")
                    reporter.add_grammar(eq_data["g1"], title="Gramática 1")
                    reporter.add_grammar(eq_data["g2"], title="Gramática 2")
                    reporter.add_text("Resumen de comparación:")
                    reporter.add_text(eq_data["result"]["resumen"])
                    reporter.add_text("Evidencias:")
                    for e in eq_data["result"]["evidences"]:
                        reporter.add_text("- " + e)
                    pdf_path = reporter.save()
                    print("Reporte generado en:", pdf_path)

        elif opt == "0":
            print("Saliendo...")
            break
        else:
            print("Opción no válida.")

if __name__ == "__main__":
    menu()
