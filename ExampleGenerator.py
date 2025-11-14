from Grammar import Grammar
import random

class ExampleGenerator:
    """
    Clase para generar gramáticas de ejemplo de cada tipo (0–3).
    Útil para pruebas, ejercicios y el modo tutor.
    """

    def __init__(self):
        pass

    # -------------------------------
    # Gramáticas de ejemplo por tipo
    # -------------------------------
    def generate_regular(self) -> Grammar:
        """
        Genera una gramática regular (Tipo 3).
        Ejemplo: L = {a^n b | n ≥ 1}
        """
        g = Grammar(start_symbol="S")
        # Producciones regulares: A → aB | A → a
        g.add_production("S", "aA")
        g.add_production("A", random.choice(["b", "aS", "c"]))
        return g

    def generate_context_free(self) -> Grammar:
        """
        Genera una gramática libre de contexto (Tipo 2).
        Ejemplo: L = {a^n b^n | n ≥ 1}
        """
        g = Grammar(start_symbol="S")
        # Producciones con un solo no terminal en el lado izquierdo
        g.add_production("S", "aSb")
        g.add_production("S", "ab")
        # Variación aleatoria: agregar otra producción opcional
        if random.choice([True, False]):
            g.add_production("S", "ε")
        return g

    def generate_context_sensitive(self) -> Grammar:
        """
        Genera una gramática sensible al contexto (Tipo 1).
        Ejemplo: L = {a^n b^n c^n | n ≥ 1}
        """
        g = Grammar(start_symbol="S")
        g.add_production("S", "ABC")
        # Reglas sensibles al contexto (intercambio de símbolos)
        g.add_production("AB", "BA")
        g.add_production("BC", "CB")
        # Terminales
        g.add_production("A", "a")
        g.add_production("B", "b")
        g.add_production("C", "c")
        # Variación aleatoria: agregar otra regla sensible
        if random.choice([True, False]):
            g.add_production("AC", "CA")
        return g

    def generate_type0(self) -> Grammar:
        """
        Genera una gramática tipo 0 (recursivamente enumerable).
        Ejemplo arbitrario sin restricciones.
        """
        g = Grammar(start_symbol="S")
        g.add_production("S", "AB")
        g.add_production("AB", "BA")
        g.add_production("A", "a")
        g.add_production("B", "b")
        # Regla que rompe restricciones (ejemplo de tipo 0)
        g.add_production("BA", "S")
        # Variación aleatoria: agregar producción libre
        if random.choice([True, False]):
            g.add_production("S", "SS")
        return g

    # -------------------------------
    # Generador aleatorio para el modo tutor
    # -------------------------------
    def random_example(self):
        """
        Devuelve una gramática aleatoria junto con su tipo correcto.
        Útil para el modo tutor (quiz).
        """
        generators = [
            (self.generate_regular, 3),
            (self.generate_context_free, 2),
            (self.generate_context_sensitive, 1),
            (self.generate_type0, 0)
        ]
        gen, t = random.choice(generators)
        return gen(), t
