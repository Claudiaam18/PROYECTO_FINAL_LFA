from fpdf import FPDF
import datetime
import os

def sanitize(text: str) -> str:
    """
    Convierte texto Unicode a ASCII seguro para FPDF.
    Reemplaza flechas, epsilon y elimina caracteres no soportados.
    """
    if not isinstance(text, str):
        text = str(text)

    replacements = {
        "→": "->",
        "⇒": "=>",
        "ε": "epsilon",
        "λ": "lambda",
        "·": "*",
        "…": "...",
        "∞": "infinity",
    }

    for k, v in replacements.items():
        text = text.replace(k, v)

    # eliminar todo lo que no es latin-1
    return text.encode("latin-1", "ignore").decode("latin-1")


class ReportGenerator:
    """
    Generador mejorado de reportes PDF compatible con FPDF (sin Unicode).
    """

    def __init__(self, filename="reporte.pdf", custom_dir=None):
        self.filename = filename
        self.custom_dir = custom_dir
        self.pdf = FPDF()
        self.pdf.set_auto_page_break(auto=True, margin=15)

    def add_title(self, title: str):
        self.pdf.add_page()
        self.pdf.set_font("Arial", "B", 16)
        self.pdf.cell(0, 10, sanitize(title), ln=True, align="C")
        self.pdf.ln(10)

    def add_section_title(self, subtitle: str):
        self.pdf.set_font("Arial", "B", 14)
        self.pdf.cell(0, 10, sanitize(subtitle), ln=True)
        self.pdf.ln(5)

    def add_text(self, text: str):
        self.pdf.set_font("Arial", "", 12)
        self.pdf.multi_cell(0, 10, sanitize(text))
        self.pdf.ln(3)

    def add_classification(self, classification: dict):
        self.add_section_title("Clasificacion")

        tipo = classification.get("type")
        nombre = classification.get("name")
        self.add_text(f"Tipo detectado: {tipo} - {nombre}")

        if classification.get("explanation"):
            self.add_section_title("Explicacion detallada")
            for line in classification["explanation"]:
                self.add_text(f"- {line}")

        if "evidences" in classification and classification["evidences"]:
            self.add_section_title("Evidencias paso a paso")
            for ev in classification["evidences"]:
                self.add_text(f"- {ev}")

    def add_grammar(self, grammar):
        self.add_section_title("Gramatica analizada")
        for lhs, rhs_list in grammar.productions.items():
            for rhs in rhs_list:
                self.add_text(f"{lhs} -> {rhs if rhs else 'epsilon'}")

        if hasattr(grammar, "errors") and grammar.errors:
            self.add_section_title("Errores detectados")
            for e in grammar.errors:
                self.add_text(f"- {e}")

    def add_automaton(self, automaton):
        self.add_section_title("Automata analizado")
        self.add_text(f"Tipo: {automaton.automaton_type}")
        self.add_text(f"Estados: {sorted(automaton.states)}")
        self.add_text(f"Estado inicial: {automaton.start_state}")
        self.add_text(f"Estados de aceptacion: {sorted(automaton.accept_states)}")
        self.add_text(f"Alfabeto: {sorted(automaton.alphabet)}")

        self.add_section_title("Transiciones")
        for t in automaton.get_transitions():
            self.add_text(t)

    def add_metadata(self, author="Usuario"):
        self.add_section_title("Metadata")
        date_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.add_text(f"Reporte generado el: {date_str}")
        self.add_text(f"Autor: {author}")

    def save(self):
        out_dir = "out"
        os.makedirs(out_dir, exist_ok=True)

        full_path = os.path.join(out_dir, self.filename)
        self.pdf.output(full_path)

        # Copia en Descargas del usuario
        downloads = os.path.join(os.path.expanduser("~"), "Downloads")
        try:
            os.makedirs(downloads, exist_ok=True)
            with open(full_path, "rb") as f:
                with open(os.path.join(downloads, self.filename), "wb") as d:
                    d.write(f.read())
        except:
            pass

        # Copia opcional
        if self.custom_dir:
            try:
                os.makedirs(self.custom_dir, exist_ok=True)
                with open(full_path, "rb") as f:
                    with open(os.path.join(self.custom_dir, self.filename), "wb") as d:
                        d.write(f.read())
            except:
                pass

        return full_path
