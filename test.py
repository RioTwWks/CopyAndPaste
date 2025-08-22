import tkinter as tk
from tkinter import messagebox, ttk
import threading
import time
import platform

import pyautogui
import pyperclip

# Глобальные настройки PyAutoGUI
pyautogui.FAILSAFE = True      # мышь в левый верхний угол — экстренный стоп
pyautogui.PAUSE = 0.05         # небольшая пауза между действиями

OS = platform.system()
MOD = "ctrl" if OS in ("Windows", "Linux") else "command"  # модификатор для горячих клавиш

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Автоввод в приложение")
        self.geometry("560x520")

        # Ввод списка
        tk.Label(self, text="Вставь список элементов (по одному на строку):").pack(pady=(10,4))
        self.text_input = tk.Text(self, wrap=tk.WORD, height=14)
        self.text_input.pack(fill=tk.BOTH, expand=True, padx=10, pady=4)

        # Параметры
        frm = tk.Frame(self)
        frm.pack(fill=tk.X, padx=10, pady=(6,0))

        tk.Label(frm, text="Задержка на клик (с):").grid(row=0, column=0, sticky="w")
        self.delay_click = tk.Spinbox(frm, from_=0, to=60, width=5)
        self.delay_click.delete(0, tk.END); self.delay_click.insert(0, "10")
        self.delay_click.grid(row=0, column=1, padx=(6,20), sticky="w")

        tk.Label(frm, text="Пауза между вводами (с):").grid(row=0, column=2, sticky="w")
        self.delay_between = tk.Spinbox(frm, from_=0, to=30, width=5)
        self.delay_between.delete(0, tk.END); self.delay_between.insert(0, "3")
        self.delay_between.grid(row=0, column=3, padx=(6,0), sticky="w")

        # Метод ввода
        method_frame = tk.LabelFrame(self, text="Метод ввода")
        method_frame.pack(fill=tk.X, padx=10, pady=8)
        self.method_var = tk.StringVar(value="paste")
        tk.Radiobutton(method_frame, text="Вставка (буфер обмена + Ctrl/Cmd+V) — рекомендовано", variable=self.method_var, value="paste").pack(anchor="w", padx=8, pady=2)
        tk.Radiobutton(method_frame, text="Набор по символам (может не работать в некоторых приложениях)", variable=self.method_var, value="type").pack(anchor="w", padx=8, pady=2)

        # Доп. опции
        self.clear_var = tk.BooleanVar(value=False)
        tk.Checkbutton(self, text="Очищать поле перед вводом (Ctrl/Cmd+A → Backspace)", variable=self.clear_var).pack(anchor="w", padx=12)

        # Кнопки управления
        btns = tk.Frame(self)
        btns.pack(fill=tk.X, padx=10, pady=(8,0))
        self.start_btn = tk.Button(btns, text="Запустить", command=self.start)
        self.start_btn.pack(side=tk.LEFT)
        self.stop_btn = tk.Button(btns, text="Стоп", command=self.stop, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=6)

        # Прогресс
        self.progress = ttk.Progressbar(self, mode="determinate", length=520)
        self.progress.pack(padx=10, pady=(10,4))
        self.progress_label = tk.Label(self, text="0 / 0")
        self.progress_label.pack(pady=(0,10))

        # Лог/статус
        self.status_var = tk.StringVar(value="Готов.")
        tk.Label(self, textvariable=self.status_var, fg="#555").pack(pady=(0,10))

        # Служебное
        self.worker_thread = None
        self.stop_event = threading.Event()

    def start(self):
        raw = self.text_input.get("1.0", tk.END).strip()
        if not raw:
            messagebox.showwarning("Ошибка", "Вставь список для ввода.")
            return

        items = [line.strip() for line in raw.splitlines() if line.strip()]
        self.items = items
        self.progress["maximum"] = len(items)
        self.progress["value"] = 0
        self.progress_label.config(text=f"0 / {len(items)}")

        try:
            click_delay = float(self.delay_click.get())
            between_delay = float(self.delay_between.get())
        except ValueError:
            messagebox.showerror("Ошибка", "Задержки должны быть числами.")
            return

        self.click_delay = click_delay
        self.between_delay = between_delay
        self.use_paste = (self.method_var.get() == "paste")
        self.clear_before = self.clear_var.get()

        self.stop_event.clear()
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)

        self.status("Нажми «ОК» и кликни мышью в целевое поле. Начнём через "
                    f"{int(self.click_delay)} с.")
        messagebox.showinfo("Инфо",
            f"Кликни курсором в поле ввода целевого приложения.\n"
            f"Старт через {int(self.click_delay)} секунд."
        )

        self.worker_thread = threading.Thread(target=self.worker, daemon=True)
        self.worker_thread.start()

    def stop(self):
        self.stop_event.set()
        self.status("Остановка…")

    def status(self, text):
        self.status_var.set(text)
        self.update_idletasks()

    def worker(self):
        try:
            time.sleep(self.click_delay)
            total = len(self.items)

            for idx, text in enumerate(self.items, start=1):
                if self.stop_event.is_set():
                    self.status("Остановлено пользователем.")
                    break

                # Очистка поля по желанию
                if self.clear_before:
                    try:
                        pyautogui.hotkey(MOD, "a")
                        pyautogui.press("backspace")
                        time.sleep(0.05)
                    except Exception as e:
                        self.status(f"Не удалось очистить поле: {e}")

                # Ввод текста
                if self.use_paste:
                    # Вставка через буфер — самый надёжный способ для Unicode/нестандартных полей
                    pyperclip.copy(text)
                    pyautogui.hotkey(MOD, "v")
                else:
                    # По-символьный набор
                    pyautogui.write(text)

                # Enter для отправки
                pyautogui.press("enter")

                # Прогресс
                self.progress["value"] = idx
                self.progress_label.config(text=f"{idx} / {total}")
                self.status(f"Введено: {idx} из {total}")
                self.update_idletasks()

                # Пауза между вводами
                time.sleep(self.between_delay)

            else:
                # Если цикл не прерван
                messagebox.showinfo("Готово", "Все элементы введены!")
                self.status("Готово.")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Во время работы произошла ошибка:\n{e}")
            self.status(f"Ошибка: {e}")
        finally:
            self.start_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.DISABLED)

if __name__ == "__main__":
    App().mainloop()
