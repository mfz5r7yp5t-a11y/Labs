"""Лабораторная 5. Запуск: python Lab5_GUI/main.py"""
import heapq
import math
import random
import tkinter as tk
from tkinter import ttk
from pathlib import Path
import sys

# Прямой запуск main.py из папки любой лабораторной.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from workshop import BG, PANEL, INK, MUTED, MINT, GOLD, BLUE, Player, Feedback, banner, configure_workshop

from tkinter.scrolledtext import ScrolledText

EXAMPLES = (
    "5 4 5 1\n1 2 3 4 5\n1 2 1\n2 3 10\n3 4 100\n4 5 100",
    "3 2\n1 2 1\n2 3 2",
)
TASKS = ("Доставка ЕГЭ", "Новая школа")


def parse(text, school):
    lines = text.strip().splitlines()
    def numbers(line, count, label):
        parts = line.split()
        if len(parts) != count:
            raise ValueError(f"{label}: нужно чисел — {count}.")
        try:
            return list(map(int, parts))
        except ValueError:
            raise ValueError(f"{label}: допустимы только целые числа.") from None

    header = numbers(lines[0] if lines else "", 2 if school else 4, "Первая строка")
    n, m = header[:2]
    if not ((1 if school else 2) <= n <= (100 if school else 1000)
            and (0 if school else 1) <= m <= 10000):
        raise ValueError("Проверь ограничения на количество вершин и дорог.")
    first = 1 if school else 2
    if len(lines) != first + m:
        raise ValueError(f"После заголовка и списка городов требуется {m} строк дорог."
                         if not school else f"После заголовка требуется {m} строк дорог.")
    capital, cities = None, []
    if not school:
        k, capital = header[2:]
        if not (1 <= k <= n and 1 <= capital <= n):
            raise ValueError("K и C должны быть в пределах от 1 до N.")
        cities = numbers(lines[1], k, "Список городов")
        if len(set(cities)) != k or any(not 1 <= c <= n for c in cities):
            raise ValueError("Укажи K разных номеров городов от 1 до N.")
    graph = [[] for _ in range(n+1)]
    for i, line in enumerate(lines[first:], first+1):
        a,b,w = numbers(line, 3, f"Строка {i}")
        if not (1 <= a <= n and 1 <= b <= n and (0 if school else 1) <= w <= 100):
            raise ValueError(f"Строка {i}: проверь номера пунктов и вес дороги.")
        graph[a].append((b,w))
        graph[b].append((a,w))
    return graph, capital, cities


def shortest(graph, source):
    dist = [math.inf] * len(graph)
    parent = [0] * len(graph)
    dist[source] = 0
    queue = [(0, source)]
    while queue:
        cost, a = heapq.heappop(queue)
        if cost != dist[a]:
            continue
        for b, weight in graph[a]:
            new = cost + weight
            if new < dist[b]:
                dist[b], parent[b] = new, a
                heapq.heappush(queue, (new,b))
    return dist, parent


def route(parent, end):
    path = []
    while end:
        path.append(end)
        end = parent[end]
    return path[::-1]


def solve(text, school):
    graph, capital, cities = parse(text, school)
    steps = []
    if not school:
        dist, parent = shortest(graph, capital)
        for c in sorted(cities, key=lambda city: (dist[city],city)):
            if dist[c] == math.inf:
                raise ValueError(f"До города {c} из столицы нет маршрута.")
            steps.append((capital,c,dist[c],parent,dist))
        return steps, "\n".join(f"{c} {d}" for _,c,d,_,_ in steps)
    for site in range(1,len(graph)):
        dist, parent = shortest(graph, site)
        far = max(range(1,len(graph)), key=dist.__getitem__)
        if dist[far] == math.inf:
            raise ValueError("Граф несвязный: ни с одной площадки нельзя добраться до всех остальных.")
        steps.append((site,far,dist[far],parent,dist))
    best = min(steps, key=lambda step: (step[2],step[0]))
    return steps, str(best[0])


def random_input(school):
    n = random.randint(4,8)
    edges = [(random.randrange(1,b), b) for b in range(2,n+1)]
    extra = [(a,b) for a in range(1,n) for b in range(a+1,n+1) if (a,b) not in edges]
    edges.extend(random.sample(extra, min(2,len(extra))))
    if school:
        lines = [f"{n} {len(edges)}"]
    else:
        cities = sorted(random.sample(range(1,n+1),random.randint(2,n)))
        lines = [f"{n} {len(edges)} {len(cities)} {random.randint(1,n)}",
                 " ".join(map(str,cities))]
    return "\n".join(lines + [f"{a} {b} {random.randint(int(not school),15)}" for a,b in edges])


class GraphLab:
    def __init__(self, root):
        root.title("Lab 5 · Дороги и маршруты")
        root.geometry("940x740")
        root.minsize(760, 680)
        configure_workshop(root)
        body = tk.Frame(root,bg=BG,padx=22,pady=12)
        body.pack(fill="both",expand=True)
        banner(body, "Дороги и маршруты")
        self.tabs = ttk.Notebook(body)
        self.tabs.pack(fill="x",pady=6)
        for task in TASKS:
            self.tabs.add(ttk.Frame(self.tabs),text=task)
        self.hint = self.label(body,"",10,MUTED)
        self.hint.pack(anchor="w")
        columns = tk.Frame(body,bg=BG)
        columns.pack(fill="x")
        for i, title in enumerate(("Ввод","Ответ")):
            columns.columnconfigure(i,weight=2-i)
            self.label(columns,title,11,BLUE).grid(row=0,column=i,sticky="w")
        self.input, self.output = [ScrolledText(columns,width=18,height=7,font=("Consolas",11),
                                                 wrap="none", bg=PANEL, fg=INK, insertbackground=INK) for _ in range(2)]
        for col, field in enumerate((self.input,self.output)):
            field.grid(row=1,column=col,sticky="ew",padx=(0,8))
        self.output.configure(state="disabled")
        actions = tk.Frame(body,bg=BG)
        actions.pack(fill="x",pady=7)
        self.canvas = tk.Canvas(body,bg=PANEL,height=165,highlightthickness=0)
        self.canvas.pack(fill="both",expand=True,pady=6)
        self.status = self.label(body,"",11,MINT)
        self.status.pack(anchor="w")
        self.feedback = Feedback(body)
        self.note = self.feedback.note
        self.player = Player(body, actions, self, lambda: self.load(random_input(self.mode)))
        self.mode = 0
        self.saved = list(EXAMPLES)
        self.steps = []
        self.tabs.bind("<<NotebookTabChanged>>",self.switch)
        self.input.bind("<<Modified>>",self.edited)
        self.canvas.bind("<Configure>",lambda e:self.draw())
        self.load(EXAMPLES[0])

    def label(self,parent,text,size,color):
        return tk.Label(parent,text=text,font=("Segoe UI",size),bg=BG,fg=color)

    def switch(self,event):
        mode = self.tabs.index("current")
        if mode != self.mode:
            self.saved[self.mode] = self.input.get("1.0","end-1c")
            self.mode = mode
            self.load(self.saved[mode])

    def load(self,text):
        game = self.player.game
        self.input.delete("1.0","end")
        self.input.insert("1.0",text)
        self.hint.configure(text=("Первая строка: N M K C. Вторая: номера городов. Затем дороги: начало, конец, время.",
                                  "Первая строка: N M. Затем дороги: начало, конец, длина.")[self.mode])
        self.solve(game)

    def clear(self):
        self.steps = []
        self.canvas.delete("all")
        self.status.configure(text="")
        self.write_answer("")
        self.player.clear()

    def edited(self,event):
        if self.input.edit_modified():
            self.input.edit_modified(False)
            self.clear()
            self.note.configure(text="Нажми «Применить», чтобы пересчитать маршруты.")

    def write_answer(self,value):
        self.output.configure(state="normal")
        self.output.delete("1.0","end")
        self.output.insert("1.0",value)
        self.output.configure(state="disabled")

    def solve(self, game=False):
        self.input.edit_modified(False)
        self.clear()
        try:
            self.steps,self.result = solve(self.input.get("1.0","end-1c"),self.mode)
        except ValueError as exc:
            self.note.configure(text=str(exc))
            return
        self.player.start(len(self.steps), game)

    def display_answer(self, result):
        self.write_answer(result)

    def question(self):
        start, end, cost, _, _ = self.steps[self.index]
        choices = sorted({max(0, cost-1), cost, cost+1, 0})
        question = (f"Сколько времени займёт маршрут из {start} в {end}?" if not self.mode else
                    f"Каково расстояние от площадки {start} до самой дальней площадки {end}?")
        return question, tuple(map(str, choices)), choices.index(cost)

    def go(self,index):
        self.index = max(0,min(len(self.steps),index))
        done = self.index == len(self.steps)
        if done:
            msg = ("Грузовики перечислены по времени прибытия. При равном времени — по номеру города."
                   if not self.mode else f"У площадки {self.result} наименьшее максимальное расстояние. При равенстве выбираем меньший номер.")
        else:
            start,end,d,_,_ = self.steps[self.index]
            msg = (f"Из столицы {start} в город {end}: минимальное время {d}."
                   if not self.mode else f"От площадки {start} до самой дальней площадки {end} — {d}. Сравниваем этот максимум с другими.")
        self.status.configure(text="Итог" if done else f"Шаг {self.index+1} из {len(self.steps)}")
        self.note.configure(text=msg)
        self.draw()

    def draw(self):
        c = self.canvas
        c.delete("all")
        if not self.steps:
            return
        w,h = c.winfo_width(),c.winfo_height()
        if w<100:
            return
        index = self.index
        if index == len(self.steps):
            index = int(self.result)-1 if self.mode else index-1
        start,end,cost,parent,dist = self.steps[index]
        path = route(parent,end)
        title = "До самой дальней площадки" if self.mode else "Кратчайший маршрут грузовика"
        c.create_text(w/2,h*.20,text=title,fill=INK,font=("Segoe UI",15,"bold"))
        cap = max(5,(w-40)//72)
        skipped = 0
        if len(path)>cap:
            left = cap//2
            tail = path[-(cap-left-1):]
            skipped = dist[tail[0]] - dist[path[left-1]]
            path = path[:left]+[None]+tail
        slot = min(105,(w-30)/len(path))
        xs = [w/2 + (i-(len(path)-1)/2)*slot for i in range(len(path))]
        y = h*.54
        for i in range(1,len(path)):
            a,b = path[i-1:i+1]
            c.create_line(xs[i-1]+21,y,xs[i]-22,y,fill=MUTED,arrow="last",
                          dash=(3,3) if None in (a,b) else ())
            if None not in (a,b):
                c.create_text((xs[i-1]+xs[i])/2,y-14,text=dist[b]-dist[a],fill=GOLD)
        for x,node in zip(xs,path):
            if node is None:
                c.create_text(x,y,text="…",fill=INK,font=("Segoe UI",15))
                c.create_text(x,y-24,text=f"сумма {skipped}",fill=GOLD)
                continue
            c.create_oval(x-21,y-21,x+21,y+21,fill=MINT if node==start else GOLD if node==end else MUTED,outline="")
            c.create_text(x,y,text=node,fill=BG,font=("Consolas",13,"bold"))
        if not self.player.revealed and self.index < len(self.steps):
            return
        c.create_text(w/2,h*.84,text=("Расстояние" if self.mode else "Время в пути")+f" · {cost}",
                      fill=MINT,font=("Segoe UI",12))


if __name__ == "__main__":
    root = tk.Tk()
    GraphLab(root)
    root.mainloop()
