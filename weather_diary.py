import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

class WeatherDiary:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather Diary – Дневник погоды")
        self.root.geometry("750x550")
        self.root.resizable(False, False)

        self.records = []          # все записи
        self.filtered_records = [] # для отображения после фильтрации

        # Загрузка данных при старте
        self.load_from_json()

        # Интерфейс
        self.create_input_frame()
        self.create_filter_frame()
        self.create_records_frame()

        self.refresh_display()

    def create_input_frame(self):
        """Фрейм для добавления новой записи"""
        input_frame = tk.LabelFrame(self.root, text="Добавить запись", padx=10, pady=10)
        input_frame.pack(pady=10, padx=10, fill="x")

        # Дата
        tk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, sticky="w", pady=2)
        self.date_entry = tk.Entry(input_frame, width=20)
        self.date_entry.grid(row=0, column=1, padx=5, pady=2)

        # Температура
        tk.Label(input_frame, text="Температура (°C):").grid(row=1, column=0, sticky="w", pady=2)
        self.temp_entry = tk.Entry(input_frame, width=20)
        self.temp_entry.grid(row=1, column=1, padx=5, pady=2)

        # Описание
        tk.Label(input_frame, text="Описание:").grid(row=2, column=0, sticky="w", pady=2)
        self.desc_entry = tk.Entry(input_frame, width=40)
        self.desc_entry.grid(row=2, column=1, padx=5, pady=2)

        # Осадки (да/нет) – через чекбокс
        self.precip_var = tk.BooleanVar()
        precip_check = tk.Checkbutton(input_frame, text="Осадки", variable=self.precip_var)
        precip_check.grid(row=3, column=0, columnspan=2, pady=5, sticky="w")

        # Кнопка добавления
        btn_add = tk.Button(input_frame, text="Добавить запись", command=self.add_record, bg="lightgreen")
        btn_add.grid(row=4, column=0, columnspan=2, pady=10)

    def create_filter_frame(self):
        """Фрейм для фильтрации"""
        filter_frame = tk.LabelFrame(self.root, text="Фильтр записей", padx=10, pady=10)
        filter_frame.pack(pady=5, padx=10, fill="x")

        # Фильтр по дате
        tk.Label(filter_frame, text="Фильтр по дате (ГГГГ-ММ-ДД):").grid(row=0, column=0, sticky="w", pady=2)
        self.filter_date = tk.Entry(filter_frame, width=20)
        self.filter_date.grid(row=0, column=1, padx=5, pady=2)
        
        # Фильтр по температуре (выше заданной)
        tk.Label(filter_frame, text="Температура выше (°C):").grid(row=1, column=0, sticky="w", pady=2)
        self.filter_temp = tk.Entry(filter_frame, width=20)
        self.filter_temp.grid(row=1, column=1, padx=5, pady=2)

        # Кнопки фильтрации и сброса
        btn_filter = tk.Button(filter_frame, text="Применить фильтр", command=self.apply_filter, bg="lightblue")
        btn_filter.grid(row=2, column=0, pady=5, padx=5)
        
        btn_reset = tk.Button(filter_frame, text="Сбросить фильтр", command=self.reset_filter, bg="lightgray")
        btn_reset.grid(row=2, column=1, pady=5, padx=5)

    def create_records_frame(self):
        """Таблица для отображения записей"""
        records_frame = tk.LabelFrame(self.root, text="Список записей", padx=10, pady=10)
        records_frame.pack(pady=10, padx=10, fill="both", expand=True)

        columns = ("Дата", "Температура (°C)", "Описание", "Осадки")
        self.tree = ttk.Treeview(records_frame, columns=columns, show="headings", height=12)
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150 if col != "Описание" else 200)

        self.tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(records_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Кнопка удаления выбранной записи
        btn_delete = tk.Button(self.root, text="Удалить выбранную запись", command=self.delete_record, bg="lightcoral")
        btn_delete.pack(pady=5)

    # ---------- Валидация ----------
    def validate_date(self, date_str):
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    def validate_temperature(self, temp_str):
        try:
            temp = float(temp_str)
            return True, temp
        except ValueError:
            return False, None

    # ---------- Добавление записи ----------
    def add_record(self):
        date = self.date_entry.get().strip()
        temp_str = self.temp_entry.get().strip()
        description = self.desc_entry.get().strip()
        precipitation = self.precip_var.get()

        # Валидация
        if not date:
            messagebox.showerror("Ошибка", "Дата не может быть пустой")
            return
        if not self.validate_date(date):
            messagebox.showerror("Ошибка", "Неверный формат даты. Используйте ГГГГ-ММ-ДД")
            return
        if not temp_str:
            messagebox.showerror("Ошибка", "Температура не может быть пустой")
            return
        valid_temp, temp_value = self.validate_temperature(temp_str)
        if not valid_temp:
            messagebox.showerror("Ошибка", "Температура должна быть числом (можно с минусом)")
            return
        if not description:
            messagebox.showerror("Ошибка", "Описание не может быть пустым")
            return

        # Создаём запись
        record = {
            "date": date,
            "temperature": temp_value,
            "description": description,
            "precipitation": "Да" if precipitation else "Нет"
        }
        self.records.append(record)
        # Сортировка по дате (новые сверху)
        self.records.sort(key=lambda x: x["date"], reverse=True)
        self.save_to_json()
        self.clear_input_fields()
        self.reset_filter()  # сбросить фильтр, показать всё
        messagebox.showinfo("Успех", "Запись добавлена")

    def delete_record(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите запись для удаления")
            return
        # Получаем данные из выделенной строки
        item = self.tree.item(selected[0])
        values = item['values']
        if not values:
            return
        date, temp_str, desc, precip = values
        # Ищем в self.records по полному совпадению (удаляем первое совпадение)
        for i, rec in enumerate(self.records):
            if (rec["date"] == date and rec["temperature"] == float(temp_str) and
                rec["description"] == desc and rec["precipitation"] == precip):
                del self.records[i]
                break
        self.save_to_json()
        self.reset_filter()
        messagebox.showinfo("Успех", "Запись удалена")

    # ---------- Фильтрация ----------
    def apply_filter(self):
        filter_date = self.filter_date.get().strip()
        filter_temp_str = self.filter_temp.get().strip()

        # Валидация температуры в фильтре
        filter_temp = None
        if filter_temp_str:
            try:
                filter_temp = float(filter_temp_str)
            except ValueError:
                messagebox.showerror("Ошибка", "Фильтр по температуре должен быть числом")
                return

        self.filtered_records = self.records.copy()

        if filter_date:
            self.filtered_records = [r for r in self.filtered_records if r["date"] == filter_date]
        if filter_temp is not None:
            self.filtered_records = [r for r in self.filtered_records if r["temperature"] > filter_temp]

        self.update_treeview(self.filtered_records)

    def reset_filter(self):
        self.filter_date.delete(0, tk.END)
        self.filter_temp.delete(0, tk.END)
        self.filtered_records = []
        self.update_treeview(self.records)

    def update_treeview(self, records_list):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for rec in records_list:
            self.tree.insert("", tk.END, values=(
                rec["date"],
                rec["temperature"],
                rec["description"],
                rec["precipitation"]
            ))

    def refresh_display(self):
        self.update_treeview(self.records)

    def clear_input_fields(self):
        self.date_entry.delete(0, tk.END)
        self.temp_entry.delete(0, tk.END)
        self.desc_entry.delete(0, tk.END)
        self.precip_var.set(False)

    # ---------- Работа с JSON ----------
    def save_to_json(self):
        try:
            with open("weather_diary.json", "w", encoding="utf-8") as f:
                json.dump(self.records, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Ошибка сохранения", str(e))

    def load_from_json(self):
        if os.path.exists("weather_diary.json"):
            try:
                with open("weather_diary.json", "r", encoding="utf-8") as f:
                    self.records = json.load(f)
                # Сортировка по дате
                self.records.sort(key=lambda x: x["date"], reverse=True)
            except Exception as e:
                messagebox.showerror("Ошибка загрузки", str(e))
                self.records = []
        else:
            self.records = []  # пустой дневник


if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherDiary(root)
    root.mainloop()