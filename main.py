import tkinter as tk
from tkinter import messagebox
import pyautogui
import time
import threading

def start_typing():
    # Получаем текст из поля Tkinter
    raw_text = text_input.get("1.0", tk.END).strip()
    if not raw_text:
        messagebox.showwarning("Ошибка", "Вставь список в поле!")
        return

    items = [line.strip() for line in raw_text.splitlines() if line.strip()]

    # Запускаем ввод в отдельном потоке, чтобы GUI не завис
    def worker():
        messagebox.showinfo("Инфо", "У тебя есть 10 секунд, чтобы кликнуть в поле браузера!")
        time.sleep(10)

        for text in items:
            pyautogui.typewrite(text)   # печать текста
            pyautogui.press("enter")    # Enter
            time.sleep(3)               # задержка между вводами

        messagebox.showinfo("Готово", "Все элементы введены!")

    threading.Thread(target=worker, daemon=True).start()


# Создаём GUI
root = tk.Tk()
root.title("Автоввод в браузер")
root.geometry("400x300")

label = tk.Label(root, text="Вставь список элементов (Ctrl+V):")
label.pack(pady=5)

text_input = tk.Text(root, wrap=tk.WORD, height=10)
text_input.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

start_btn = tk.Button(root, text="Запустить", command=start_typing)
start_btn.pack(pady=10)

root.mainloop()
