"""Лабораторная 3. Запуск: python Lab3_GUI/main.py"""
import random
import tkinter as tk
from tkinter import ttk
from pathlib import Path
import sys

# Прямой запуск main.py из папки любой лабораторной.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from workshop import BG, PANEL, INK, MUTED, MINT, GOLD, BLUE, Player, Feedback, banner, configure_workshop


TASKS = ("Получение ПСП", "Ближайший меньший")
EXAMPLES = (("())(()", ""), ("10", "1 2 3 2 1 4 2 5 3 1"))


def bracket_pairs(text):
    """Индекс пары каждой скобки или -1, если пару составить нельзя."""
    stack = []
    pairs = [-1] * len(text)
    for i, char in enumerate(text):
        if char == "(":
            stack.append(i)
        elif char == ")" and stack:
            left = stack.pop()
            pairs[left], pairs[i] = i, left
        elif char != ")":
            raise ValueError("Разрешены только круглые скобки ( и ).")
    return pairs


def smaller_right(values):
    result = [-1] * len(values)
    stack = []
    for i in range(len(values) - 1, -1, -1):
        while stack and values[stack[-1]] >= values[i]:
            stack.pop()
        if stack:
            result[i] = stack[-1]
        stack.append(i)
    return result


class Lab:
    def __init__(self, root):
        self.root = root
        root.title("Lab 3 · Скобки и массивы")
        root.geometry("940x740")
        root.minsize(760, 680)
        root.configure(bg=BG)
        configure_workshop(root)
        body = tk.Frame(root, bg=BG, padx=24, pady=14)
        body.pack(fill="both", expand=True)
        banner(body, "Скобки и массивы")
        self.tabs = ttk.Notebook(body)
        self.tabs.pack(fill="x", pady=8)
        for task in TASKS:
            self.tabs.add(ttk.Frame(self.tabs), text=task)
        self.mode = 0
        self.saved = list(EXAMPLES)
        self.fields = []
        self.rows = []
        for _ in range(2):
            line = tk.Frame(body, bg=BG)
            line.pack(fill="x", pady=2)
            tag = self.label(line, "", 11, MUTED)
            tag.pack(side="left")
            var = tk.StringVar()
            entry = ttk.Entry(line, textvariable=var, font=("Consolas", 13))
            entry.bind("<Return>", lambda event: self.solve())
            entry.pack(side="left", fill="x", expand=True, padx=8)
            self.rows.append((line, tag))
            self.fields.append(var)
        self.actions = tk.Frame(body, bg=BG)
        self.actions.pack(fill="x", pady=7)
        self.canvas = tk.Canvas(body, bg=PANEL, highlightthickness=0, height=180)
        self.canvas.pack(fill="both", expand=True, pady=7)
        self.status = self.label(body, "", 10, MINT)
        self.status.pack(anchor="w")
        self.feedback = Feedback(body)
        self.note = self.feedback.note
        self.player = Player(body, self.actions, self, self.shuffle)
        out = tk.Frame(body, bg=BG)
        out.pack(fill="x", pady=(10, 0))
        self.label(out, "Ответ", 12, BLUE).pack(side="left", padx=(0, 10))
        self.answer = tk.StringVar()
        ttk.Entry(out, textvariable=self.answer, state="readonly").pack(side="left", fill="x", expand=True)
        self.ready = False
        for field in self.fields:
            field.trace_add("write", self.invalidate)
        self.canvas.bind("<Configure>", lambda event: self.draw())
        self.tabs.bind("<<NotebookTabChanged>>", self.switch)
        self.load(EXAMPLES[0])

    def label(self, parent, text, size, color):
        return tk.Label(parent, text=text, font=("Segoe UI", size), fg=color, bg=BG)

    def switch(self, event):
        mode = self.tabs.index("current")
        if mode != self.mode:
            self.saved[self.mode] = tuple(field.get() for field in self.fields)
            self.mode = mode
            self.load(self.saved[mode])

    def load(self, pair):
        game = self.player.game
        self.rows[0][1].configure(text="Количество N" if self.mode else "Строка скобок")
        if self.mode:
            self.rows[1][1].configure(text="Числа массива")
            self.rows[1][0].pack(before=self.actions, fill="x", pady=2)
        else:
            self.rows[1][0].pack_forget()
        for field, value in zip(self.fields, pair):
            field.set(value)
        self.solve(game)

    def invalidate(self, *_):
        self.ready = False
        self.answer.set("")
        self.status.configure(text="")
        self.note.configure(text="Нажми «Применить», чтобы увидеть ответ и разбор.")
        self.canvas.delete("all")
        self.player.clear()

    def solve(self, game=False):
        self.invalidate()
        try:
            if self.mode:
                n = int(self.fields[0].get())
                self.items = list(map(int, self.fields[1].get().split()))
                if n < 0 or n != len(self.items):
                    raise ValueError("Количество чисел должно совпадать с N.")
                self.links = smaller_right(self.items)
                answer = " ".join(map(str, self.links))
            else:
                self.items = self.fields[0].get()
                self.links = bracket_pairs(self.items)
                answer = str(self.links.count(-1))
                self.cleaned = "".join(c for c, j in zip(self.items, self.links) if j >= 0)
        except ValueError as exc:
            msg = str(exc)
            self.note.configure(text="Введи N и целые числа через пробел." if "int()" in msg else msg)
            return
        self.result = answer
        self.ready = True
        self.player.start(len(self.items), game)

    def shuffle(self):
        n = random.randint(5, 12)
        pair = ((str(n), " ".join(str(random.randint(1, 9)) for _ in range(n))) if self.mode else
                ("".join(random.choices("()", k=n)), ""))
        self.load(pair)

    def display_answer(self, result):
        self.answer.set(result)

    def question(self):
        if self.mode:
            i = len(self.items)-1-self.step
            j = self.links[i]
            choices = {-1, j, min(i+1, len(self.items)-1), min(i+2, len(self.items)-1)}
            indices = sorted(choices)
            return (f"Где справа от [{i}] стоит первое число меньше {self.items[i]}? Если его нет, выбери −1.",
                    tuple(map(str, indices)), indices.index(j))
        i = self.step
        return (f"Что сделать со скобкой [{i}]?",
                ("Запомнить", "Закрыть пару", "Удалить"),
                0 if self.items[i] == "(" else 1 if self.links[i] >= 0 else 2)

    def go(self, step):
        self.step = max(0, min(len(self.items), step))
        n = len(self.items)
        done = self.step == n
        self.status.configure(text="Результат" if done else f"Шаг {self.step+1} из {n}")
        if done:
            if self.mode:
                msg = "В ответе стоят индексы с нуля. −1 означает, что меньшего числа справа нет."
            else:
                msg = f"Удаляем скобки без пары. Минимальное число удалений — {self.result}."
        else:
            i = n-1-self.step if self.mode else self.step
            j = self.links[i]
            if self.mode:
                msg = (f"Справа от [{i}] нет числа строго меньше {self.items[i]}. Записываем −1." if j < 0 else
                       f"Справа от [{i}] первое число меньше {self.items[i]} — это {self.items[j]} в ячейке [{j}]. Записываем индекс {j}.")
            elif self.items[i] == "(":
                msg = f"Открывающая скобка [{i}] ждёт закрывающую. Запоминаем её индекс."
            elif j >= 0:
                msg = f"Закрывающая [{i}] образует пару с последней свободной открывающей [{j}]."
            else:
                msg = f"Слева от [{i}] нет свободной открывающей скобки. Эту закрывающую удаляем."
        self.note.configure(text=msg)
        self.draw()

    def draw(self):
        c = self.canvas
        c.delete("all")
        if not self.ready:
            return
        w, h = c.winfo_width(), c.winfo_height()
        if w < 100:
            return
        n = len(self.items)
        done = self.step == n
        i = None if done else (n-1-self.step if self.mode else self.step)
        j = -1 if done else self.links[i]
        if not done and not self.player.revealed:
            j = -1
        if not self.mode and not done and self.items[i] == "(":
            j = -1
        limit = max(5, (w-60)//66)
        start = min(max(0, (i or 0)-limit//2), max(0, n-limit))
        indices = list(range(start, min(start+limit, n)))
        if j >= 0 and j not in indices:
            if j < start:
                indices[:2] = [j, None]
            else:
                indices[-2:] = [None, j]
        title = ("Поиск справа налево" if self.mode else "Читаем скобки слева направо")
        if done:
            title = "Индексы в ответе" if self.mode else "Скобки без пары отмечены ×"
        c.create_text(w/2, h*.13, text=title, fill=INK, font=("Segoe UI", 14, "bold"))
        slot = min(74, (w-36)/max(1,len(indices)))
        xs = {}
        y = h*.54
        for k, idx in enumerate(indices):
            x = w/2 + (k-(len(indices)-1)/2)*slot
            if idx is None:
                c.create_text(x,y,text="…",fill=MUTED)
                continue
            xs[idx] = x
            deleted = not self.mode and self.links[idx] < 0 and (done or (idx < self.step + int(self.player.revealed) and self.items[idx] == ")"))
            color = BLUE if deleted else GOLD if idx == i else MINT if idx == j else "#dfd3e8"
            value = self.links[idx] if done and self.mode else self.items[idx]
            c.create_rectangle(x-slot*.43, y-21, x+slot*.43, y+21, fill=color, outline="")
            font_size = max(8, min(22, int(slot / max(2, len(str(value))))))
            c.create_text(x,y,text=value,fill=BG,font=("Consolas",-font_size,"bold"))
            c.create_text(x,y+34,text=f"[{idx}]",fill=MUTED,font=("Segoe UI",10))
            if deleted:
                c.create_text(x,y-33,text="×",fill=BLUE,font=("Segoe UI",16,"bold"))
        if i in xs and j in xs:
            c.create_line(xs[i],y-24,xs[i],y-46,xs[j],y-46,xs[j],y-24,
                          arrow="last", fill=MINT,width=2)
        if done and not self.mode:
            clean = self.cleaned
            shown = clean if len(clean)<=50 else clean[:47]+"…"
            c.create_text(w/2,h*.85,text="После удаления: "+(shown or "пустая строка"),
                          fill=MINT,font=("Consolas",14))


if __name__ == "__main__":
    root = tk.Tk()
    Lab(root)
    root.mainloop()
