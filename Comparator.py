from Grammar import Grammar

class Comparator:
    """
    Compara dos gramáticas y determina si generan cadenas iguales hasta longitud n.
    Útil para verificar equivalencia parcial y aprendizaje interactivo.
    """

    def __init__(self):
        pass

    def generar_cadenas(self, grammar: Grammar, max_len: int = 5) -> set:
        """
        Genera todas las cadenas posibles desde la gramática hasta longitud max_len.
        Método simplificado: funciona mejor con gramáticas regulares.
        """
        resultados = set()

        def expand(symbols, depth):
            if depth > max_len:
                return
            # Si todos los símbolos son terminales, añadimos la cadena
            if all(s in grammar.terminals for s in symbols):
                resultados.add("".join(symbols))
                return
            # Expandir producciones
            for i, s in enumerate(symbols):
                if s in grammar.productions:
                    for prod in grammar.productions[s]:
                        nueva = symbols[:i] + list(prod) + symbols[i+1:]
                        expand(nueva, depth + 1)

        expand([grammar.start_symbol], 0)
        return resultados

    def comparar_gramaticas(self, g1: Grammar, g2: Grammar, n: int = 5) -> dict:
        """
        Compara dos gramáticas hasta longitud n.
        Devuelve diferencias, coincidencias y un resumen textual.
        """
        l1 = self.generar_cadenas(g1, max_len=n)
        l2 = self.generar_cadenas(g2, max_len=n)

        comunes = l1 & l2
        solo_g1 = l1 - l2
        solo_g2 = l2 - l1

        evidencias = []
        evidencias.append(f"Gramática 1 generó {len(l1)} cadenas hasta longitud {n}.")
        evidencias.append(f"Gramática 2 generó {len(l2)} cadenas hasta longitud {n}.")
        evidencias.append(f"Coincidencias encontradas: {len(comunes)}.")
        evidencias.append(f"Diferencias: {len(solo_g1)} solo en G1, {len(solo_g2)} solo en G2.")

        return {
            "comunes": comunes,
            "solo_g1": solo_g1,
            "solo_g2": solo_g2,
            "resumen": f"{len(comunes)} comunes, {len(solo_g1)} solo en G1, {len(solo_g2)} solo en G2",
            "evidences": evidencias
        }
