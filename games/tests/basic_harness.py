"""Deterministic execution of the TI-BASIC statements used by SmartPlay.

This machine exercises the source control flow and game state. It does not
emulate the TI-84 OS, keyboard timing, renderer, or binary loading.
"""
from collections import defaultdict, deque
from copy import deepcopy
from functools import lru_cache
import re
import math
from pathlib import Path

GAMES = Path(__file__).resolve().parents[1]
FUNCTIONS = r"(?P<var>L[₁₂₃₄]|\[[AB]\])\("


def arguments(text):
    depth = 0
    quoted = False
    start = 0
    for index, char in enumerate(text):
        if char == '"':
            quoted = not quoted
        elif not quoted:
            if char in "({":
                depth += 1
            if char in ")}":
                depth -= 1
            if char == "," and depth == 0:
                yield text[start:index]
                start = index + 1
    yield text[start:]


@lru_cache
def expression(text):
    parts = re.split(r'(".*?")', text)
    for i in range(0, len(parts), 2):
        part = parts[i].replace("⁻", "-").replace("^", "**").replace("Y₁", "graph")
        part = part.replace("≤", "<=").replace("≥", ">=").replace("≠", "!=")
        part = re.sub(r"(?<![<>!=])=(?!=)", "==", part)
        part = part.replace("{", "[").replace("}", "]")
        part = re.sub(r"(L[₁₂₃₄]|\[[AB]\])(\()?", lambda m:
                      f"item({m[1]!r}," if m[2] else f"var({m[1]!r})", part)
        part = re.sub(r"\b(getKey|startTmr)\b", r"\1()", part)
        parts[i] = part
    return compile("".join(parts), "<ti-basic>", "eval")


class Machine:
    def __init__(self, name, keys=(), rolls=(), clock=0, inputs=(), choices=(), graph=lambda x: 0):
        self.name = name
        self.keys = deque(keys)
        self.rolls = deque(rolls)
        self.clock = clock
        self.inputs = deque(inputs)
        self.choices = deque(choices)
        self.graph = graph
        self.calls = []
        self.vars = defaultdict(int)
        self.labels = {}
        self.end = {}
        self.otherwise = {}
        self.loops = {}
        self.screen = {}
        self.writes = []
        self.stopped = False
        self.pc = 0
        source = (GAMES / "ti-basic" / f"{name}.txt").read_text(encoding="utf-8")
        self.lines = [line.removeprefix(":") for line in source.splitlines()[1:]]
        stack = []
        for i, line in enumerate(self.lines):
            if line.startswith("Lbl "):
                label = line[4:]
                if label in self.labels:
                    raise ValueError(f"Duplicate label {label}")
                self.labels[label] = i
            if line.startswith(("For(", "Repeat ", "While ")) or (
                line.startswith("If ") and self.lines[i + 1] == "Then"
            ):
                stack.append(i)
            if line == "Else":
                self.otherwise[stack[-1]] = i
            if line == "End":
                self.end[stack.pop()] = i
        if stack:
            raise ValueError(f"Unclosed block at {stack}")
        self.start = {last: first for first, last in self.end.items()}
        self.else_start = {last: first for first, last in self.otherwise.items()}
        for line in self.lines:
            if line.startswith("Goto ") and line[5:] not in self.labels:
                raise ValueError(f"Unknown label {line[5:]}")

    def item(self, name, row, col=None):
        if row < 1 or (col is not None and col < 1):
            raise IndexError(f"{name}({row},{col}) out of bounds")
        value = self.vars[name][row - 1]
        return value if col is None else value[col - 1]

    def roll(self, lo, hi):
        n = self.rolls.popleft() if self.rolls else lo
        if not lo <= n <= hi:
            raise ValueError(f"Random fixture {n} outside {lo}..{hi}")
        return n

    def compute(self, text):
        return eval(expression(text), {"__builtins__": {}}, {
            **dict.fromkeys("ABCDEFGHIJKLMNOPQRSTUVWXYZ", 0),
            **self.vars,
            "var": self.vars.__getitem__,
            "item": self.item,
            "randInt": self.roll,
            "getKey": lambda: self.keys.popleft() if self.keys else 0,
            "startTmr": lambda: self.clock,
            "checkTmr": lambda t: self.clock - t,
            "remainder": lambda a, b: a % b,
            "abs": abs,
            "int": math.floor,
            "graph": self.graph,
            "nDeriv": lambda f, _, x: (f(x+1e-5)-f(x-1e-5))/2e-5,
            "fnInt": lambda f, _, a, b: self.integrate(f, a, b),
        })

    @staticmethod
    def integrate(f, a, b):
        segments = 100
        h = (b-a)/segments
        total = f(a)+f(b)
        for i in range(1, segments):
            total += (4 if i % 2 else 2)*f(a+i*h)
        return total*h/3

    def assign(self, target, value):
        if target.startswith("dim("):
            name = target[4:-1]
            self.vars[name] = [[0] * value[1] for _ in range(value[0])] if isinstance(value, list) else [0] * value
        elif match := re.fullmatch(FUNCTIONS + r"(.*)\)", target):
            index = [self.compute(arg) for arg in arguments(match[2])]
            self.item(match["var"], *index)
            data = self.vars[match["var"]]
            if len(index) == 2:
                data[index[0] - 1][index[1] - 1] = value
            else:
                data[index[0] - 1] = value
        else:
            self.vars[target] = deepcopy(value)

    def step(self):
        i = self.pc
        line = self.lines[i]
        self.pc += 1
        if line.startswith("If "):
            condition = self.compute(line[3:])
            if i in self.end and not condition:
                self.pc = self.otherwise.get(i, self.end[i]) + 1
            elif i not in self.end and not condition:
                self.pc += 1
        elif line == "Else":
            self.pc = self.end[self.else_start[i]] + 1
        elif line.startswith("Repeat "):
            pass
        elif line.startswith("While "):
            if not self.compute(line[6:]):
                self.pc = self.end[i] + 1
        elif line.startswith("For("):
            var, *args = arguments(line[4:-1])
            initial, final, *increment = map(self.compute, args)
            delta = increment[0] if increment else 1
            self.vars[var] = initial
            self.loops[i] = (var, final, delta)
            if (final-initial)*delta < 0:
                self.pc = self.end[i] + 1
        elif line == "End":
            start = self.start[i]
            opening = self.lines[start]
            if opening.startswith("Repeat ") and not self.compute(opening[7:]):
                self.pc = start + 1
            elif opening.startswith("While "):
                self.pc = start
            elif opening.startswith("For("):
                var, final, delta = self.loops[start]
                self.vars[var] += delta
                if (final-self.vars[var])*delta >= 0:
                    self.pc = start + 1
        elif line.startswith("Goto "):
            self.pc = self.labels[line[5:]]
        elif line in ("Return", "Stop"):
            self.stopped = True
        elif line.startswith("Menu("):
            _, *choices = arguments(line[5:-1])
            label = self.choices.popleft()
            if label not in choices[1::2]:
                raise ValueError(f"{self.name}: {label} not in menu")
            self.pc = self.labels[label]
        elif line.startswith("Input "):
            _, destination = arguments(line[6:])
            self.vars[destination] = self.inputs.popleft()
        elif line.startswith("Disp "):
            self.writes.extend(self.compute(arg) for arg in arguments(line[5:]))
        elif line.startswith("prgm"):
            self.calls.append(line[4:])
        elif line == "Pause":
            pass
        elif line == "ClrHome":
            self.screen.clear()
        elif line.startswith("Output("):
            row, col, value = map(self.compute, arguments(line[7:-1]))
            if not (1 <= row <= 10 and 1 <= col <= 26):
                raise ValueError(f"Off-screen output {row},{col}")
            self.screen[row, col] = value
            self.writes.append(value)
        elif line.startswith("Fill("):
            value, target = arguments(line[5:-1])
            for row in self.vars[target]:
                row[:] = [self.compute(value)] * len(row)
        elif "→" in line:
            text, target = line.split("→")
            self.assign(target, self.compute(text))
        elif line == "Then" or line.startswith("Lbl "):
            pass
        else:
            raise ValueError(f"Unsupported statement: {line}")

    def run(self, until=lambda _: False, limit=25000):
        for _ in range(limit):
            if self.stopped or until(self):
                return
            self.step()
        raise RuntimeError(f"{self.name}: step limit at line {self.pc + 2}")
