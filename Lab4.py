"""Lab 4. Двоичное дерево поиска. Запуск: python Lab4_GUI/main.py"""
from dataclasses import dataclass
import random
import tkinter as tk
from tkinter import ttk
from pathlib import Path
import sys

# Прямой запуск main.py из папки любой лабораторной.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from workshop import BG, PANEL, INK, MUTED, MINT, GOLD, BLUE, Player, Feedback, banner, configure_workshop



@dataclass
class Node:
    value: int
    parent: int = -1
    depth: int = 0
    left: int = -1
    right: int = -1
    height: int = 1
    balanced: bool = True
    column: int = 0


def build_tree(values):
    tree = []
    for value in values:
        if not tree:
            tree.append(Node(value))
            continue
        i = 0
        while True:
            parent = tree[i]
            left = value < parent.value
            child = parent.left if left else parent.right
            if child == -1:
                if left:
                    parent.left = len(tree)
                else:
                    parent.right = len(tree)
                tree.append(Node(value, i, parent.depth + 1))
                break
            i = child

    # Симметричный обход даёт каждой вершине отдельное место по горизонтали.
    stack = []
    i = 0 if tree else -1
    column = 0
    while stack or i != -1:
        while i != -1:
            stack.append(i)
            i = tree[i].left
        i = stack.pop()
        tree[i].column = column
        column += 1
        i = tree[i].right

    # Родитель добавлен раньше детей. В обратном порядке их высоты уже известны.
    for node in reversed(tree):
        children = [tree[j] for j in (node.left, node.right) if j != -1]
        left, right = child_heights(tree, node)
        node.height = 1 + max(left, right)
        node.balanced = abs(left-right) <= 1 and all(child.balanced for child in children)
    return tree


def child_heights(tree, node):
    return tuple(tree[j].height if j != -1 else 0 for j in (node.left, node.right))


def single(node):
    return (node.left == -1) != (node.right == -1)


TASKS = ("Один ребёнок", "Баланс дерева")
EXAMPLES = ("8 4 12 2 6 10 5 0", "8 4 12 2 1 0")


class TreeLab:
    def __init__(self, root):
        root.title("Lab 4 · Двоичное дерево поиска")
        root.geometry("940x740")
        root.minsize(760, 680)
        root.configure(bg=BG)
        configure_workshop(root)
        body = tk.Frame(root, bg=BG, padx=22, pady=14)
        body.pack(fill="both", expand=True)
        banner(body, "Деревья")
        self.tabs = ttk.Notebook(body)
        self.tabs.pack(fill="x", pady=7)
        for task in TASKS:
            self.tabs.add(ttk.Frame(self.tabs), text=task)
        self.label(body, "Целые числа через пробел. Заверши последовательность нулём.", 11, MUTED).pack(anchor="w")
        row = tk.Frame(body, bg=BG)
        row.pack(fill="x", pady=5)
        self.input = tk.StringVar(value=EXAMPLES[0])
        entry = ttk.Entry(row, textvariable=self.input, font=("Consolas", 13))
        entry.pack(side="left", expand=True, fill="x", padx=(0, 7))
        area = tk.Frame(body, bg=BG)
        area.pack(fill="both", expand=True, pady=7)
        area.rowconfigure(0, weight=1)
        area.columnconfigure(0, weight=1)
        self.c = tk.Canvas(area, bg=PANEL, width=600, height=245, highlightthickness=0)
        self.c.grid(row=0, column=0, sticky="nsew")
        for orient, command, r, col, sticky in (
            ("horizontal", self.c.xview, 1, 0, "ew"), ("vertical", self.c.yview, 0, 1, "ns")):
            bar = ttk.Scrollbar(area, orient=orient, command=command)
            bar.grid(row=r, column=col, sticky=sticky)
            self.c.configure(**{("xscrollcommand" if r else "yscrollcommand"): bar.set})
        self.status = self.label(body, "", 10, MINT)
        self.status.pack(anchor="w")
        self.feedback = Feedback(body)
        self.note = self.feedback.note
        self.player = Player(body, row, self, self.randomize)
        out = tk.Frame(body, bg=BG)
        out.pack(fill="x", pady=(9, 0))
        self.label(out, "Ответ", 12, BLUE).pack(side="left", padx=(0, 8))
        self.answer = tk.StringVar()
        ttk.Entry(out, textvariable=self.answer, state="readonly").pack(side="left", expand=True, fill="x")
        self.tree = None
        self.input.trace_add("write", self.invalidate)
        self.c.bind("<Configure>", lambda e: self.draw())
        self.tabs.bind("<<NotebookTabChanged>>", lambda e: self.solve(self.player.game))
        entry.bind("<Return>", lambda e: self.solve())
        self.solve()

    def label(self, parent, text, size, color):
        return tk.Label(parent, text=text, bg=BG, fg=color, font=("Segoe UI", size))

    def randomize(self):
        game = self.player.game
        values = random.sample(range(1, 50), random.randint(5, 9))
        self.input.set(" ".join(map(str, values + [0])))
        self.solve(game)

    def invalidate(self, *_):
        self.tree = None
        self.c.delete("all")
        self.answer.set("")
        self.status.configure(text="")
        self.note.configure(text="Нажми «Применить», чтобы построить дерево.")
        self.player.clear()

    def solve(self, game=False):
        self.invalidate()
        try:
            values = list(map(int, self.input.get().split()))
        except ValueError:
            self.note.configure(text="Введи целые числа через пробел.")
            return
        if not values or values[-1] != 0 or 0 in values[:-1]:
            self.note.configure(text="Ноль обозначает конец ввода и должен стоять только последним.")
            return
        self.tree = build_tree(values[:-1])
        self.balance = self.tabs.index("current") == 1
        if self.balance:
            self.result = "YES" if not self.tree or self.tree[0].balanced else "NO"
        else:
            result = sorted(node.value for node in self.tree if single(node))
            self.result = " ".join(map(str, result))
        self.player.start(2*len(self.tree), game)

    def display_answer(self, result):
        self.answer.set(result)

    def question(self):
        node = self.tree[self.active]
        if self.step < len(self.tree):
            if node.parent == -1:
                return f"Куда поставить первое число {node.value}?", ("В корень", "К левому ребёнку"), 0
            parent = self.tree[node.parent]
            return (f"С какой стороны от {parent.value} добавить {node.value}?",
                    ("Слева", "Справа"), int(parent.right == self.active))
        if self.balance:
            return f"Сбалансировано ли всё поддерево вершины {node.value}?", ("Да", "Нет"), int(not node.balanced)
        return f"Сколько детей у вершины {node.value}?", ("0", "1", "2"), int(node.left >= 0) + int(node.right >= 0)

    def go(self, step):
        n = len(self.tree)
        self.step = max(0, min(2*n, step))
        self.active = None
        if self.step < n:
            self.active = self.step
            node = self.tree[self.active]
            if node.parent == -1:
                msg = f"Первое число {node.value} становится корнем."
            else:
                parent = self.tree[node.parent]
                side = "слева" if parent.left == self.active else "справа"
                sign = "<" if side == "слева" else "≥"
                msg = f"{node.value} {sign} {parent.value}. Добавляем {node.value} {side} от вершины {parent.value}."
            status = f"Строим дерево · вершина {self.step+1} из {n}"
        elif self.step < 2*n:
            k = self.step-n
            self.active = n-1-k if self.balance else k
            node = self.tree[self.active]
            status = f"Проверяем дерево · вершина {k+1} из {n}"
            if self.balance:
                a,b = child_heights(self.tree,node)
                diff = abs(a-b)
                verdict = ("Разница больше 1 — баланс нарушен." if diff>1 else
                           "Поддерево сбалансировано." if node.balanced else "Ниже уже есть нарушение.")
                msg = f"У вершины {node.value} высоты слева и справа: {a} и {b}. Разница {diff}. {verdict}"
            else:
                kids = [self.tree[i].value for i in (node.left,node.right) if i != -1]
                if len(kids)==1:
                    msg = f"У вершины {node.value} один ребёнок — {kids[0]}. Добавляем {node.value} в ответ."
                else:
                    msg = f"У вершины {node.value} детей: {len(kids)}. Пропускаем её."
        else:
            status = "Итог"
            if self.balance:
                msg = ("Для каждой вершины разница высот не больше 1. Ответ YES." if self.result=="YES"
                       else "Розовым отмечены вершины с разницей высот больше 1. Ответ NO.")
            else:
                msg = ("Мятным отмечены вершины с одним ребёнком. Ответ записан по возрастанию."
                       if self.result else "Вершин с одним ребёнком нет. Ответ пуст.")
        self.status.configure(text=status)
        self.note.configure(text=msg)
        self.draw()

    def draw(self):
        c = self.c
        c.delete("all")
        if self.tree is None:
            return
        tree = self.tree
        w,h = c.winfo_width(),c.winfo_height()
        spacing = max(72, max((len(str(node.value)) for node in tree), default=1)*10+20)
        width = max(w,len(tree)*spacing+30)
        height = max(h,80+70*max((node.depth for node in tree),default=0))
        c.configure(scrollregion=(0,0,width,height))
        if not tree:
            c.create_text(w/2,h/2,text="Пустое дерево",fill=MUTED,font=("Segoe UI",16))
            return
        count = min(self.step + int(self.player.revealed), len(tree))
        points = []
        for i in range(count):
            node = tree[i]
            x = (width-(len(tree)-1)*spacing)/2 + node.column*spacing
            y = 39+70*node.depth
            points.append((x,y))
            if node.parent >= 0:
                px,py = points[node.parent]
                c.create_line(px,py,x,y,fill=MUTED,width=2)
        for i,(x,y) in enumerate(points):
            node = tree[i]
            color = "#dccde4"
            if self.step >= len(tree):
                if self.balance:
                    a,b = child_heights(tree,node)
                    if abs(a-b)>1 and (self.active is None or i>=self.active):
                        color = BLUE
                elif single(node) and (self.active is None or i<=self.active):
                    color = MINT
            if self.active==i:
                color = GOLD
            half = max(21,len(str(node.value))*5+6)
            c.create_oval(x-half,y-21,x+half,y+21,fill=color,outline="")
            c.create_text(x,y,text=node.value,fill=BG,font=("Consolas",13,"bold"))
        if self.active is not None and self.active < count:
            x,y = points[self.active]
            if not c.canvasx(0)+22 <= x <= c.canvasx(w)-22:
                c.xview_moveto(max(0,(x-w/2)/width))
            if not c.canvasy(0)+22 <= y <= c.canvasy(h)-22:
                c.yview_moveto(max(0,(y-h/2)/height))


if __name__ == "__main__":
    root = tk.Tk()
    TreeLab(root)
    root.mainloop()
