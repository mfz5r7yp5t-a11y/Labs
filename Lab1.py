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



def numbers(data):
    if not data.strip():
        raise ValueError("Введите целые числа через пробел.")
    try:
        return list(map(int, data.split()))
    except ValueError:
        raise ValueError("Введите целые числа через пробел.") from None


def sort_numbers(values, mode):
    if len(values) < 2:
        return values
    if mode == 0:
        for end in range(len(values)-1, 0, -1):
            swapped = False
            for i in range(end):
                if values[i] > values[i+1]:
                    values[i], values[i+1] = values[i+1], values[i]
                    swapped = True
            if not swapped:
                break
        return values
    if mode == 2:
        groups = [values]
        result = []
        while groups:
            group = groups.pop()
            if isinstance(group, tuple):
                result.extend(group)
                continue
            if not group:
                continue
            pivot = group[len(group)//2]
            groups.extend(([x for x in group if x > pivot],
                           tuple(x for x in group if x == pivot),
                           [x for x in group if x < pivot]))
        return result
    mid = len(values)//2
    left = sort_numbers(values[:mid], mode)
    right = sort_numbers(values[mid:], mode)
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    return merged + left[i:] + right[j:]


def solve(mode, data):
    return " ".join(map(str, sort_numbers(numbers(data), mode)))


TASKS = ('Пузырьковая', 'Слиянием', 'Быстрая')
HINTS = ('Введите целые числа через пробел.', 'Введите целые числа через пробел.', 'Введите целые числа через пробел.')

def main():
    root = tk.Tk()
    root.title("Lab 1 · Сортировки")
    root.geometry("840x540")
    root.minsize(580, 420)
    root.configure(bg=BG)
    configure_workshop(root)

    body = tk.Frame(root, bg=BG, padx=22, pady=14)
    body.pack(fill="both", expand=True)
    banner(body, "Сортировки")
    hint = tk.StringVar()
    tk.Label(body, textvariable=hint, justify="left", bg=BG, fg=MUTED,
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
            answer = solve(selected_task, data)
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
    for title in TASKS:
        tasks.add(ttk.Frame(tasks), text=title)
    drafts = [""] * len(tasks.tabs())
    selected_task = None

    def select_task(event=None):
        nonlocal selected_task
        selected = tasks.index("current")
        if selected == selected_task:
            return
        if selected_task is not None:
            drafts[selected_task] = source.get("1.0", "end-1c")
        selected_task = selected
        hint.set(HINTS[selected])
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
