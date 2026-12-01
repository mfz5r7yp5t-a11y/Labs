"""Мастерская сортировок. Запуск: python Lab1_GUI/main.py."""
from dataclasses import dataclass
import math
import random
import time
import tkinter as tk
from tkinter import ttk


@dataclass
class Move:
    before: tuple
    after: tuple
    marks: tuple
    question: str
    choices: tuple
    answer: int
    explanation: str
    lanes: tuple = ()
    pivot: int = 0


METHODS = {
    "Пузырьковая": "Сравниваем соседей и двигаем большие числа вправо.",
    "Слиянием": "Делим ряд пополам и собираем две упорядоченные группы в одну.",
    "Быстрая": "Берём число-опору и делим остальные числа на три группы.",
}


def trace(values, method):
    """Каждое число имеет свой номер, поэтому повторы движутся независимо."""
    row = list(range(len(values)))
    moves = []

    def store(start, group, result, marks, question, choices, answer, explanation,
              lanes=(), pivot=0):
        moves.append(Move(tuple(group), tuple(result), tuple(marks), question,
                          choices, answer, explanation, lanes, pivot))
        row[start:start + len(group)] = result

    def merge(start, end):
        if end - start < 2:
            return
        mid = (start + end) // 2
        merge(start, mid)
        merge(mid, end)
        left, right = row[start:mid], row[mid:end]
        picked = []
        while left and right:
            a, b = left[0], right[0]
            before = picked + left + right
            lanes = tuple(picked), tuple(left), tuple(right)
            answer = int(values[a] >= values[b])
            item = (left, right)[answer].pop(0)
            picked.append(item)
            tail = left + right
            side = ("левой", "правой")[answer]
            destination = f"в ячейку [{len(picked) - 1}]"
            if values[a] == values[b]:
                explanation = f"Оба числа равны {values[a]}. При равенстве берём число справа и ставим {destination}."
            else:
                larger = max(values[a], values[b])
                explanation = f"{values[item]} меньше {larger}, поэтому ставим {values[item]} из {side} группы {destination}."
            store(start, before, picked + tail, (a, b), f"Какое из двух выделенных чисел поставить в ячейку [{len(picked) - 1}]?",
                  (f"Левое · {values[a]}", f"Правое · {values[b]}"), answer,
                  explanation, lanes)

    def quick(start, end):
        if end - start < 2:
            return
        group = row[start:end]
        pivot = values[group[len(group) // 2]]
        bins = [[], [], []]
        for index, item in enumerate(group):
            rest = group[index:]
            lanes = (tuple(rest), *(tuple(bucket) for bucket in bins))
            before = bins[0] + bins[1] + bins[2] + rest
            value = values[item]
            answer = 0 if value < pivot else 2 if value > pivot else 1
            bins[answer].append(item)
            after = bins[0] + bins[1] + bins[2] + rest[1:]
            words = ("меньше", "равно", "больше")
            store(start, before, after, (item,), f"В какую группу отправится {value}?",
                  ("Меньше опоры", "Равно опоре", "Больше опоры"), answer,
                  f"{value} {words[answer]} {pivot}.", lanes, pivot)
        quick(start, start + len(bins[0]))
        quick(end - len(bins[2]), end)

    goal = sorted(values)
    if list(values) != goal:
        if method == "Слиянием":
            merge(0, len(row))
        elif method == "Быстрая":
            quick(0, len(row))
        else:
            for end in range(len(row) - 1, 0, -1):
                for i in range(end):
                    a, b = row[i:i + 2]
                    answer = int(values[a] <= values[b])
                    explanation = (f"{values[a]} больше {values[b]}. Меняем соседей."
                                   if answer == 0 else f"{values[a]} меньше {values[b]}. Оставляем соседей на местах.")
                    if values[a] == values[b]:
                        explanation = f"Оба числа равны {values[a]}. Оставляем соседей на местах."
                    before = row.copy()
                    after = before.copy()
                    if answer == 0:
                        after[i:i + 2] = b, a
                    store(0, before, after, (a, b), "Поменять выделенных соседей?",
                          ("Поменять", "Оставить"), answer, explanation)
                    if [values[item] for item in row] == goal:
                        return moves, row
    return moves, row


BG, PANEL, INK, MUTED = "#180f28", "#281937", "#fff4ef", "#d9bedb"
MINT, GOLD, BLUE = "#67efd5", "#ffbd78", "#f49bdb"


def draw_sunset(canvas, width):
    """Панорама набережной, масштабируемая по ширине окна."""
    canvas.delete("all")
    height = 100
    colors = [(44, 25, 79), (169, 55, 118), (255, 150, 101)]
    for y in range(height):
        section = int(y >= 50)
        t = (y % 50) / 49
        rgb = tuple(round(a + (b-a)*t) for a, b in zip(colors[section], colors[section+1]))
        canvas.create_line(0, y, width, y, fill="#%02x%02x%02x" % rgb)
    sun = width * .77
    canvas.create_oval(sun-32, 19, sun+32, 83, fill="#ffda98", outline="")
    for y in (57, 65, 73):
        half = math.sqrt(32**2 - (y-51)**2)
        canvas.create_line(sun-half, y, sun+half, y, fill="#ed887f", width=2)
    shore = "#311d43"
    for i, top in enumerate((78, 66, 71, 46, 60, 68, 55, 76, 72, 61)):
        x = width - 230 + i*24
        canvas.create_rectangle(x, top, x+20, 94, fill=shore, outline="")
        for wy in range(top+6, 84, 9):
            canvas.create_line(x+4, wy, x+9, wy, fill="#c07691")
    for x, y, scale in ((width-48, 22, 1), (width-120, 41, .73)):
        canvas.create_polygon(x, y, x+2, y, x+17*scale, 95, x+10*scale, 95,
                              smooth=False, fill=BG)
        for dx, dy in ((-39, 4), (-31, -12), (-20, 23), (18, -14), (37, 1), (28, 19)):
            canvas.create_polygon(x, y, x+dx*.48*scale, y+(dy*.45-13)*scale,
                                  x+dx*scale, y+dy*scale, x+dx*.52*scale,
                                  y+(dy*.45-5)*scale, smooth=True, fill=BG)
    canvas.create_rectangle(0, 91, width, 100, fill=BG, outline="")
    canvas.create_line(0, 92, width, 92, fill="#ff87ab")
    # Тёмная вывеска сохраняет контраст заголовка на фоне заката.
    edge = min(420, width*.62)
    canvas.create_polygon(0, 0, edge+35, 0, edge-12, 91, 0, 91, fill="#2b183a")
    canvas.create_line(edge+36, 0, edge-11, 91, fill="#ff8abd", width=2)
    canvas.create_text(17, 45, text="Сортировка", anchor="w", fill=INK,
                       font=("Segoe UI", -32, "bold italic"))


class Workshop:
    def __init__(self, root):
        self.root = root
        root.title("Lab 1 · Сортировки")
        root.configure(bg=BG)
        root.minsize(720, 575)
        root.geometry("920x660")
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("TButton", background="#513052", foreground=INK,
                        borderwidth=0, padding=(13, 8), font=("Segoe UI", 10))
        style.map("TButton", background=[("active", "#74466b"), ("disabled", PANEL)],
                  foreground=[("disabled", MUTED)])
        style.configure("Accent.TButton", background=MINT, foreground=BG)
        style.map("Accent.TButton", background=[("active", "#a0ffe7")])
        style.configure("TCombobox", padding=5)
        style.configure("TEntry", padding=6, fieldbackground="#35223f", foreground=INK,
                        insertcolor=INK)

        self.body = tk.Frame(root, bg=BG, padx=24, pady=16)
        self.body.pack(fill="both", expand=True)
        banner = tk.Canvas(self.body, height=100, bg=BG, highlightthickness=0)
        banner.pack(fill="x")
        banner.bind("<Configure>", lambda event: draw_sunset(banner, event.width))
        toolbar = tk.Frame(self.body, bg=BG)
        toolbar.pack(fill="x", pady=(12, 5))
        self.method = ttk.Combobox(toolbar, values=list(METHODS), state="readonly", width=17)
        self.method.current(0)
        self.method.pack(side="left")
        self.method.bind("<<ComboboxSelected>>", lambda event: self.start())
        self.entry = ttk.Entry(toolbar, width=25)
        self.entry.insert(0, "5 2 7 3 1")
        self.entry.pack(side="left", padx=8)
        self.entry.bind("<Return>", lambda event: self.start())
        self.button(toolbar, "Применить", self.start)
        self.button(toolbar, "Случайные", self.shuffle)
        self.button(toolbar, "Предскажи ход", lambda: self.start(True), accent=True, side="right")

        self.status = self.label(self.body, "", 10, MINT)
        self.status.pack(anchor="w", pady=(8, 5))
        self.board = tk.Canvas(self.body, bg=PANEL, highlightthickness=0, height=270)
        self.board.pack(fill="both", expand=True)
        self.board.bind("<Configure>", lambda event: self.paint())
        self.prompt = self.label(self.body, "", 15, INK, bold=True)
        self.prompt.pack(anchor="w", pady=(9, 2))
        feedback_row = tk.Frame(self.body, bg=BG)
        feedback_row.pack(fill="x")
        self.wrong_label = self.label(feedback_row, "Неверно", 11, "#ff8585", bold=True)
        self.note = self.label(feedback_row, "", 11, MUTED)
        self.note.configure(wraplength=640, justify="left")
        self.note.pack(side="left", anchor="n")
        self.controls = tk.Frame(self.body, bg=BG)
        self.controls.pack(fill="x", pady=(10, 0))
        self.timer = None
        self.start()

    def label(self, parent, text, size, color, bold=False):
        return tk.Label(parent, text=text, bg=BG, fg=color, anchor="w",
                        font=("Segoe UI", size, "bold" if bold else "normal"))

    def button(self, parent, text, action, accent=False, side="left"):
        widget = ttk.Button(parent, text=text, command=action,
                            style="Accent.TButton" if accent else "TButton")
        widget.pack(side=side, padx=(0, 7))
        return widget

    def shuffle(self):
        self.entry.delete(0, "end")
        self.entry.insert(0, " ".join(map(str, random.sample(range(1, 20), 7))))
        self.start()

    def start(self, game=False):
        if self.timer is not None:
            self.root.after_cancel(self.timer)
        self.timer = None
        self.game = game
        self.index = self.score = 0
        self.wrong = False
        self.revealed = self.animating = self.auto = False
        self.feedback = ""
        self.progress = 0
        self.valid = False
        try:
            self.values = list(map(int, self.entry.get().split()))
            if not 1 <= len(self.values) <= 10 or any(abs(v) > 99 for v in self.values):
                raise ValueError
        except ValueError:
            self.update_view()
            return
        self.valid = True
        self.name = self.method.get()
        self.moves, self.result = trace(self.values, self.name)
        self.update_view()

    def update_view(self):
        self.wrong_label.pack_forget()
        for widget in self.controls.winfo_children():
            widget.destroy()
        if not self.valid:
            self.status.configure(text="Ввод чисел")
            self.prompt.configure(text="Проверь числа")
            self.note.configure(text="Введи от 1 до 10 целых чисел от −99 до 99 через пробел.")
        elif self.index == len(self.moves):
            self.status.configure(text=self.name)
            self.prompt.configure(text="Ряд отсортирован!")
            self.note.configure(text=f"Верных ответов: {self.score} из {len(self.moves)}."
                                if self.game and self.moves else "Числа стоят от меньшего к большему.")
            self.button(self.controls, "Сначала", lambda: self.start(self.game))
            if self.game:
                self.button(self.controls, "К просмотру", self.start)
        else:
            mode = "Игра" if self.game else "Просмотр"
            self.status.configure(text=f"{mode}   /   {self.name}   /   Ход {self.index + 1} из {len(self.moves)}")
            move = self.moves[self.index]
            merge_preview = not self.game and self.name == "Слиянием"
            title = "Слияние двух групп" if merge_preview else move.question
            self.prompt.configure(text=title)
            if self.revealed and self.wrong:
                self.wrong_label.pack(side="left", anchor="n", before=self.note, padx=(0, 5))
            self.note.configure(text=move.explanation if merge_preview else self.feedback or METHODS[self.name])
            if self.game and not self.revealed:
                for i, choice in enumerate(move.choices):
                    self.button(self.controls, choice, lambda i=i: self.reveal(i))
            elif not self.animating:
                if not self.game and self.index and not self.auto:
                    self.button(self.controls, "← Назад", self.back)
                if not self.auto:
                    action = self.advance if self.revealed else self.reveal
                    self.button(self.controls, "Дальше →" if self.revealed else "Показать ход",
                                action, accent=True)
            if self.game:
                self.button(self.controls, "К просмотру", self.start, side="right")
            else:
                self.button(self.controls, "Пауза" if self.auto else "Автопоказ", self.toggle,
                            side="right")
        self.paint()

    def toggle(self):
        self.auto = not self.auto
        if not self.animating:
            if self.timer is not None:
                self.root.after_cancel(self.timer)
                self.timer = None
            if self.auto:
                self.schedule()
        self.update_view()

    def schedule(self):
        action = self.advance if self.revealed else self.reveal
        self.timer = self.root.after(850, action)

    def back(self):
        self.index -= 1
        self.revealed = False
        self.feedback = ""
        self.progress = 0
        self.update_view()

    def advance(self):
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None
        self.index += 1
        self.revealed = False
        self.feedback = ""
        self.progress = 0
        self.update_view()
        if self.auto and self.index < len(self.moves):
            self.schedule()

    def reveal(self, pick=None):
        self.timer = None
        move = self.moves[self.index]
        if self.game:
            self.score += int(pick == move.answer)
            self.wrong = pick != move.answer
            self.feedback = "" if self.wrong else "Верно! "
        self.feedback += move.explanation
        self.revealed = self.animating = True
        self.update_view()
        started = time.monotonic()

        duration = .72
        if self.name == "Слиянием":
            duration = .85 * len(self.merge_order(move))

        def tick():
            self.progress = min(1, (time.monotonic() - started) / duration)
            if self.progress < 1:
                self.paint()
                self.timer = self.root.after(16, tick)
            else:
                self.timer = None
                self.animating = False
                self.update_view()
                if self.auto or (self.game and self.index + 1 == len(self.moves)):
                    self.schedule()

        tick()

    @staticmethod
    def merge_order(move):
        _, left, right = move.lanes
        groups = left, right
        chosen = groups[move.answer]
        return chosen[:1] + (groups[1-move.answer] if len(chosen) == 1 else ())

    def paint_merge(self, move, w, h):
        board = self.board
        picked, left, right = move.lanes
        order = self.merge_order(move)
        count = len(move.before)
        slot = (w-42) / count
        radius = min(32, slot*.41, h*.105)
        colors = (MINT, BLUE)
        positions = {}
        fills = {}
        targets = {}
        elapsed = self.progress * len(order)
        active = min(int(elapsed), len(order)-1)
        moving = order[active]
        next_slot = len(picked) + active
        landed = self.progress == 1

        def text(x, y, value, color, size):
            board.create_text(x, y, text=value, fill=color, font=("Segoe UI", -size, "bold"))

        for side, group in enumerate((left, right)):
            x0, x1 = side*w/2 + 8, (side+1)*w/2 - 8
            board.create_rectangle(x0, 6, x1, h*.45, fill="#35203f", outline="")
            text((x0+x1)/2, h*.105, ("Левая группа", "Правая группа")[side], colors[side], 18)
            capacity = (count//2, count-count//2)[side]
            step = (x1-x0-12)/capacity
            radius = min(radius, step*.41)
            for i, item in enumerate(group, capacity-len(group)):
                positions[item] = (x0+6+(i+.5)*step, h*.30)
                fills[item] = colors[side]

        if not self.revealed and self.game:
            hint = "Сравни первые числа в группах. Меньшее идёт вниз."
        elif landed and len(order)>1:
            hint = "Одна группа закончилась. Остаток перенесён по порядку."
        elif active:
            hint = f"Одна группа пуста. Переносим {self.values[moving]} в ячейку [{next_slot}]."
        else:
            hint = f"Из {('левой', 'правой')[move.answer]} группы: {self.values[moving]} → ячейка [{next_slot}]."
        text(w/2, h*.525, hint, INK, 17)
        text(w/2, h*.645, "Общий ряд · индексы", MINT, 18)
        for i, item in enumerate(move.after):
            x, y = 21+(i+.5)*slot, h*.81
            targets[item] = x, y
            selected = i == next_slot and not landed
            board.create_oval(x-radius,y-radius,x+radius,y+radius,fill="#35253e",
                              outline=GOLD if selected else "#70576e", width=3 if selected else 1)
            text(x, h*.95, f"[{i}]", GOLD if selected else MUTED, 14)
        for item in picked:
            positions[item] = targets[item]
            fills[item] = MINT
        if self.revealed:
            for i, item in enumerate(order):
                fraction = min(1, max(0, elapsed-i))
                f = (1-math.cos(math.pi*fraction))/2
                x, y = positions[item]
                tx, ty = targets[item]
                positions[item] = (x+(tx-x)*f, y+(ty-y)*f)
        highlights = (moving,) if self.revealed else move.marks
        for item in sorted(positions, key=lambda token: token in highlights):
            x, y = positions[item]
            board.create_oval(x-radius,y-radius,x+radius,y+radius,fill=fills[item],
                              outline=INK if item in highlights else "", width=3)
            text(x, y, self.values[item], BG, int(radius*.9))

    def paint(self):
        canvas = self.board
        canvas.delete("all")
        if not self.valid:
            return
        w, h = canvas.winfo_width(), canvas.winfo_height()
        if min(w, h) < 100:
            return

        def line(items, x0, x1, y):
            return {item: (x0 + (i + .5) * (x1 - x0) / len(items), y)
                    for i, item in enumerate(items)}

        def caption(x, y, text, color=MUTED):
            canvas.create_text(x, y, text=text, fill=color, font=("Segoe UI", -19, "bold"))

        if self.index == len(self.moves):
            before = after = line(self.result, 18, w-18, h*.53)
            marks = ()
            colors = {}
        else:
            move = self.moves[self.index]
            marks = move.marks
            colors = {}
            if not move.lanes:
                caption(w/2, h*.18, "Сравниваем числа в обводке", GOLD)
                before = line(move.before, 18, w-18, h*.52)
                after = line(move.after, 18, w-18, h*.52)
            elif self.name == "Слиянием":
                self.paint_merge(move, w, h)
                return
            else:
                pending, *bins = move.lanes
                caption(w/2, h*.12, f"Опора  {move.pivot}", GOLD)
                before = line(pending, 18, w-18, h*.32)
                after = before.copy()
                for lane, (items, color, title) in enumerate(zip(
                        bins, (BLUE, GOLD, MINT), ("Меньше", "Равно", "Больше"))):
                    x = lane*w/3
                    canvas.create_rectangle(x+7, h*.50, x+w/3-7, h-9,
                                            fill="#3a2449", outline="")
                    caption(x+w/6, h*.57, f"{title} {move.pivot}", color)
                    added = (*items, marks[0]) if lane == move.answer else items
                    # Two rows keep long groups readable.
                    def zone(tokens):
                        return {**line(tokens[:5], x+10, x+w/3-10, h*.73),
                                **line(tokens[5:], x+10, x+w/3-10, h*.88)}
                    before.update(zone(items))
                    after.update(zone(added))
                    colors.update(dict.fromkeys(items, color))
                    if self.revealed:
                        colors.update(dict.fromkeys(added, color))

        f = (1 - math.cos(math.pi*self.progress)) / 2
        # Keep a gap between tokens even in a crowded quicksort bucket.
        radius = min(36, int(h * .14))
        for layout in (before, after):
            points = list(layout.values())
            for i, point in enumerate(points):
                for neighbor in points[:i]:
                    distance = math.hypot(point[0]-neighbor[0], point[1]-neighbor[1])
                    radius = min(radius, int((distance - 8) / 2))
        if self.name == "Быстрая" and self.index < len(self.moves):
            radius = min(radius, int(h * .12) - 10)
        number_size = min(32, max(12, int(radius * .88)))
        for item, (x, y) in before.items():
            end_x, end_y = after[item]
            arc = 0
            if end_x != x or end_y != y:
                arc = (36 if end_x > x else -36) if not self.moves[self.index].lanes else 14
            x += (end_x - x)*f
            y += (end_y - y)*f - arc*math.sin(math.pi*f)
            color = colors.get(item, GOLD if item in marks else MINT)
            if item in marks:
                ring = radius + 3
                canvas.create_oval(x-ring, y-ring, x+ring, y+ring, outline=INK, width=2)
            canvas.create_oval(x-radius, y-radius, x+radius, y+radius, fill=color, outline="")
            canvas.create_text(x, y, text=self.values[item], fill=BG,
                               font=("Segoe UI", -number_size, "bold"))


if __name__ == "__main__":
    window = tk.Tk()
    Workshop(window)
    window.mainloop()
