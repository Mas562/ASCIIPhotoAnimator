import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import math
import time
import threading

class ASCIIAnimator:
    def __init__(self, root):
        self.root = root
        self.root.title("✨ ASCII Photo Animator")
        self.root.geometry("800x600")
        self.ascii_art = []
        self.is_playing = False
        self.effect = "fire"  # fire, wave, wind

        # Стиль
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton", font=("Consolas", 10), padding=6)
        style.configure("Header.TLabel", font=("Segoe UI", 16, "bold"))

        # Заголовок
        ttk.Label(root, text="✨ ASCII Photo Animator", style="Header.TLabel").pack(pady=10)

        # Загрузка
        load_frame = ttk.Frame(root)
        load_frame.pack(pady=10)
        ttk.Button(load_frame, text="📂 Загрузить ASCII-фото (.txt)", command=self.load_ascii).pack()

        self.file_label = ttk.Label(root, text="Файл не загружен", foreground="#6b7280")
        self.file_label.pack()

        # Выбор эффекта
        effect_frame = ttk.Frame(root)
        effect_frame.pack(pady=10)
        ttk.Label(effect_frame, text="Эффект:").pack(side=tk.LEFT)
        self.effect_var = tk.StringVar(value="Огонь")
        effect_menu = ttk.Combobox(effect_frame, textvariable=self.effect_var,
                                  values=["Огонь", "Волны", "Ветер"], state="readonly", width=15)
        effect_menu.pack(side=tk.LEFT, padx=(10, 0))
        effect_menu.bind("<<ComboboxSelected>>", self.on_effect_change)

        # Кнопка воспроизведения
        self.play_btn = ttk.Button(root, text="▶️ Анимировать", command=self.toggle_play, state=tk.DISABLED)
        self.play_btn.pack(pady=10)

        # Холст для анимации
        self.canvas = tk.Canvas(root, bg="black")
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Инструкция
        info = (
            "ℹ️ Как получить ASCII-фото:\n"
            "1. Перейдите на https://www.ascii-art-generator.org/\n"
            "2. Загрузите фото → настройте → скачайте как TXT\n"
            "3. Выберите этот файл здесь"
        )
        ttk.Label(root, text=info, foreground="#6b7280", justify=tk.LEFT).pack(pady=(10, 0), padx=20)

    def load_ascii(self):
        filepath = filedialog.askopenfilename(filetypes=[("Text files", "*.txt")])
        if not filepath:
            return
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                lines = [line.rstrip('\n') for line in f.readlines()]
                # Очистка от пустых строк в конце
                while lines and lines[-1] == "":
                    lines.pop()
                self.ascii_art = lines
            self.file_label.config(text=f"Загружено: {filepath.split('/')[-1]}")
            self.play_btn.config(state=tk.NORMAL)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить файл:\n{e}")

    def on_effect_change(self, event=None):
        effect_map = {"Огонь": "fire", "Волны": "wave", "Ветер": "wind"}
        self.effect = effect_map[self.effect_var.get()]

    def toggle_play(self):
        if self.is_playing:
            self.is_playing = False
            self.play_btn.config(text="▶️ Анимировать")
        else:
            if not self.ascii_art:
                messagebox.showwarning("Внимание", "Сначала загрузите ASCII-фото!")
                return
            self.is_playing = True
            self.play_btn.config(text="⏹️ Остановить")
            threading.Thread(target=self.animate, daemon=True).start()

    def animate(self):
        start_time = time.time()
        while self.is_playing:
            current_time = time.time() - start_time
            self.draw_frame(current_time)
            time.sleep(0.05)  # ~20 FPS

    def draw_frame(self, t):
        if not self.ascii_art:
            return

        # Очистка холста
        self.canvas.delete("all")

        # Получаем размеры
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        if canvas_width < 10 or canvas_height < 10:
            return

        # Настройки шрифта
        font_size = 8
        line_height = font_size + 2
        char_width = font_size * 0.6

        # Центрирование
        text_width = max(len(line) for line in self.ascii_art) * char_width
        text_height = len(self.ascii_art) * line_height
        start_x = (canvas_width - text_width) // 2
        start_y = (canvas_height - text_height) // 2

        for y_idx, line in enumerate(self.ascii_art):
            y_pos = start_y + y_idx * line_height
            for x_idx, char in enumerate(line):
                if char == ' ':
                    continue

                x_pos = start_x + x_idx * char_width

                # Применяем эффект
                if self.effect == "fire":
                    # Огонь: мерцание + сдвиг вниз со временем
                    fire_shift = int(3 * math.sin(t * 5 + x_idx * 0.1))
                    fire_alpha = 0.7 + 0.3 * math.sin(t * 10 + x_idx)
                    y_pos += fire_shift
                    color = self._fire_color(char, fire_alpha)
                elif self.effect == "wave":
                    # Волны: синусоидальный сдвиг по горизонтали
                    wave_shift = 5 * math.sin(t * 3 + y_idx * 0.2)
                    x_pos += wave_shift
                    color = "#00ccff"
                elif self.effect == "wind":
                    # Ветер: сдвиг вправо со временем
                    wind_shift = (t * 20) % 30
                    x_pos += wind_shift
                    color = "#90ee90"
                else:
                    color = "#ffffff"

                # Рисуем символ
                self.canvas.create_text(
                    x_pos, y_pos,
                    text=char,
                    fill=color,
                    font=("Consolas", font_size),
                    anchor="nw"
                )

        self.canvas.update_idletasks()

    def _fire_color(self, char, intensity):
        # Простая имитация огня: от жёлтого к красному
        r = min(255, int(200 + 55 * intensity))
        g = min(255, int(100 + 100 * math.sin(intensity * 2)))
        b = min(100, int(20 + 20 * intensity))
        return f"#{r:02x}{g:02x}{b:02x}"

if __name__ == "__main__":
    root = tk.Tk()
    app = ASCIIAnimator(root)
    root.mainloop()