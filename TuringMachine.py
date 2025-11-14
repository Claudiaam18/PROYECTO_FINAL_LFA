# TuringMachine.py

class TuringMachine:
    def __init__(self, states, tape_alphabet, transitions,
                 start_state="q0", accept_states=None, blank="_"):

        self.states = set(states)
        self.tape_alphabet = set(tape_alphabet)
        self.transitions = transitions
        self.start_state = start_state
        self.accept_states = set(accept_states or [])
        self.blank = blank

        self.explanation = []  # Para modo explicativo

    def log(self, msg):
        self.explanation.append(msg)

    def simulate(self, input_string, max_steps=100):
        tape = list(input_string) if input_string else [self.blank]
        head = 0
        state = self.start_state

        self.log(f"Inicio simulación con entrada: {input_string}")

        for step in range(max_steps):
            if state in self.accept_states:
                self.log("Estado de aceptación alcanzado. Se acepta la cadena.")
                return True, self.explanation

            symbol = tape[head] if head < len(tape) else self.blank

            self.log(f"Paso {step}: Estado={state}, Cabezal={head}, Leyendo={symbol}")

            key = (state, symbol)
            if key not in self.transitions:
                self.log(f"No hay transición definida para {key}. La cadena se rechaza.")
                return False, self.explanation

            new_state, write, move = self.transitions[key]
            self.log(f"Aplicando transición: ({state},{symbol}) -> ({new_state},{write},{move})")

            # Escribir
            tape[head] = write

            # Mover cabezal
            if move == "R":
                head += 1
                if head == len(tape):
                    tape.append(self.blank)
            elif move == "L":
                head = max(0, head - 1)

            # Cambiar estado
            state = new_state

        self.log("Se alcanzó el máximo de pasos permitidos.")
        return False, self.explanation

    def summary(self):
        """
        Retorna un resumen legible de la MT para usar en reportes PDF.
        """
        lines = []
        lines.append("Máquina de Turing")
        lines.append("===================")
        lines.append(f"Estado inicial: {self.start_state}")
        lines.append(f"Estados de aceptación: {', '.join(self.accept_states) if self.accept_states else 'Ninguno'}")
        lines.append("")

        lines.append("Transiciones:")
        for (q, read), (q2, write, move) in self.transitions.items():
            lines.append(f"  δ({q}, {read}) → ({q2}, {write}, {move})")

        return "\n".join(lines)
