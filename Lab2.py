"""Лабораторная 2. Запуск: python Lab2_GUI/main.py"""
import random
import tkinter as tk
from tkinter import ttk
from pathlib import Path
import sys

# Прямой запуск main.py из папки любой лабораторной.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from workshop import BG, PANEL, INK, MUTED, MINT, GOLD, BLUE, Player, Feedback, banner, configure_workshop



def find_substring(s, t, lengths=None):
    """Поиск Кнута — Морриса — Пратта, включая перекрывающиеся вхождения."""
    prefix = [0] * len(t)
    matched = 0
    for i in range(1, len(t)):
        while matched and t[i] != t[matched]:
            matched = prefix[matched - 1]
        if t[i] == t[matched]:
            matched += 1
        prefix[i] = matched

    result = []
    matched = 0
    for i, char in enumerate(s):
        while matched and char != t[matched]:
            matched = prefix[matched - 1]
        if char == t[matched]:
            matched += 1
        if lengths is not None:
            lengths.append(matched)
        if matched == len(t):
            result.append(i - matched + 1)
            matched = prefix[matched - 1]
    return result


def cyclic_shift(s, t):
    if len(s) != len(t):
        return -1
    # Сдвиг S вправо на k равносилен сдвигу T влево на k.
    return (t + t).find(s, 0, 2 * len(t) - 1)


TASKS = ("Поиск подстроки", "Циклический сдвиг")
EXAMPLES = (("ababbababa", "aba"), ("zabcd", "abcdz"))


class StringsLab:
    def __init__(self, root):
        self.root = root
        root.title("Lab 2 · Алгоритмы на строках")
        root.geometry("940x740")
        root.minsize(760, 680)
        root.configure(bg=BG)
        configure_workshop(root)
        body = tk.Frame(root, bg=BG, padx=24, pady=14)
        body.pack(fill="both", expand=True)
        banner(body, "Строки")
        self.tabs = ttk.Notebook(body)
        self.tabs.pack(fill="x", pady=(8, 4))
        for task in TASKS:
            self.tabs.add(ttk.Frame(self.tabs), text=task)
        self.inputs = []
        self.saved = list(EXAMPLES)
        self.mode = 0
        self.valid = False
        for title in ("Исходная строка S", "Строка T"):
            self.label(body, title, 10, MUTED).pack(anchor="w")
            var = tk.StringVar()
            entry = ttk.Entry(body, textvariable=var, font=("Consolas", 12))
            entry.bind("<Return>", lambda event: self.solve())
            entry.pack(fill="x", pady=(0, 4))
            var.trace_add("write", self.invalidate)
            self.inputs.append(var)
        actions = tk.Frame(body, bg=BG)
        actions.pack(fill="x", pady=6)
        self.status = self.label(body, "", 10, MINT)
        self.status.pack(anchor="w")
        self.feedback = Feedback(body)
        self.note = self.feedback.note
        self.canvas = tk.Canvas(body, height=160, bg=PANEL, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, pady=6)
        self.canvas.bind("<Configure>", lambda event: self.draw())
        self.player = Player(body, actions, self, self.shuffle)
        self.output = tk.StringVar()
        row = tk.Frame(body, bg=BG)
        row.pack(fill="x", pady=(12, 0))
        self.label(row, "Ответ", 12, BLUE).pack(side="left", padx=(0, 10))
        ttk.Entry(row, textvariable=self.output, state="readonly").pack(side="left", expand=True, fill="x")
        self.tabs.bind("<<NotebookTabChanged>>", self.switch)
        self.load(EXAMPLES[0])

    def label(self, parent, text, size, color):
        return tk.Label(parent, text=text, fg=color, bg=BG, font=("Segoe UI", size))

    def invalidate(self, *_):
        self.valid = False
        self.output.set("")
        self.note.configure(text="Введи строки из маленьких латинских букв и нажми «Применить».")
        self.canvas.delete("all")
        self.status.configure(text="")
        self.player.clear()

    def switch(self, event):
        mode = self.tabs.index("current")
        if mode != self.mode:
            self.saved[self.mode] = tuple(var.get() for var in self.inputs)
            self.mode = mode
            self.load(self.saved[mode])

    def load(self, pair):
        game = self.player.game
        for var, value in zip(self.inputs, pair):
            var.set(value)
        self.solve(game)

    def solve(self, game=False):
        self.invalidate()
        self.s, self.t = (var.get() for var in self.inputs)
        if any(not (1 <= len(v) <= 50000 and v.isascii() and v.isalpha() and v.islower())
               for v in (self.s, self.t)):
            self.note.configure(text="Каждая строка должна содержать от 1 до 50 000 букв a–z.")
            return
        if self.mode == 0:
            self.lengths = []
            matches = find_substring(self.s, self.t, self.lengths)
            self.result = " ".join(map(str, matches))
            count = len(self.s)
        else:
            self.shift = cyclic_shift(self.s, self.t)
            self.result = str(self.shift)
            count = (1 if len(self.s) != len(self.t) else
                     len(self.s) if self.shift < 0 else self.shift + 1)
        self.valid = True
        self.player.start(count, game)

    def shuffle(self):
        s = "".join(random.choices("abcd", k=random.randint(5, 12)))
        k = random.randrange(len(s))
        self.load((s, s[k:] + s[:k] if self.mode else s[k:k+3]))

    def display_answer(self, result):
        self.output.set(result)

    def question(self):
        if self.mode:
            return "Совпадает ли верхняя строка с T после этого сдвига?", ("Да", "Нет"), int(self.pos != self.shift)
        return (f"Закончится ли полное совпадение T на букве S[{self.pos}]?",
                ("Да", "Нет"), int(self.lengths[self.pos] != len(self.t)))

    def go(self, pos):
        done = pos == self.player.count
        self.pos = min(pos, self.player.count-1)
        if done:
            msg = ("Начальные индексы всех совпадений указаны в ответе." if self.result else "Совпадений нет.")
            if self.mode:
                msg = f"Минимальный сдвиг вправо — {self.shift}." if self.shift >= 0 else "Получить T сдвигом невозможно."
        elif self.mode:
            msg = ("Длины различаются. Сдвиг сохраняет длину." if len(self.s) != len(self.t) else
                   "Строки совпали." if pos == self.shift else "Буквы различаются. Следующий сдвиг переносит последнюю букву в начало.")
        else:
            length = self.lengths[pos]
            msg = (f"Совпали все {length} букв T. Записываем индекс {pos-length+1}." if length == len(self.t) else
                   f"После буквы S[{pos}] конец прочитанной строки совпадает с началом T на {length} букв.")
        self.status.configure(text="Итог")
        self.note.configure(text=msg)
        self.draw()

    def draw(self):
        c = self.canvas
        c.delete("all")
        if not self.valid:
            return
        width, height = c.winfo_width(), c.winfo_height()
        if width < 100:
            return
        slots = max(4, (width-100)//46)
        first = max(0, min(self.pos-slots//2, len(self.s)-slots))
        revealed = self.player.revealed or self.player.index == self.player.count
        length = 0 if self.mode else self.lengths[self.pos]
        def letters(title, length, get, y, start, highlight):
            c.create_text(20, y, text=title, fill=BLUE, font=("Segoe UI", 14, "bold"))
            end = min(start+slots, length)
            for k, i in enumerate(range(start, end)):
                x = 56+k*46
                color = GOLD if highlight(i) else MINT
                c.create_rectangle(x, y-18, x+40, y+18, fill=color, outline="")
                c.create_text(x+20, y, text=get(i), fill=BG, font=("Consolas", 18, "bold"))
                c.create_text(x+20, y+28, text=i, fill=MUTED, font=("Segoe UI", 9))
            if start:
                c.create_text(43,y,text="…",fill=INK)
            if end < length:
                c.create_text(62+(end-start)*46,y,text="…",fill=INK)
        letters("S", len(self.s), lambda i: self.s[(i-self.pos)%len(self.s)] if self.mode else self.s[i],
                height*.28, 0 if self.mode else first,
                lambda i: i < self.pos if self.mode else i == self.pos or revealed and self.pos-length < i <= self.pos)
        letters("T", len(self.t), self.t.__getitem__, height*.72, 0 if self.mode else max(0, min(length-slots//2, len(self.t)-slots)) if revealed else 0,
                lambda i: not self.mode and revealed and i < length)


if __name__ == "__main__":
    root = tk.Tk()
    StringsLab(root)
    root.mainloop()
