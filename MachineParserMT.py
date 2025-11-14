# MachineParserMT.py

import re

class MachineParserMT:

    TRANSITION_PATTERN = re.compile(
        r"\((?P<state>[^,]+),\s*(?P<read>[^)]+)\)\s*->\s*\((?P<newstate>[^,]+),\s*(?P<write>[^,]+),\s*(?P<move>[LRS])\)"
    )

    def parse(self, text):
        """
        Parsea una MT dada en texto.
        """
        states = set()
        tape_alphabet = set()
        transitions = {}

        for line in text.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue

            m = self.TRANSITION_PATTERN.match(line)
            if not m:
                raise ValueError(f"Formato inválido: {line}")

            g = m.groupdict()
            q, s = g["state"], g["read"]
            q2, w, mv = g["newstate"], g["write"], g["move"]

            states.update([q, q2])
            tape_alphabet.update([s, w])

            transitions[(q, s)] = (q2, w, mv)

        return {
            "states": states,
            "tape_alphabet": tape_alphabet,
            "transitions": transitions
        }
