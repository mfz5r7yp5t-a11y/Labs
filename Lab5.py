"""Лабораторная работа 5. Дороги и маршруты."""
import heapq
import math
import tkinter as tk
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText

BG, PANEL, INK, MUTED = "#180f28", "#281937", "#fff4ef", "#d9bedb"
MINT, GOLD, BLUE = "#67efd5", "#ffbd78", "#f49bdb"


def draw_sunset(canvas, width, title):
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
    canvas.create_text(17, 45, text=title, anchor="w", fill=INK,
                       font=("Segoe UI", -32, "bold italic"))



def configure_workshop(root):
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("TButton", background="#513052", foreground=INK,
            borderwidth=0, padding=(13, 8), font=("Segoe UI", 10))
    style.map("TButton", background=[("active", "#74466b"), ("disabled", PANEL)],
          foreground=[("disabled", MUTED)])
    style.configure("Run.TButton", background=MINT, foreground=BG)
    style.map("Run.TButton", background=[("active", "#a0ffe7")])
    style.configure("TCombobox", padding=5)
    style.configure("TEntry", padding=6, fieldbackground="#35223f", foreground=INK,
            insertcolor=INK)

    style.map("TEntry", fieldbackground=[("readonly", PANEL)], foreground=[("readonly", INK)])
    style.configure("TNotebook", background=BG, borderwidth=0)
    style.configure("TNotebook.Tab", background=PANEL, foreground=MUTED, padding=(14, 6))
    style.map("TNotebook.Tab", background=[("selected", "#513052")], foreground=[("selected", INK)])


def banner(parent, title):
    canvas = tk.Canvas(parent, height=100, bg=BG, highlightthickness=0)
    canvas.pack(fill="x")
    canvas.bind("<Configure>", lambda event: draw_sunset(canvas, event.width, title))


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


def distances(graph, start):
    times = [math.inf] * len(graph)
    times[start] = 0
    queue = [(0, start)]
    while queue:
        time, vertex = heapq.heappop(queue)
        if time != times[vertex]:
            continue
        for neighbor, weight in graph[vertex]:
            arrival = time + weight
            if arrival < times[neighbor]:
                times[neighbor] = arrival
                heapq.heappush(queue, (arrival, neighbor))
    return times


def solve(text):
    lines = text.strip().splitlines()
    if not lines or len(lines[0].split()) not in (2, 4):
        raise ValueError("В первой строке укажите N M K C для ЕГЭ или N M для школы.")
    school = len(lines[0].split()) == 2
    graph, capital, cities = parse(text, school)

    if school:
        def longest_trip(site):
            return max(distances(graph, site)[1:])

        sites = range(1, len(graph))
        time, site = min((longest_trip(site), site) for site in sites)
        return str(site)

    times = distances(graph, capital)
    for city in cities:
        if times[city] == math.inf:
            raise ValueError(f"До города {city} из столицы нет маршрута.")
    cities.sort(key=lambda city: (times[city], city))
    return "\n".join(f"{city} {times[city]}" for city in cities)


def main():
    root = tk.Tk()
    root.title("Lab 5 · Дороги и маршруты")
    root.geometry("840x540")
    root.minsize(580, 420)
    root.configure(bg=BG)
    configure_workshop(root)

    body = tk.Frame(root, bg=BG, padx=22, pady=14)
    body.pack(fill="both", expand=True)
    banner(body, "Дороги и маршруты")
    hint = ("ЕГЭ: в первой строке N M K C, во второй — номера городов.\n"
            "Новая школа: в первой строке N M.\n"
            "Далее каждая дорога задаётся тремя числами: откуда, куда, время.")
    tk.Label(body, text=hint, justify="left", bg=BG, fg=MUTED,
             font=("Segoe UI", 10)).pack(anchor="w", pady=10)

    fields = tk.Frame(body, bg=BG)
    fields.pack(fill="both", expand=True)
    fields.columnconfigure(0, weight=3)
    fields.columnconfigure(1, weight=2)
    fields.rowconfigure(1, weight=1)

    def text_field(column, title, state, padding):
        tk.Label(fields, text=title, bg=BG, fg=BLUE, font=("Segoe UI", 11, "bold")
                 ).grid(row=0, column=column, sticky="w", padx=padding, pady=(0, 4))
        field = ScrolledText(fields, width=1, height=6, state=state,
                             font=("Consolas", 12), bg=PANEL, fg=INK,
                             insertbackground=MINT, padx=8, pady=8,
                             relief="flat", wrap="word")
        field.grid(row=1, column=column, sticky="nsew", padx=padding)
        menu = tk.Menu(field, tearoff=False)
        menu.add_command(label="Копировать", accelerator="Ctrl+C",
                         command=lambda: field.event_generate("<<Copy>>"))
        if state == "normal":
            menu.add_command(label="Вставить", accelerator="Ctrl+V",
                             command=lambda: field.event_generate("<<Paste>>"))

        def show_menu(event):
            field.focus_set()
            menu.entryconfigure(0, state="normal" if field.tag_ranges("sel") else "disabled")
            menu.tk_popup(event.x_root, event.y_root)

        def shortcut(event):
            action = {67: "<<Copy>>", 86: "<<Paste>>"}.get(event.keycode)
            if action and (action == "<<Copy>>" or state == "normal"):
                field.event_generate(action)
                return "break"

        field.bind("<Button-3>", show_menu)
        if field.tk.call("tk", "windowingsystem") == "win32":
            field.bind("<Control-KeyPress>", shortcut)
        return field

    source = text_field(0, "Ввод", "normal", (0, 8))
    result = text_field(1, "Ответ", "disabled", (8, 0))

    def calculate():
        try:
            data = source.get("1.0", "end-1c")
            lines = data.strip().splitlines()
            count = 4 if previous == 0 else 2
            if not lines or len(lines[0].split()) != count:
                raise ValueError(f"В первой строке должно быть {count} числа.")
            answer = solve(data)
            color = INK
        except ValueError as error:
            answer = f"Ошибка ввода: {error}"
            color = "#ff8585"
        result.configure(state="normal", fg=color)
        result.delete("1.0", "end")
        result.insert("1.0", answer)
        result.configure(state="disabled")

    ttk.Button(body, text="Рассчитать", style="Run.TButton",
               command=calculate).pack(anchor="w", pady=(12, 0))
    tasks = ttk.Notebook(body)
    tasks.pack(fill="x", before=fields, pady=(0, 6))
    for title in ("ЕГЭ", "Развиваем инфраструктуру"):
        tasks.add(ttk.Frame(tasks), text=title)
    drafts = [""] * len(tasks.tabs())
    previous = None

    def select_task(event=None):
        nonlocal previous
        selected = tasks.index("current")
        if selected == previous:
            return
        if previous is not None:
            drafts[previous] = source.get("1.0", "end-1c")
        previous = selected
        source.delete("1.0", "end")
        source.insert("1.0", drafts[selected])
        result.configure(state="normal")
        result.delete("1.0", "end")
        result.configure(state="disabled")

    tasks.bind("<<NotebookTabChanged>>", select_task)
    select_task()
    source.focus_set()
    root.mainloop()


if __name__ == "__main__":
    main()
