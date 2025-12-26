"""
Диалоговые окна для СУСК
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from frontend.theme import Theme


class AddStudentDialog:
    """Диалоговое окно для добавления нового студента"""

    def __init__(self, parent, db_manager, callback=None, user_role=None):
        self.parent = parent
        self.db_manager = db_manager
        self.callback = callback
        self.user_role = user_role

        # Проверка прав (ТОЛЬКО админ)
        if user_role != 'admin':
            messagebox.showwarning("Доступ запрещен",
                                   "Только администратор может добавлять студентов")
            return

        # Создаем диалоговое окно
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Добавить нового студента")
        self.dialog.geometry("500x600")
        self.dialog.configure(bg=Theme.BACKGROUND)
        self.dialog.transient(parent)
        self.dialog.grab_set()

        self.center_dialog()
        self.create_widgets()

    def center_dialog(self):
        """Центрирует диалоговое окно относительно родителя"""
        self.dialog.update_idletasks()
        width = self.dialog.winfo_width()
        height = self.dialog.winfo_height()
        x = (self.dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (height // 2)
        self.dialog.geometry(f'{width}x{height}+{x}+{y}')

    def create_widgets(self):
        """Создает элементы диалогового окна"""

        # Заголовок
        title_label = tk.Label(self.dialog,
                               text="Добавить нового студента",
                               font=(Theme.FONT_FAMILY, 14, "bold"),
                               bg=Theme.BACKGROUND,
                               fg=Theme.PRIMARY_BLUE)
        title_label.pack(pady=(20, 10))

        # Основной фрейм с полями
        form_frame = tk.Frame(self.dialog, bg=Theme.BACKGROUND)
        form_frame.pack(padx=30, pady=10, fill="both", expand=True)

        # Фамилия
        tk.Label(form_frame, text="Фамилия*:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=0, column=0, sticky="w", pady=5)
        self.last_name_entry = tk.Entry(form_frame, width=35)
        self.last_name_entry.grid(row=0, column=1, sticky="ew", pady=5)

        # Имя
        tk.Label(form_frame, text="Имя*:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=1, column=0, sticky="w", pady=5)
        self.first_name_entry = tk.Entry(form_frame, width=35)
        self.first_name_entry.grid(row=1, column=1, sticky="ew", pady=5)

        # Отчество
        tk.Label(form_frame, text="Отчество:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=2, column=0, sticky="w", pady=5)
        self.patronymic_entry = tk.Entry(form_frame, width=35)
        self.patronymic_entry.grid(row=2, column=1, sticky="ew", pady=5)

        # Группа
        tk.Label(form_frame, text="Группа*:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=3, column=0, sticky="w", pady=5)
        self.group_entry = tk.Entry(form_frame, width=35)
        self.group_entry.grid(row=3, column=1, sticky="ew", pady=5)

        # Год поступления
        tk.Label(form_frame, text="Год поступления*:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=4, column=0, sticky="w", pady=5)
        self.admission_year = ttk.Combobox(form_frame,
                                           values=[str(year) for year in range(2015, 2026)],
                                           state="readonly")
        self.admission_year.grid(row=4, column=1, sticky="ew", pady=5)
        self.admission_year.set("2025")

        # Email
        tk.Label(form_frame, text="Email:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=5, column=0, sticky="w", pady=5)
        self.email_entry = tk.Entry(form_frame, width=35)
        self.email_entry.grid(row=5, column=1, sticky="ew", pady=5)

        # Телефон
        tk.Label(form_frame, text="Телефон:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=6, column=0, sticky="w", pady=5)
        self.phone_entry = tk.Entry(form_frame, width=35)
        self.phone_entry.grid(row=6, column=1, sticky="ew", pady=5)

        # Адрес
        tk.Label(form_frame, text="Адрес:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=7, column=0, sticky="nw", pady=5)
        self.address = tk.Text(form_frame, height=3, width=30)
        self.address.grid(row=7, column=1, sticky="ew", pady=5)

        # Кнопки
        button_frame = tk.Frame(self.dialog, bg=Theme.BACKGROUND)
        button_frame.pack(pady=20)

        # Кнопка Сохранить
        save_btn = tk.Button(button_frame,
                             text="💾 Сохранить",
                             command=self.save_student,
                             bg=Theme.GREEN,
                             fg=Theme.WHITE,
                             font=(Theme.FONT_FAMILY, 11),
                             padx=20,
                             pady=8)
        save_btn.pack(side="left", padx=5)

        # Кнопка Отмена
        cancel_btn = tk.Button(button_frame,
                               text="❌ Отмена",
                               command=self.dialog.destroy,
                               bg=Theme.RED,
                               fg=Theme.WHITE,
                               font=(Theme.FONT_FAMILY, 11),
                               padx=20,
                               pady=8)
        cancel_btn.pack(side="left", padx=5)

    def save_student(self):
        """Сохраняет студента в базу данных"""
        try:
            # Получаем данные из полей
            data = {
                'last_name': self.last_name_entry.get().strip(),
                'first_name': self.first_name_entry.get().strip(),
                'patronymic': self.patronymic_entry.get().strip() or None,
                'group_name': self.group_entry.get().strip(),
                'admission_year': int(self.admission_year.get()),
                'contact_email': self.email_entry.get().strip() or None,
                'contact_phone': self.phone_entry.get().strip() or None,
                'address': self.address.get("1.0", tk.END).strip() or None
            }

            # Проверяем обязательные поля
            if not data['last_name'] or not data['first_name'] or not data['group_name']:
                messagebox.showwarning("Проверка данных",
                                       "Заполните обязательные поля (Фамилия, Имя, Группа)")
                return

            # Сохраняем в базу данных
            student_id = self.db_manager.add_student(data)

            messagebox.showinfo("Успех",
                                f"Студент {data['last_name']} {data['first_name']} добавлен!\nID: {student_id}")

            # Закрываем диалог
            self.dialog.destroy()

            # Вызываем callback для обновления данных
            if self.callback:
                self.callback()

        except ValueError as e:
            messagebox.showerror("Ошибка", f"Некорректные данные: {e}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось добавить студента: {e}")


class SearchDialog:
    """Диалоговое окно для поиска студентов"""

    def __init__(self, parent, db_manager, callback=None):
        self.parent = parent
        self.db_manager = db_manager
        self.callback = callback

        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Поиск студентов")
        self.dialog.geometry("500x500")
        self.dialog.configure(bg=Theme.BACKGROUND)
        self.dialog.transient(parent)
        self.dialog.grab_set()

        self.center_dialog()
        self.create_widgets()

    def center_dialog(self):
        """Центрирует диалоговое окно"""
        self.dialog.update_idletasks()
        width = self.dialog.winfo_width()
        height = self.dialog.winfo_height()
        x = (self.dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (height // 2)
        self.dialog.geometry(f'{width}x{height}+{x}+{y}')

    def create_widgets(self):
        """Создает элементы диалога"""
        # Заголовок
        title_label = tk.Label(self.dialog,
                               text="🔍 Поиск студентов",
                               font=(Theme.FONT_FAMILY, 14, "bold"),
                               bg=Theme.BACKGROUND,
                               fg=Theme.PRIMARY_BLUE)
        title_label.pack(pady=(20, 15))

        # Основной фрейм
        main_frame = tk.Frame(self.dialog, bg=Theme.BACKGROUND)
        main_frame.pack(fill="both", expand=True, padx=30, pady=10)

        # Поле поиска по ФИО
        tk.Label(main_frame, text="ФИО (частично):",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=0, column=0, sticky="w", pady=8)
        self.name_entry = tk.Entry(main_frame, width=30)
        self.name_entry.grid(row=0, column=1, sticky="ew", pady=8, padx=(10, 0))

        # Поле группы
        tk.Label(main_frame, text="Группа:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=1, column=0, sticky="w", pady=8)
        self.group_entry = tk.Entry(main_frame, width=30)
        self.group_entry.grid(row=1, column=1, sticky="ew", pady=8, padx=(10, 0))

        # Год поступления
        tk.Label(main_frame, text="Год поступления:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=2, column=0, sticky="w", pady=8)
        self.year_combobox = ttk.Combobox(main_frame,
                                          values=["Любой"] + [str(year) for year in range(2015, 2026)],
                                          state="readonly",
                                          width=27)
        self.year_combobox.grid(row=2, column=1, sticky="ew", pady=8, padx=(10, 0))
        self.year_combobox.set("Любой")

        # Статус
        tk.Label(main_frame, text="Статус:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=3, column=0, sticky="w", pady=8)
        self.status_combobox = ttk.Combobox(main_frame,
                                            values=["Любой", "Активен", "В академическом отпуске", "Отчислен"],
                                            state="readonly",
                                            width=27)
        self.status_combobox.grid(row=3, column=1, sticky="ew", pady=8, padx=(10, 0))
        self.status_combobox.set("Любой")

        # Разделитель
        ttk.Separator(main_frame, orient="horizontal").grid(row=4, column=0, columnspan=2, sticky="ew", pady=25)

        # Результаты поиска
        results_frame = tk.Frame(main_frame, bg=Theme.BACKGROUND)
        results_frame.grid(row=5, column=0, columnspan=2, sticky="nsew", pady=(0, 15))

        # Таблица результатов
        columns = ("Фамилия", "Имя", "Группа", "Год", "Статус")
        self.results_tree = ttk.Treeview(results_frame, columns=columns, show="headings", height=10)

        col_widths = [110, 100, 90, 80, 100]
        for col, width in zip(columns, col_widths):
            self.results_tree.heading(col, text=col)
            self.results_tree.column(col, width=width, anchor="center")

        # Прокрутка
        scrollbar = ttk.Scrollbar(results_frame, orient="vertical", command=self.results_tree.yview)
        self.results_tree.configure(yscrollcommand=scrollbar.set)

        self.results_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Кнопки
        button_frame = tk.Frame(self.dialog, bg=Theme.BACKGROUND)
        button_frame.pack(pady=(10, 20))

        # Кнопка Поиск
        search_btn = tk.Button(button_frame,
                               text="🔍 Найти",
                               command=self.perform_search,
                               bg=Theme.SECONDARY_BLUE,
                               fg=Theme.WHITE,
                               font=(Theme.FONT_FAMILY, 11, "bold"),
                               padx=25,
                               pady=10,
                               cursor="hand2")
        search_btn.pack(side="left", padx=8)

        # Кнопка Очистить
        clear_btn = tk.Button(button_frame,
                              text="🗑️ Очистить",
                              command=self.clear_search,
                              bg=Theme.GRAY,
                              fg=Theme.WHITE,
                              font=(Theme.FONT_FAMILY, 11, "bold"),
                              padx=25,
                              pady=10,
                              cursor="hand2")
        clear_btn.pack(side="left", padx=8)

        # Кнопка Закрыть
        close_btn = tk.Button(button_frame,
                              text="✖ Закрыть",
                              command=self.dialog.destroy,
                              bg=Theme.RED,
                              fg=Theme.WHITE,
                              font=(Theme.FONT_FAMILY, 11, "bold"),
                              padx=25,
                              pady=10,
                              cursor="hand2")
        close_btn.pack(side="left", padx=8)

    def perform_search(self):
        """Выполняет поиск по заданным критериям"""
        # Очищаем предыдущие результаты
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)

        # Собираем фильтры
        filters = {}

        name = self.name_entry.get().strip()
        if name:
            filters['search_name'] = name

        group = self.group_entry.get().strip()
        if group:
            filters['group_name'] = group

        year = self.year_combobox.get()
        if year != "Любой":
            filters['admission_year'] = int(year)

        status = self.status_combobox.get()
        status_map = {
            "Активен": "active",
            "В академическом отпуске": "academic_leave",
            "Отчислен": "expelled"
        }
        if status != "Любой" and status in status_map:
            filters['status_code'] = status_map[status]

        try:
            # Выполняем поиск
            results = self.db_manager.search_students(filters)

            if not results:
                messagebox.showinfo("Результаты", "Студенты не найдены")
                return

            # Заполняем таблицу
            for student in results:
                status_icon = ""
                if student.get('status_code') == 'active':
                    status_icon = "✅ "
                elif student.get('status_code') == 'academic_leave':
                    status_icon = "🟡 "
                elif student.get('status_code') == 'expelled':
                    status_icon = "❌ "

                self.results_tree.insert("", "end", values=(
                    student.get('last_name', ''),
                    student.get('first_name', ''),
                    student.get('group_name', ''),
                    student.get('admission_year', ''),
                    status_icon + student.get('status', '')
                ))

            # Показываем количество найденных
            self.dialog.title(f"Поиск студентов (найдено: {len(results)})")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при поиске: {e}")

    def clear_search(self):
        """Очищает поля поиска и результаты"""
        self.name_entry.delete(0, tk.END)
        self.group_entry.delete(0, tk.END)
        self.year_combobox.set("Любой")
        self.status_combobox.set("Любой")

        # Очищаем таблицу
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)

        self.dialog.title("Поиск студентов")


class EditStudentDialog:
    """Диалоговое окно для редактирования студента"""

    def __init__(self, parent, db_manager, student_id, callback=None, user_role=None):
        self.parent = parent
        self.db_manager = db_manager
        self.student_id = student_id
        self.callback = callback
        self.user_role = user_role

        # Проверка прав (ТОЛЬКО админ)
        if user_role != 'admin':
            messagebox.showwarning("Доступ запрещен",
                                   "Только администратор может редактировать студентов")
            return

        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Редактирование студента")
        self.dialog.geometry("500x650")
        self.dialog.configure(bg=Theme.BACKGROUND)
        self.dialog.transient(parent)
        self.dialog.grab_set()

        self.center_dialog()

        # Загружаем данные студента
        self.student_data = self.db_manager.get_student(student_id)

        if not self.student_data:
            messagebox.showerror("Ошибка", "Студент не найден")
            self.dialog.destroy()
            return

        self.create_widgets()

    def center_dialog(self):
        """Центрирует диалоговое окно"""
        self.dialog.update_idletasks()
        width = self.dialog.winfo_width()
        height = self.dialog.winfo_height()
        x = (self.dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (height // 2)
        self.dialog.geometry(f'{width}x{height}+{x}+{y}')

    def create_widgets(self):
        """Создает элементы диалога"""
        # Заголовок с именем студента
        full_name = f"{self.student_data.get('last_name')} {self.student_data.get('first_name')}"
        title_label = tk.Label(self.dialog,
                               text=f"✏️ Редактирование: {full_name}",
                               font=(Theme.FONT_FAMILY, 14, "bold"),
                               bg=Theme.BACKGROUND,
                               fg=Theme.PRIMARY_BLUE)
        title_label.pack(pady=(20, 15))

        # ID студента
        id_label = tk.Label(self.dialog,
                            text=f"ID: {self.student_id}",
                            font=(Theme.FONT_FAMILY, 10),
                            bg=Theme.BACKGROUND,
                            fg=Theme.GRAY)
        id_label.pack(pady=(0, 20))

        # Основной фрейм
        form_frame = tk.Frame(self.dialog, bg=Theme.BACKGROUND)
        form_frame.pack(fill="both", expand=True, padx=30, pady=10)

        # Фамилия
        tk.Label(form_frame, text="Фамилия*:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=0, column=0, sticky="w", pady=5)
        self.last_name_entry = tk.Entry(form_frame, width=35)
        self.last_name_entry.grid(row=0, column=1, sticky="ew", pady=5)
        self.last_name_entry.insert(0, self.student_data.get('last_name', ''))

        # Имя
        tk.Label(form_frame, text="Имя*:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=1, column=0, sticky="w", pady=5)
        self.first_name_entry = tk.Entry(form_frame, width=35)
        self.first_name_entry.grid(row=1, column=1, sticky="ew", pady=5)
        self.first_name_entry.insert(0, self.student_data.get('first_name', ''))

        # Отчество
        tk.Label(form_frame, text="Отчество:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=2, column=0, sticky="w", pady=5)
        self.patronymic_entry = tk.Entry(form_frame, width=35)
        self.patronymic_entry.grid(row=2, column=1, sticky="ew", pady=5)
        self.patronymic_entry.insert(0, self.student_data.get('patronymic', '') or '')

        # Группа
        tk.Label(form_frame, text="Группа*:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=3, column=0, sticky="w", pady=5)
        self.group_entry = tk.Entry(form_frame, width=35)
        self.group_entry.grid(row=3, column=1, sticky="ew", pady=5)
        self.group_entry.insert(0, self.student_data.get('group_name', ''))

        # Год поступления
        tk.Label(form_frame, text="Год поступления*:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=4, column=0, sticky="w", pady=5)
        self.admission_year = ttk.Combobox(form_frame,
                                           values=[str(year) for year in range(2015, 2026)],
                                           state="readonly",
                                           width=27)
        self.admission_year.grid(row=4, column=1, sticky="ew", pady=5)
        self.admission_year.set(str(self.student_data.get('admission_year', 2025)))

        # Статус
        tk.Label(form_frame, text="Статус:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=5, column=0, sticky="w", pady=5)

        statuses = self.db_manager.get_student_statuses()
        status_names = [s['name'] for s in statuses]

        self.status_var = tk.StringVar()
        self.status_combobox = ttk.Combobox(form_frame,
                                            textvariable=self.status_var,
                                            values=status_names,
                                            state="readonly",
                                            width=27)
        self.status_combobox.grid(row=5, column=1, sticky="ew", pady=5)

        current_status = self.student_data.get('status_name', 'Активен')
        self.status_var.set(current_status)

        # Контактная информация
        tk.Label(form_frame, text="--- Контактная информация ---",
                 bg=Theme.BACKGROUND, fg=Theme.PRIMARY_BLUE,
                 font=(Theme.FONT_FAMILY, 10, "bold")).grid(row=6, column=0, columnspan=2, pady=15, sticky="w")

        # Email
        tk.Label(form_frame, text="Email:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=7, column=0, sticky="w", pady=5)
        self.email_entry = tk.Entry(form_frame, width=35)
        self.email_entry.grid(row=7, column=1, sticky="ew", pady=5)
        self.email_entry.insert(0, self.student_data.get('contact_email', '') or '')

        # Телефон
        tk.Label(form_frame, text="Телефон:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=8, column=0, sticky="w", pady=5)
        self.phone_entry = tk.Entry(form_frame, width=35)
        self.phone_entry.grid(row=8, column=1, sticky="ew", pady=5)
        self.phone_entry.insert(0, self.student_data.get('contact_phone', '') or '')

        # Адрес
        tk.Label(form_frame, text="Адрес:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=9, column=0, sticky="nw", pady=5)
        self.address = tk.Text(form_frame, height=4, width=30)
        self.address.grid(row=9, column=1, sticky="ew", pady=5)
        self.address.insert("1.0", self.student_data.get('address', '') or '')

        # Кнопки
        button_frame = tk.Frame(self.dialog, bg=Theme.BACKGROUND)
        button_frame.pack(pady=20)

        # Кнопка Сохранить
        save_btn = tk.Button(button_frame,
                             text="💾 Сохранить изменения",
                             command=self.save_changes,
                             bg=Theme.GREEN,
                             fg=Theme.WHITE,
                             font=(Theme.FONT_FAMILY, 11),
                             padx=20,
                             pady=8)
        save_btn.pack(side="left", padx=5)

        # Кнопка Отмена
        cancel_btn = tk.Button(button_frame,
                               text="❌ Отмена",
                               command=self.dialog.destroy,
                               bg=Theme.RED,
                               fg=Theme.WHITE,
                               font=(Theme.FONT_FAMILY, 11),
                               padx=20,
                               pady=8)
        cancel_btn.pack(side="left", padx=5)

        # Кнопки удаления
        action_frame = tk.Frame(self.dialog, bg=Theme.BACKGROUND)
        action_frame.pack(pady=(0, 10))

        # Кнопка Отчислить (меняет статус)
        expel_btn = tk.Button(action_frame,
                              text="🎓 Отчислить (изменить статус)",
                              command=self.expel_student,
                              bg="#F59E0B",
                              fg=Theme.WHITE,
                              font=(Theme.FONT_FAMILY, 10),
                              padx=15,
                              pady=6)
        expel_btn.pack(side="left", padx=5)

        # Кнопка Удалить (полное удаление)
        delete_btn = tk.Button(action_frame,
                               text="🗑️ Полностью удалить",
                               command=self.delete_student_permanent,
                               bg="#DC2626",
                               fg=Theme.WHITE,
                               font=(Theme.FONT_FAMILY, 10),
                               padx=15,
                               pady=6)
        delete_btn.pack(side="left", padx=5)

    def save_changes(self):
        """Сохраняет изменения студента"""
        try:
            data = {
                'last_name': self.last_name_entry.get().strip(),
                'first_name': self.first_name_entry.get().strip(),
                'patronymic': self.patronymic_entry.get().strip() or None,
                'group_name': self.group_entry.get().strip(),
                'admission_year': int(self.admission_year.get()),
                'contact_email': self.email_entry.get().strip() or None,
                'contact_phone': self.phone_entry.get().strip() or None,
                'address': self.address.get("1.0", tk.END).strip() or None
            }

            statuses = self.db_manager.get_student_statuses()
            status_name = self.status_var.get()

            status_id = None
            for status in statuses:
                if status['name'] == status_name:
                    status_id = status['id']
                    break

            if status_id:
                data['status_id'] = status_id

            if not data['last_name'] or not data['first_name'] or not data['group_name']:
                messagebox.showwarning("Проверка данных",
                                       "Заполните обязательные поля (Фамилия, Имя, Группа)")
                return

            if self.db_manager.update_student(self.student_id, data):
                messagebox.showinfo("Успех", "Данные студента обновлены!")
                self.dialog.destroy()

                if self.callback:
                    self.callback()
            else:
                messagebox.showerror("Ошибка", "Не удалось обновить данные студента")

        except ValueError as e:
            messagebox.showerror("Ошибка", f"Некорректные данные: {e}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось обновить студента: {e}")

    def expel_student(self):
        """Отчисляет студента (меняет статус на 'отчислен')"""
        if messagebox.askyesno("Подтверждение",
                               "Вы уверены, что хотите отчислить этого студента?\n"
                               "Студент будет помечен как 'Отчислен'."):
            try:
                # Получаем статус "Отчислен"
                statuses = self.db_manager.get_student_statuses()
                expelled_status_id = None
                for status in statuses:
                    if status['name'] == 'Отчислен':
                        expelled_status_id = status['id']
                        break

                if not expelled_status_id:
                    messagebox.showerror("Ошибка", "Не найден статус 'Отчислен'")
                    return

                # Обновляем статус студента
                data = {'status_id': expelled_status_id}
                if self.db_manager.update_student(self.student_id, data):
                    messagebox.showinfo("Успех", "Студент отчислен")
                    self.dialog.destroy()

                    if self.callback:
                        self.callback()
                else:
                    messagebox.showerror("Ошибка", "Не удалось отчислить студента")

            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при отчислении: {e}")

    def delete_student_permanent(self):
        """Полностью удаляет студента из базы данных"""
        if messagebox.askyesno("ПОДТВЕРЖДЕНИЕ УДАЛЕНИЯ",
                               "ВНИМАНИЕ! Это действие НЕОБРАТИМО!\n\n"
                               "Вы уверены, что хотите полностью удалить этого студента?\n"
                               "Все данные о студенте, включая оценки и записи на курсы, будут удалены."):
            try:
                if self.db_manager.delete_student_permanent(self.student_id):
                    messagebox.showinfo("Успех", "Студент полностью удален из системы")
                    self.dialog.destroy()

                    if self.callback:
                        self.callback()
                else:
                    messagebox.showerror("Ошибка", "Не удалось удалить студента")

            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при удалении: {e}")


class AddCourseDialog:
    """Диалоговое окно для добавления нового курса"""

    def __init__(self, parent, db_manager, callback=None, user_role=None, teacher_id=None):
        self.parent = parent
        self.db_manager = db_manager
        self.callback = callback
        self.user_role = user_role

        # ПРОСТАЯ ЛОГИКА ДЛЯ УЧИТЕЛЯ
        if user_role == 'teacher':
            if teacher_id:
                self.teacher_id = teacher_id
            else:
                # Ищем любого существующего преподавателя
                teachers = db_manager.get_all_active_teachers()
                if teachers:
                    # Берем первого преподавателя из списка
                    self.teacher_id = teachers[0]['teacher_id']
                    print(f"✅ Используем преподавателя: {teachers[0]['last_name']} (ID: {self.teacher_id})")
                else:
                    # Если нет преподавателей, используем ID 1
                    self.teacher_id = 1
                    print("⚠️  Преподаватели не найдены, используем ID=1")
        else:
            self.teacher_id = teacher_id

        # Проверка прав (админ ИЛИ учитель)
        if user_role not in ['admin', 'teacher']:
            messagebox.showwarning("Доступ запрещен",
                                   "Только администратор или преподаватель могут добавлять курсы")
            return

        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Добавить новый курс")

        # Разные размеры для админа и учителя
        if user_role == 'admin':
            self.dialog.geometry("550x650")
        else:
            self.dialog.geometry("500x450")  # Компактно для учителя

        self.dialog.configure(bg=Theme.BACKGROUND)
        self.dialog.transient(parent)
        self.dialog.grab_set()

        self.center_dialog()
        self.create_widgets()

    def center_dialog(self):
        """Центрирует диалоговое окно"""
        self.dialog.update_idletasks()
        width = self.dialog.winfo_width()
        height = self.dialog.winfo_height()
        x = (self.dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (height // 2)
        self.dialog.geometry(f'{width}x{height}+{x}+{y}')

    def create_widgets(self):
        """Создает элементы диалога"""
        # Заголовок
        role_text = "преподаватель" if self.user_role == 'teacher' else "администратор"
        title_label = tk.Label(self.dialog,
                               text=f"Добавить новый курс ({role_text})",
                               font=(Theme.FONT_FAMILY, 14, "bold"),
                               bg=Theme.BACKGROUND,
                               fg=Theme.PRIMARY_BLUE)
        title_label.pack(pady=(20, 15))

        # Основной фрейм
        form_frame = tk.Frame(self.dialog, bg=Theme.BACKGROUND)
        form_frame.pack(fill="both", expand=True, padx=30, pady=10)

        row = 0

        # Название курса
        tk.Label(form_frame, text="Название курса*:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=row, column=0, sticky="w", pady=8)
        self.title_entry = tk.Entry(form_frame, width=35)
        self.title_entry.grid(row=row, column=1, sticky="ew", pady=8)
        row += 1

        # Описание
        tk.Label(form_frame, text="Описание:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=row, column=0, sticky="nw", pady=8)
        self.description_text = tk.Text(form_frame, height=3, width=30)
        self.description_text.grid(row=row, column=1, sticky="ew", pady=8)
        row += 1

        # Преподаватель
        tk.Label(form_frame, text="Преподаватель:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=row, column=0, sticky="w", pady=8)

        if self.user_role == 'admin':
            # Админ может выбирать преподавателя
            teachers = self.db_manager.get_all_active_teachers()
            teacher_options = ["Не назначен"] + [
                f"{t['last_name']} {t['first_name']}"
                for t in teachers
            ]

            self.teacher_var = tk.StringVar(value=teacher_options[0])
            self.teacher_combo = ttk.Combobox(form_frame,
                                              textvariable=self.teacher_var,
                                              values=teacher_options,
                                              state="readonly",
                                              width=28)
            self.teacher_combo.grid(row=row, column=1, sticky="ew", pady=8)
        else:
            # Учитель - только себя (просто текст)
            teacher_info = self.db_manager.get_teacher_by_id(self.teacher_id)
            if teacher_info:
                teacher_name = f"{teacher_info.get('last_name', '')} {teacher_info.get('first_name', '')}"
                teacher_text = f"{teacher_name} (Вы)"
            else:
                teacher_text = f"Преподаватель ID: {self.teacher_id}"

            teacher_label = tk.Label(form_frame,
                                     text=teacher_text,
                                     bg=Theme.BACKGROUND,
                                     fg=Theme.GRAY,
                                     font=(Theme.FONT_FAMILY, 10))
            teacher_label.grid(row=row, column=1, sticky="w", pady=8)
            self.teacher_var = tk.StringVar(value=teacher_text)
        row += 1

        # Тип курса
        tk.Label(form_frame, text="Тип курса*:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=row, column=0, sticky="w", pady=8)
        self.course_type_var = tk.StringVar(value="Обязательный")
        self.course_type_combo = ttk.Combobox(form_frame,
                                              textvariable=self.course_type_var,
                                              values=["Обязательный", "Факультативный", "По выбору"],
                                              state="readonly",
                                              width=28)
        self.course_type_combo.grid(row=row, column=1, sticky="ew", pady=8)
        row += 1

        # Семестр
        tk.Label(form_frame, text="Семестр*:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=row, column=0, sticky="w", pady=8)
        self.semester_var = tk.StringVar(value="1")
        self.semester_combo = ttk.Combobox(form_frame,
                                           textvariable=self.semester_var,
                                           values=[str(i) for i in range(1, 9)],
                                           state="readonly",
                                           width=28)
        self.semester_combo.grid(row=row, column=1, sticky="ew", pady=8)
        row += 1

        # Часы (всего) - ТОЛЬКО для админа
        if self.user_role == 'admin':
            tk.Label(form_frame, text="Часы всего:",
                     bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=row, column=0, sticky="w", pady=8)
            self.hours_total_var = tk.StringVar(value="36")
            self.hours_total_spinbox = tk.Spinbox(form_frame,
                                                  from_=0, to=300, increment=18,
                                                  textvariable=self.hours_total_var,
                                                  width=27)
            self.hours_total_spinbox.grid(row=row, column=1, sticky="ew", pady=8)
            row += 1

        # Статус курса - ТОЛЬКО для админа
        if self.user_role == 'admin':
            tk.Label(form_frame, text="Статус курса:",
                     bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=row, column=0, sticky="w", pady=8)
            self.is_active_var = tk.BooleanVar(value=True)
            self.is_active_check = tk.Checkbutton(form_frame,
                                                  text="Активен",
                                                  variable=self.is_active_var,
                                                  bg=Theme.BACKGROUND,
                                                  fg=Theme.GRAY)
            self.is_active_check.grid(row=row, column=1, sticky="w", pady=8)
            row += 1

        # Кнопки
        button_frame = tk.Frame(self.dialog, bg=Theme.BACKGROUND)
        button_frame.pack(pady=20)

        # Кнопка Сохранить
        save_btn = tk.Button(button_frame,
                             text="💾 Сохранить",
                             command=self.save_course,
                             bg=Theme.GREEN,
                             fg=Theme.WHITE,
                             font=(Theme.FONT_FAMILY, 11),
                             padx=20,
                             pady=8)
        save_btn.pack(side="left", padx=5)

        # Кнопка Отмена
        cancel_btn = tk.Button(button_frame,
                               text="❌ Отмена",
                               command=self.dialog.destroy,
                               bg=Theme.RED,
                               fg=Theme.WHITE,
                               font=(Theme.FONT_FAMILY, 11),
                               padx=20,
                               pady=8)
        cancel_btn.pack(side="left", padx=5)

    def save_course(self):
        """Сохраняет курс в базу данных"""
        try:
            title = self.title_entry.get().strip()
            if not title:
                messagebox.showwarning("Проверка данных", "Введите название курса")
                return

            # Определяем teacher_id
            teacher_id = None

            if self.user_role == 'admin':
                selected_teacher = self.teacher_var.get()
                if selected_teacher != "Не назначен" and selected_teacher:
                    # Ищем teacher_id по ФИО
                    teachers = self.db_manager.get_all_active_teachers()
                    for teacher in teachers:
                        teacher_full_name = f"{teacher['last_name']} {teacher['first_name']}"
                        if teacher_full_name == selected_teacher:
                            teacher_id = teacher['teacher_id']
                            break
            else:
                # Учитель добавляет курс за себя
                teacher_id = self.teacher_id
                if not teacher_id:
                    messagebox.showerror("Ошибка",
                                         "Не удалось определить преподавателя.\nОбратитесь к администратору.")
                    return

            # Подготавливаем данные курса
            course_data = {
                'title': title,
                'description': self.description_text.get("1.0", tk.END).strip() or None,
                'teacher_id': teacher_id,
                'course_type': self.course_type_var.get(),
                'semester': int(self.semester_var.get())
            }

            # Добавляем дополнительные поля только для админа
            if self.user_role == 'admin':
                course_data['hours_total'] = int(self.hours_total_var.get())
                course_data['hours_lecture'] = int(self.hours_total_var.get()) // 2
                course_data['hours_practice'] = int(self.hours_total_var.get()) // 2
                course_data['is_active'] = self.is_active_var.get()
            else:
                # Для учителя - стандартные значения
                course_data['hours_total'] = 36
                course_data['hours_lecture'] = 18
                course_data['hours_practice'] = 18
                course_data['is_active'] = True

            course_id = self.db_manager.add_course(course_data)

            if course_id:
                messagebox.showinfo("Успех",
                                    f"Курс '{course_data['title']}' добавлен!\nID: {course_id}")

                self.dialog.destroy()

                if self.callback:
                    self.callback()
            else:
                messagebox.showerror("Ошибка", "Не удалось добавить курс")

        except ValueError as e:
            messagebox.showerror("Ошибка", f"Некорректные данные: {e}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось добавить курс: {e}")
            print(f"Детали ошибки: {e}")


class EditCourseDialog:
    """Диалоговое окно для редактирования курса"""

    def __init__(self, parent, db_manager, course_id, callback=None, user_role=None, user_id=None, teacher_id=None):
        self.parent = parent
        self.db_manager = db_manager
        self.course_id = course_id
        self.callback = callback
        self.user_role = user_role
        self.user_id = user_id
        self.teacher_id = teacher_id

        # Проверка прав (админ ИЛИ учитель)
        if user_role not in ['admin', 'teacher']:
            messagebox.showwarning("Доступ запрещен",
                                   "Только администратор или преподаватель могут редактировать курсы")
            return

        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Редактирование курса")
        self.dialog.geometry("550x650")
        self.dialog.configure(bg=Theme.BACKGROUND)
        self.dialog.transient(parent)
        self.dialog.grab_set()

        self.center_dialog()

        # Загружаем данные курса
        self.course_data = self.db_manager.get_course(course_id)

        if not self.course_data:
            messagebox.showerror("Ошибка", "Курс не найден")
            self.dialog.destroy()
            return

        # Для учителя проверяем, что это его курс
        if user_role == 'teacher' and self.teacher_id:
            course_teacher_id = self.course_data.get('teacher_id')
            if course_teacher_id != self.teacher_id:
                messagebox.showwarning("Доступ запрещен",
                                       f"Вы можете редактировать только свои курсы.\nЭтот курс ведет другой преподаватель.")
                self.dialog.destroy()
                return

        self.create_widgets()

    def center_dialog(self):
        """Центрирует диалоговое окно"""
        self.dialog.update_idletasks()
        width = self.dialog.winfo_width()
        height = self.dialog.winfo_height()
        x = (self.dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (height // 2)
        self.dialog.geometry(f'{width}x{height}+{x}+{y}')

    def create_widgets(self):
        """Создает элементы диалога"""
        # Заголовок
        title_label = tk.Label(self.dialog,
                               text=f"✏️ Редактирование: {self.course_data.get('title')}",
                               font=(Theme.FONT_FAMILY, 14, "bold"),
                               bg=Theme.BACKGROUND,
                               fg=Theme.PRIMARY_BLUE)
        title_label.pack(pady=(20, 15))

        # ID курса
        id_label = tk.Label(self.dialog,
                            text=f"ID: {self.course_id}",
                            font=(Theme.FONT_FAMILY, 10),
                            bg=Theme.BACKGROUND,
                            fg=Theme.GRAY)
        id_label.pack(pady=(0, 20))

        # Основной фрейм
        form_frame = tk.Frame(self.dialog, bg=Theme.BACKGROUND)
        form_frame.pack(fill="both", expand=True, padx=30, pady=10)

        row = 0

        # Название курса
        tk.Label(form_frame, text="Название курса*:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=row, column=0, sticky="w", pady=5)
        self.title_entry = tk.Entry(form_frame, width=35)
        self.title_entry.grid(row=row, column=1, sticky="ew", pady=5)
        self.title_entry.insert(0, self.course_data.get('title', ''))
        row += 1

        # Описание
        tk.Label(form_frame, text="Описание:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=row, column=0, sticky="nw", pady=5)
        self.description_text = tk.Text(form_frame, height=4, width=30)
        self.description_text.grid(row=row, column=1, sticky="ew", pady=5)
        self.description_text.insert("1.0", self.course_data.get('description', '') or '')
        row += 1

        # Преподаватель
        tk.Label(form_frame, text="Преподаватель:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=row, column=0, sticky="w", pady=5)

        if self.user_role == 'admin':
            # Админ может менять
            teachers = self.db_manager.get_all_active_teachers()
            teacher_options = ["Не назначен"] + [
                f"{t['last_name']} {t['first_name']} {t.get('patronymic', '')}"
                for t in teachers
            ]

            current_teacher = "Не назначен"
            if self.course_data.get('teacher_last_name'):
                current_teacher = f"{self.course_data.get('teacher_last_name')} {self.course_data.get('teacher_first_name')} {self.course_data.get('teacher_patronymic', '')}".strip()

            self.teacher_var = tk.StringVar(value=current_teacher)
            self.teacher_combo = ttk.Combobox(form_frame,
                                              textvariable=self.teacher_var,
                                              values=teacher_options,
                                              state="readonly",
                                              width=28)
            self.teacher_combo.grid(row=row, column=1, sticky="ew", pady=5)
        else:
            # Учитель только просмотр
            current_teacher = "Не назначен"
            if self.course_data.get('teacher_last_name'):
                current_teacher = f"{self.course_data.get('teacher_last_name')} {self.course_data.get('teacher_first_name')}"

            teacher_label = tk.Label(form_frame,
                                     text=f"{current_teacher} (Вы)" if self.teacher_id and self.course_data.get(
                                         'teacher_id') == self.teacher_id else current_teacher,
                                     bg=Theme.BACKGROUND,
                                     fg=Theme.GRAY)
            teacher_label.grid(row=row, column=1, sticky="w", pady=5)
            self.teacher_var = tk.StringVar(value=current_teacher)
        row += 1

        # Тип курса
        tk.Label(form_frame, text="Тип курса*:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=row, column=0, sticky="w", pady=5)
        self.course_type_var = tk.StringVar(value=self.course_data.get('course_type', 'Обязательный'))
        self.course_type_combo = ttk.Combobox(form_frame,
                                              textvariable=self.course_type_var,
                                              values=["Обязательный", "Факультативный", "По выбору"],
                                              state="readonly",
                                              width=28)
        self.course_type_combo.grid(row=row, column=1, sticky="ew", pady=5)
        row += 1

        # Семестр
        tk.Label(form_frame, text="Семестр*:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=row, column=0, sticky="w", pady=5)
        self.semester_var = tk.StringVar(value=str(self.course_data.get('semester', 1)))
        self.semester_combo = ttk.Combobox(form_frame,
                                           textvariable=self.semester_var,
                                           values=[str(i) for i in range(1, 9)],
                                           state="readonly",
                                           width=28)
        self.semester_combo.grid(row=row, column=1, sticky="ew", pady=5)
        row += 1

        # Часы (всего)
        tk.Label(form_frame, text="Часы всего:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=row, column=0, sticky="w", pady=5)
        self.hours_total_var = tk.StringVar(value=str(self.course_data.get('hours_total', 36)))
        self.hours_total_spinbox = tk.Spinbox(form_frame,
                                              from_=0, to=300, increment=18,
                                              textvariable=self.hours_total_var,
                                              width=27)
        self.hours_total_spinbox.grid(row=row, column=1, sticky="ew", pady=5)
        row += 1

        # Часы лекции
        tk.Label(form_frame, text="Часы лекции:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=row, column=0, sticky="w", pady=5)
        self.hours_lecture_var = tk.StringVar(value=str(self.course_data.get('hours_lecture', 18)))
        self.hours_lecture_spinbox = tk.Spinbox(form_frame,
                                                from_=0, to=300, increment=9,
                                                textvariable=self.hours_lecture_var,
                                                width=27)
        self.hours_lecture_spinbox.grid(row=row, column=1, sticky="ew", pady=5)
        row += 1

        # Часы практики
        tk.Label(form_frame, text="Часы практики:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=row, column=0, sticky="w", pady=5)
        self.hours_practice_var = tk.StringVar(value=str(self.course_data.get('hours_practice', 18)))
        self.hours_practice_spinbox = tk.Spinbox(form_frame,
                                                 from_=0, to=300, increment=9,
                                                 textvariable=self.hours_practice_var,
                                                 width=27)
        self.hours_practice_spinbox.grid(row=row, column=1, sticky="ew", pady=5)
        row += 1

        # Статус курса
        tk.Label(form_frame, text="Статус курса:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=row, column=0, sticky="w", pady=5)
        self.is_active_var = tk.BooleanVar(value=self.course_data.get('is_active', True))
        self.is_active_check = tk.Checkbutton(form_frame,
                                              text="Активен",
                                              variable=self.is_active_var,
                                              bg=Theme.BACKGROUND,
                                              fg=Theme.GRAY)
        self.is_active_check.grid(row=row, column=1, sticky="w", pady=5)
        row += 1

        # Кнопки
        button_frame = tk.Frame(self.dialog, bg=Theme.BACKGROUND)
        button_frame.pack(pady=20)

        # Кнопка Сохранить
        save_btn = tk.Button(button_frame,
                             text="💾 Сохранить изменения",
                             command=self.save_changes,
                             bg=Theme.GREEN,
                             fg=Theme.WHITE,
                             font=(Theme.FONT_FAMILY, 11),
                             padx=20,
                             pady=8)
        save_btn.pack(side="left", padx=5)

        # Кнопка Отмена
        cancel_btn = tk.Button(button_frame,
                               text="❌ Отмена",
                               command=self.dialog.destroy,
                               bg=Theme.RED,
                               fg=Theme.WHITE,
                               font=(Theme.FONT_FAMILY, 11),
                               padx=20,
                               pady=8)
        cancel_btn.pack(side="left", padx=5)

        # Кнопка Удалить (ТОЛЬКО админ)
        if self.user_role == 'admin':
            action_frame = tk.Frame(self.dialog, bg=Theme.BACKGROUND)
            action_frame.pack(pady=(0, 10))

            # Кнопка Деактивировать (сделать неактивным)
            deactivate_btn = tk.Button(action_frame,
                                       text="⏸️ Деактивировать курс",
                                       command=self.deactivate_course,
                                       bg="#F59E0B",
                                       fg=Theme.WHITE,
                                       font=(Theme.FONT_FAMILY, 10),
                                       padx=15,
                                       pady=6)
            deactivate_btn.pack(side="left", padx=5)

            # Кнопка Удалить (полное удаление)
            delete_btn = tk.Button(action_frame,
                                   text="🗑️ Полностью удалить курс",
                                   command=self.delete_course_permanent,
                                   bg="#DC2626",
                                   fg=Theme.WHITE,
                                   font=(Theme.FONT_FAMILY, 10),
                                   padx=15,
                                   pady=6)
            delete_btn.pack(side="left", padx=5)

    def save_changes(self):
        """Сохраняет изменения курса"""
        try:
            title = self.title_entry.get().strip()
            if not title:
                messagebox.showwarning("Проверка данных", "Введите название курса")
                return

            # Определяем teacher_id
            teacher_id = None
            if self.user_role == 'admin':
                selected_teacher = self.teacher_var.get()
                if selected_teacher != "Не назначен" and selected_teacher:
                    teachers = self.db_manager.get_all_active_teachers()
                    for teacher in teachers:
                        teacher_full_name = f"{teacher['last_name']} {teacher['first_name']} {teacher.get('patronymic', '')}".strip()
                        if teacher_full_name == selected_teacher:
                            teacher_id = teacher['teacher_id']
                            break
            else:
                # Учитель не может менять преподавателя
                teacher_id = self.course_data.get('teacher_id')

            course_data = {
                'title': title,
                'description': self.description_text.get("1.0", tk.END).strip() or None,
                'teacher_id': teacher_id,
                'hours_total': int(self.hours_total_var.get()),
                'hours_lecture': int(self.hours_lecture_var.get()),
                'hours_practice': int(self.hours_practice_var.get()),
                'course_type': self.course_type_var.get(),
                'semester': int(self.semester_var.get()),
                'is_active': self.is_active_var.get()
            }

            if self.db_manager.update_course(self.course_id, course_data):
                messagebox.showinfo("Успех", "Данные курса обновлены!")
                self.dialog.destroy()

                if self.callback:
                    self.callback()
            else:
                messagebox.showerror("Ошибка", "Не удалось обновить данные курса")

        except ValueError as e:
            messagebox.showerror("Ошибка", f"Некорректные данные: {e}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось обновить курс: {e}")

    def deactivate_course(self):
        """Деактивирует курс (делает неактивным)"""
        if messagebox.askyesno("Подтверждение",
                               f"Вы уверены, что хотите деактивировать курс '{self.course_data.get('title')}'?\n"
                               "Курс останется в системе, но будет помечен как неактивный."):
            try:
                course_data = {'is_active': False}
                if self.db_manager.update_course(self.course_id, course_data):
                    messagebox.showinfo("Успех", "Курс деактивирован")
                    self.dialog.destroy()

                    if self.callback:
                        self.callback()
                else:
                    messagebox.showerror("Ошибка", "Не удалось деактивировать курс")

            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при деактивации: {e}")

    def delete_course_permanent(self):
        """Полностью удаляет курс из базы данных"""
        if messagebox.askyesno("ПОДТВЕРЖДЕНИЕ УДАЛЕНИЯ",
                               "ВНИМАНИЕ! Это действие НЕОБРАТИМО!\n\n"
                               f"Вы уверены, что хотите полностью удалить курс '{self.course_data.get('title')}'?\n"
                               "Все данные о курсе, включая оценки и записи студентов, будут удалены."):
            try:
                if self.db_manager.delete_course_permanent(self.course_id):
                    messagebox.showinfo("Успех", f"Курс '{self.course_data.get('title')}' полностью удален из системы")
                    self.dialog.destroy()

                    if self.callback:
                        self.callback()
                else:
                    messagebox.showerror("Ошибка", "Не удалось удалить курс")

            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при удалении: {e}")


class ManageGradesDialog:
    """Диалоговое окно для управления оценками"""

    def __init__(self, parent, db_manager, course_id, callback=None, user_role=None, teacher_id=None, teacher_name=None):
        self.parent = parent
        self.db_manager = db_manager
        self.course_id = course_id
        self.callback = callback
        self.user_role = user_role
        self.teacher_id = teacher_id
        self.teacher_name = teacher_name  # Новый параметр - имя преподавателя

        # Только преподаватель своего курса или админ
        if user_role not in ['admin', 'teacher']:
            messagebox.showwarning("Доступ запрещен",
                                   "Только преподаватель или администратор могут управлять оценками")
            return

        # Для преподавателя проверяем, что это его курс
        if user_role == 'teacher' and teacher_id:
            course_teacher_id = db_manager.get_course_teacher_id(course_id)
            if course_teacher_id != teacher_id:
                messagebox.showwarning("Доступ запрещен",
                                       "Вы можете управлять оценками только для своих курсов")
                return

        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Управление оценками")
        self.dialog.geometry("1100x750")  # Увеличил для удобства
        self.dialog.configure(bg=Theme.BACKGROUND)
        self.dialog.transient(parent)
        self.dialog.grab_set()

        self.center_dialog()

        # Загружаем данные курса
        self.course_data = self.db_manager.get_course(course_id)
        if not self.course_data:
            messagebox.showerror("Ошибка", "Курс не найден")
            self.dialog.destroy()
            return

        self.create_widgets()
        self.load_students()

    def center_dialog(self):
        """Центрирует диалоговое окно"""
        self.dialog.update_idletasks()
        width = self.dialog.winfo_width()
        height = self.dialog.winfo_height()
        x = (self.dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (height // 2)
        self.dialog.geometry(f'{width}x{height}+{x}+{y}')

    def create_widgets(self):
        """Создает элементы диалога"""
        # Заголовок
        title_label = tk.Label(self.dialog,
                               text=f"📊 Управление оценками: {self.course_data.get('title')}",
                               font=(Theme.FONT_FAMILY, 14, "bold"),
                               bg=Theme.BACKGROUND,
                               fg=Theme.PRIMARY_BLUE)
        title_label.pack(pady=(15, 10))

        # Основной фрейм
        main_frame = tk.Frame(self.dialog, bg=Theme.BACKGROUND)
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Слева: список студентов
        left_frame = tk.Frame(main_frame, bg=Theme.BACKGROUND)
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        tk.Label(left_frame, text="Студенты на курсе:",
                 font=(Theme.FONT_FAMILY, 11, "bold"),
                 bg=Theme.BACKGROUND,
                 fg=Theme.GRAY).pack(anchor="w", pady=(0, 5))

        # Таблица студентов
        columns = ("ID", "Фамилия", "Имя", "Группа", "Статус")
        self.students_tree = ttk.Treeview(left_frame, columns=columns, show="headings", height=15)

        col_widths = [40, 120, 100, 80, 100]
        for col, width in zip(columns, col_widths):
            self.students_tree.heading(col, text=col)
            self.students_tree.column(col, width=width, anchor="center")

        scrollbar = ttk.Scrollbar(left_frame, orient="vertical", command=self.students_tree.yview)
        self.students_tree.configure(yscrollcommand=scrollbar.set)

        self.students_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Привязываем событие выбора
        self.students_tree.bind('<<TreeviewSelect>>', self.on_student_select)

        # Справа: оценки выбранного студента
        right_frame = tk.Frame(main_frame, bg=Theme.BACKGROUND)
        right_frame.pack(side="right", fill="both", expand=True)

        tk.Label(right_frame, text="Оценки студента:",
                 font=(Theme.FONT_FAMILY, 11, "bold"),
                 bg=Theme.BACKGROUND,
                 fg=Theme.GRAY).pack(anchor="w", pady=(0, 5))

        # Таблица оценок
        columns2 = ("Тип", "Работа", "Оценка", "Дата", "Преподаватель")
        self.grades_tree = ttk.Treeview(right_frame, columns=columns2, show="headings", height=8)

        col_widths2 = [100, 150, 80, 100, 150]
        for col, width in zip(columns2, col_widths2):
            self.grades_tree.heading(col, text=col)
            self.grades_tree.column(col, width=width, anchor="center")

        scrollbar2 = ttk.Scrollbar(right_frame, orient="vertical", command=self.grades_tree.yview)
        self.grades_tree.configure(yscrollcommand=scrollbar2.set)

        self.grades_tree.pack(side="left", fill="both", expand=True)
        scrollbar2.pack(side="right", fill="y")

        # Панель управления оценками (ВСЕ ПОЛЯ В ОДНОМ СТОЛБИКЕ)
        grade_controls = tk.Frame(right_frame, bg=Theme.BACKGROUND)
        grade_controls.pack(fill="x", pady=(10, 0), padx=20)

        # Тип работы
        tk.Label(grade_controls, text="Тип работы:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY, font=(Theme.FONT_FAMILY, 10)).pack(anchor="w", pady=(5, 0))
        self.grade_type_var = tk.StringVar(value="Экзамен")
        self.grade_type_combo = ttk.Combobox(grade_controls,
                                             textvariable=self.grade_type_var,
                                             values=["Экзамен", "Зачет", "Лабораторная работа", "Контрольная работа",
                                                     "Курсовая работа", "Тест", "Домашняя работа", "Проект"],
                                             state="readonly",
                                             width=40)
        self.grade_type_combo.pack(anchor="w", pady=(0, 10), fill="x")

        # Название работы
        tk.Label(grade_controls, text="Название работы:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY, font=(Theme.FONT_FAMILY, 10)).pack(anchor="w", pady=(0, 0))
        self.assignment_entry = tk.Entry(grade_controls, width=42)
        self.assignment_entry.pack(anchor="w", pady=(0, 10), fill="x")

        # Оценка
        tk.Label(grade_controls, text="Оценка (0-100):",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY, font=(Theme.FONT_FAMILY, 10)).pack(anchor="w", pady=(0, 0))
        
        grade_value_frame = tk.Frame(grade_controls, bg=Theme.BACKGROUND)
        grade_value_frame.pack(anchor="w", pady=(0, 10), fill="x")
        
        self.grade_value_var = tk.StringVar(value="0")
        self.grade_value_spinbox = tk.Spinbox(grade_value_frame,
                                              from_=0, to=100, increment=1,
                                              textvariable=self.grade_value_var,
                                              width=15)
        self.grade_value_spinbox.pack(side="left", padx=(0, 10))
        
        tk.Label(grade_value_frame, text="Преподаватель:", 
                 bg=Theme.BACKGROUND, fg=Theme.GRAY, 
                 font=(Theme.FONT_FAMILY, 10)).pack(side="left", padx=(10, 5))
        
        teacher_display_name = self.teacher_name if self.teacher_name else "Не указан"
        self.teacher_label = tk.Label(grade_value_frame,
                                      text=f"{teacher_display_name}",
                                      bg=Theme.BACKGROUND,
                                      fg=Theme.PRIMARY_BLUE,
                                      font=(Theme.FONT_FAMILY, 10))
        self.teacher_label.pack(side="left")

        # Дата
        tk.Label(grade_controls, text="Дата (ДД.ММ.ГГГГ):",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY, font=(Theme.FONT_FAMILY, 10)).pack(anchor="w", pady=(0, 0))
        
        date_frame = tk.Frame(grade_controls, bg=Theme.BACKGROUND)
        date_frame.pack(anchor="w", pady=(0, 15), fill="x")
        
        self.grade_date_entry = tk.Entry(date_frame, width=15)
        self.grade_date_entry.pack(side="left", padx=(0, 10))
        # Устанавливаем текущую дату по умолчанию
        self.grade_date_entry.insert(0, datetime.now().strftime("%d.%m.%Y"))
        
        # Кнопка сегодня
        today_btn = tk.Button(date_frame,
                              text="Сегодня",
                              command=lambda: self.grade_date_entry.delete(0, tk.END) or 
                                            self.grade_date_entry.insert(0, datetime.now().strftime("%d.%m.%Y")),
                              bg=Theme.LIGHT_BLUE,
                              fg=Theme.PRIMARY_BLUE,
                              font=(Theme.FONT_FAMILY, 9),
                              padx=10,
                              pady=2)
        today_btn.pack(side="left")

        # Кнопки управления
        button_frame = tk.Frame(right_frame, bg=Theme.BACKGROUND)
        button_frame.pack(fill="x", pady=(15, 0), padx=20)

        self.add_grade_btn = tk.Button(button_frame,
                                       text="➕ Добавить оценку",
                                       command=self.add_grade,
                                       bg=Theme.GREEN,
                                       fg=Theme.WHITE,
                                       font=(Theme.FONT_FAMILY, 10),
                                       padx=15,
                                       pady=6,
                                       state="disabled")
        self.add_grade_btn.pack(side="left", padx=(0, 5))

        self.edit_grade_btn = tk.Button(button_frame,
                                        text="✏️ Редактировать",
                                        command=self.edit_selected_grade,
                                        bg=Theme.LIGHT_BLUE,
                                        fg=Theme.PRIMARY_BLUE,
                                        font=(Theme.FONT_FAMILY, 10),
                                        padx=15,
                                        pady=6,
                                        state="disabled")
        self.edit_grade_btn.pack(side="left", padx=5)

        self.delete_grade_btn = tk.Button(button_frame,
                                          text="🗑️ Удалить",
                                          command=self.delete_selected_grade,
                                          bg=Theme.RED,
                                          fg=Theme.WHITE,
                                          font=(Theme.FONT_FAMILY, 10),
                                          padx=15,
                                          pady=6,
                                          state="disabled")
        self.delete_grade_btn.pack(side="left", padx=5)

        # Кнопки внизу
        bottom_frame = tk.Frame(self.dialog, bg=Theme.BACKGROUND)
        bottom_frame.pack(pady=(10, 20))

        stats_btn = tk.Button(bottom_frame,
                              text="📊 Статистика курса",
                              command=self.show_course_statistics,
                              bg=Theme.SECONDARY_BLUE,
                              fg=Theme.WHITE,
                              font=(Theme.FONT_FAMILY, 10),
                              padx=20,
                              pady=8)
        stats_btn.pack(side="left", padx=5)

        close_btn = tk.Button(bottom_frame,
                              text="✖ Закрыть",
                              command=self.dialog.destroy,
                              bg=Theme.GRAY,
                              fg=Theme.WHITE,
                              font=(Theme.FONT_FAMILY, 10),
                              padx=20,
                              pady=8)
        close_btn.pack(side="left", padx=5)

        # Переменные для хранения выбранных данных
        self.selected_student_id = None
        self.selected_enrollment_id = None
        self.selected_grade_id = None

    def load_students(self):
        """Загружает студентов на курс"""
        for item in self.students_tree.get_children():
            self.students_tree.delete(item)

        try:
            students = self.db_manager.get_students_on_course(self.course_id)

            for student in students:
                self.students_tree.insert("", "end", values=(
                    student.get('student_id'),
                    student.get('last_name'),
                    student.get('first_name'),
                    student.get('group_name'),
                    student.get('completion_status')
                ), tags=(student.get('enrollment_id'),))

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить студентов: {e}")

    def on_student_select(self, event):
        """Обрабатывает выбор студента"""
        selection = self.students_tree.selection()

        if selection:
            item = self.students_tree.item(selection[0])
            self.selected_student_id = item['values'][0]
            self.selected_enrollment_id = item['tags'][0] if item['tags'] else None

            self.add_grade_btn.config(state="normal")
            self.load_grades()
        else:
            self.selected_student_id = None
            self.selected_enrollment_id = None
            self.add_grade_btn.config(state="disabled")
            self.clear_grades()

    def load_grades(self):
        """Загружает оценки выбранного студента"""
        if not self.selected_student_id:
            return

        # Очищаем таблицу
        for item in self.grades_tree.get_children():
            self.grades_tree.delete(item)

        try:
            grades = self.db_manager.get_grades_for_student(self.selected_student_id, self.course_id)

            for grade in grades:
                teacher_name = grade.get('teacher_name', 'Не указан')
                if not teacher_name or teacher_name == 'None None':
                    teacher_name = 'Не указан'
                    
                self.grades_tree.insert("", "end", values=(
                    grade.get('grade_type'),
                    grade.get('assignment_name'),
                    f"{grade.get('grade_value'):.1f}",
                    grade.get('graded_at').strftime("%d.%m.%Y") if grade.get('graded_at') else "",
                    teacher_name
                ), tags=(grade.get('grade_id'),))

            # Привязываем событие выбора оценки
            self.grades_tree.bind('<<TreeviewSelect>>', self.on_grade_select)

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить оценки: {e}")

        # Сброс выбранной оценки
        self.selected_grade_id = None
        self.edit_grade_btn.config(state="disabled")
        self.delete_grade_btn.config(state="disabled")

    def clear_grades(self):
        """Очищает таблицу оценок"""
        for item in self.grades_tree.get_children():
            self.grades_tree.delete(item)

        self.selected_grade_id = None
        self.edit_grade_btn.config(state="disabled")
        self.delete_grade_btn.config(state="disabled")

    def on_grade_select(self, event):
        """Обрабатывает выбор оценки"""
        selection = self.grades_tree.selection()

        if selection:
            item = self.grades_tree.item(selection[0])
            self.selected_grade_id = item['tags'][0] if item['tags'] else None

            self.edit_grade_btn.config(state="normal")
            self.delete_grade_btn.config(state="normal")

            # Заполняем поля данными выбранной оценки
            if self.selected_grade_id:
                try:
                    # Получаем данные оценки
                    self.grade_type_var.set(item['values'][0])
                    self.assignment_entry.delete(0, tk.END)
                    self.assignment_entry.insert(0, item['values'][1])  # Название работы
                    self.grade_value_var.set(item['values'][2].replace(',', '.'))
                    
                    # Парсим дату
                    date_str = item['values'][3]
                    if date_str:
                        self.grade_date_entry.delete(0, tk.END)
                        self.grade_date_entry.insert(0, date_str)
                except Exception as e:
                    print(f"Ошибка при заполнении полей: {e}")
        else:
            self.selected_grade_id = None
            self.edit_grade_btn.config(state="disabled")
            self.delete_grade_btn.config(state="disabled")

    def add_grade(self):
        """Добавляет новую оценку"""
        if not self.selected_enrollment_id:
            messagebox.showwarning("Выбор", "Выберите студента")
            return

        try:
            # Проверяем название работы
            assignment_name = self.assignment_entry.get().strip()
            if not assignment_name:
                messagebox.showwarning("Ошибка", "Введите название работы")
                return

            # Проверяем оценку
            grade_value = float(self.grade_value_var.get().replace(',', '.'))
            if grade_value < 0 or grade_value > 100:
                messagebox.showwarning("Ошибка", "Оценка должна быть в диапазоне 0-100")
                return

            # Парсим дату
            date_str = self.grade_date_entry.get().strip()
            if date_str:
                try:
                    graded_at = datetime.strptime(date_str, "%d.%m.%Y").date()
                except ValueError:
                    messagebox.showwarning("Ошибка", "Некорректный формат даты. Используйте ДД.ММ.ГГГГ")
                    return
            else:
                graded_at = datetime.now().date()

            # Подготавливаем данные оценки
            grade_data = {
                'grade_value': grade_value,
                'grade_type': self.grade_type_var.get(),
                'assignment_name': assignment_name,  # Используем введенное название
                'graded_at': graded_at,
                'teacher_id': self.teacher_id  # Автоматически используем ID текущего преподавателя
            }

            # Добавляем оценку в базу
            grade_id = self.db_manager.add_grade(self.selected_enrollment_id, grade_data)

            if grade_id:
                messagebox.showinfo("Успех", "Оценка добавлена")

                # Очищаем поля
                self.assignment_entry.delete(0, tk.END)
                self.grade_value_var.set("0")
                self.grade_date_entry.delete(0, tk.END)
                self.grade_date_entry.insert(0, datetime.now().strftime("%d.%m.%Y"))

                # Обновляем список оценок
                self.load_grades()
            else:
                messagebox.showerror("Ошибка", "Не удалось добавить оценку")

        except ValueError:
            messagebox.showerror("Ошибка", "Некорректное значение оценки")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось добавить оценку: {e}")
            print(f"Детали ошибки: {e}")

    def edit_selected_grade(self):
        """Редактирует выбранную оценку"""
        if not self.selected_grade_id:
            messagebox.showwarning("Выбор", "Выберите оценку для редактирования")
            return

        try:
            # Проверяем название работы
            assignment_name = self.assignment_entry.get().strip()
            if not assignment_name:
                messagebox.showwarning("Ошибка", "Введите название работы")
                return

            # Проверяем оценку
            grade_value = float(self.grade_value_var.get().replace(',', '.'))
            if grade_value < 0 or grade_value > 100:
                messagebox.showwarning("Ошибка", "Оценка должна быть в диапазоне 0-100")
                return

            # Парсим дату
            date_str = self.grade_date_entry.get().strip()
            if date_str:
                try:
                    graded_at = datetime.strptime(date_str, "%d.%m.%Y").date()
                except ValueError:
                    messagebox.showwarning("Ошибка", "Некорректный формат даты. Используйте ДД.ММ.ГГГГ")
                    return
            else:
                graded_at = datetime.now().date()

            # Подготавливаем данные для обновления
            grade_data = {
                'grade_value': grade_value,
                'grade_type': self.grade_type_var.get(),
                'assignment_name': assignment_name,
                'graded_at': graded_at
            }

            # Обновляем оценку
            if self.db_manager.update_grade(self.selected_grade_id, grade_data):
                messagebox.showinfo("Успех", "Оценка обновлена")
                self.load_grades()
            else:
                messagebox.showerror("Ошибка", "Не удалось обновить оценку")

        except ValueError:
            messagebox.showerror("Ошибка", "Некорректное значение оценки")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось обновить оценку: {e}")

    def delete_selected_grade(self):
        """Удаляет выбранную оценку"""
        if not self.selected_grade_id:
            messagebox.showwarning("Выбор", "Выберите оценку для удаления")
            return

        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить эту оценку?"):
            try:
                if self.db_manager.delete_grade(self.selected_grade_id):
                    messagebox.showinfo("Успех", "Оценка удалена")
                    self.load_grades()
                else:
                    messagebox.showerror("Ошибка", "Не удалось удалить оценку")

            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при удалении: {e}")

    def show_course_statistics(self):
        """Показывает статистику курса"""
        try:
            avg_grade = self.db_manager.get_course_average_grade(self.course_id)
            students = self.db_manager.get_students_on_course(self.course_id)

            stats_text = f"📊 Статистика курса '{self.course_data.get('title')}':\n\n"
            stats_text += f"• Всего студентов: {len(students)}\n"

            if avg_grade:
                stats_text += f"• Средний балл по курсу: {avg_grade:.2f}\n"
            else:
                stats_text += "• Средний балл: нет данных\n"

            # Считаем распределение оценок
            grade_count = {'отлично': 0, 'хорошо': 0, 'удовлетворительно': 0, 'неудовлетворительно': 0}

            for student in students:
                grades = self.db_manager.get_grades_for_student(student['student_id'], self.course_id)
                if grades:
                    student_avg = sum(g['grade_value'] for g in grades) / len(grades)
                    if student_avg >= 85:
                        grade_count['отлично'] += 1
                    elif student_avg >= 70:
                        grade_count['хорошо'] += 1
                    elif student_avg >= 60:
                        grade_count['удовлетворительно'] += 1
                    else:
                        grade_count['неудовлетворительно'] += 1

            stats_text += f"\n📈 Распределение по успеваемости:\n"
            stats_text += f"  • Отлично (≥85): {grade_count['отлично']}\n"
            stats_text += f"  • Хорошо (70-84): {grade_count['хорошо']}\n"
            stats_text += f"  • Удовлетворительно (60-69): {grade_count['удовлетворительно']}\n"
            stats_text += f"  • Неудовлетворительно (<60): {grade_count['неудовлетворительно']}\n"

            messagebox.showinfo("Статистика курса", stats_text)

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось получить статистику: {e}")


class StudentGradesDialog:
    """Диалоговое окно для просмотра оценок студента"""

    def __init__(self, parent, db_manager, student_id, student_name=None, user_role=None):
        self.parent = parent
        self.db_manager = db_manager
        self.student_id = student_id
        self.student_name = student_name
        self.user_role = user_role

        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Оценки студента")
        self.dialog.geometry("900x500")  # Увеличил ширину
        self.dialog.configure(bg=Theme.BACKGROUND)
        self.dialog.transient(parent)
        self.dialog.grab_set()

        self.center_dialog()
        self.create_widgets()
        self.load_grades()

    def center_dialog(self):
        """Центрирует диалоговое окно"""
        self.dialog.update_idletasks()
        width = self.dialog.winfo_width()
        height = self.dialog.winfo_height()
        x = (self.dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (height // 2)
        self.dialog.geometry(f'{width}x{height}+{x}+{y}')

    def create_widgets(self):
        """Создает элементы диалога"""
        # Заголовок
        title_text = "📚 Оценки студента"
        if self.student_name:
            title_text += f": {self.student_name}"

        title_label = tk.Label(self.dialog,
                               text=title_text,
                               font=(Theme.FONT_FAMILY, 14, "bold"),
                               bg=Theme.BACKGROUND,
                               fg=Theme.PRIMARY_BLUE)
        title_label.pack(pady=(15, 10))

        # Основной фрейм
        main_frame = tk.Frame(self.dialog, bg=Theme.BACKGROUND)
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Таблица оценок
        columns = ("Курс", "Тип работы", "Работа", "Оценка", "Дата", "Преподаватель")
        self.grades_tree = ttk.Treeview(main_frame, columns=columns, show="headings", height=15)

        col_widths = [150, 120, 150, 80, 100, 150]
        for col, width in zip(columns, col_widths):
            self.grades_tree.heading(col, text=col)
            self.grades_tree.column(col, width=width, anchor="center")

        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=self.grades_tree.yview)
        self.grades_tree.configure(yscrollcommand=scrollbar.set)

        self.grades_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Статистика
        stats_frame = tk.Frame(self.dialog, bg=Theme.BACKGROUND)
        stats_frame.pack(fill="x", padx=20, pady=10)

        self.stats_label = tk.Label(stats_frame,
                                    text="Загрузка статистики...",
                                    font=(Theme.FONT_FAMILY, 10),
                                    bg=Theme.BACKGROUND,
                                    fg=Theme.GRAY)
        self.stats_label.pack()

        # Кнопки
        button_frame = tk.Frame(self.dialog, bg=Theme.BACKGROUND)
        button_frame.pack(pady=(0, 15))

        close_btn = tk.Button(button_frame,
                              text="✖ Закрыть",
                              command=self.dialog.destroy,
                              bg=Theme.GRAY,
                              fg=Theme.WHITE,
                              font=(Theme.FONT_FAMILY, 10),
                              padx=20,
                              pady=8)
        close_btn.pack()

    def load_grades(self):
        """Загружает оценки студента"""
        for item in self.grades_tree.get_children():
            self.grades_tree.delete(item)

        try:
            grades = self.db_manager.get_grades_for_student(self.student_id)

            for grade in grades:
                teacher_name = grade.get('teacher_name', 'Не указан')
                if not teacher_name or teacher_name == 'None None':
                    teacher_name = 'Не указан'
                    
                self.grades_tree.insert("", "end", values=(
                    grade.get('course_title', ''),
                    grade.get('grade_type', ''),
                    grade.get('assignment_name', ''),
                    f"{grade.get('grade_value'):.1f}",
                    grade.get('graded_at').strftime("%d.%m.%Y") if grade.get('graded_at') else "",
                    teacher_name
                ))

            # Обновляем статистику
            self.update_statistics(grades)

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить оценки: {e}")

    def update_statistics(self, grades):
        """Обновляет статистику"""
        if not grades:
            self.stats_label.config(text="У студента нет оценок")
            return

        # Считаем средний балл
        total_grades = len(grades)
        avg_grade = sum(g['grade_value'] for g in grades) / total_grades

        # Считаем по курсам
        courses = {}
        for grade in grades:
            course_name = grade.get('course_title', '')
            if course_name not in courses:
                courses[course_name] = []
            courses[course_name].append(grade['grade_value'])

        stats_text = f"📊 Статистика: Средний балл: {avg_grade:.2f} | Всего оценок: {total_grades}"

        if len(courses) > 1:
            stats_text += f" | Курсов: {len(courses)}"

        self.stats_label.config(text=stats_text)


class EnrollStudentDialog:
    """Диалоговое окно для зачисления студента на курс"""

    def __init__(self, parent, db_manager, student_id=None, callback=None, user_role=None, teacher_id=None):
        self.parent = parent
        self.db_manager = db_manager
        self.student_id = student_id
        self.callback = callback
        self.user_role = user_role
        self.teacher_id = teacher_id

        # Только админ или преподаватель
        if user_role not in ['admin', 'teacher']:
            messagebox.showwarning("Доступ запрещен",
                                   "Только администратор или преподаватель могут зачислять студентов")
            return

        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Зачисление на курс")
        self.dialog.geometry("600x500")
        self.dialog.configure(bg=Theme.BACKGROUND)
        self.dialog.transient(parent)
        self.dialog.grab_set()

        self.center_dialog()
        self.create_widgets()
        self.load_courses()

    def center_dialog(self):
        """Центрирует диалоговое окно"""
        self.dialog.update_idletasks()
        width = self.dialog.winfo_width()
        height = self.dialog.winfo_height()
        x = (self.dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (height // 2)
        self.dialog.geometry(f'{width}x{height}+{x}+{y}')

    def create_widgets(self):
        """Создает элементы диалога"""
        # Заголовок
        title_label = tk.Label(self.dialog,
                               text="🎓 Зачисление студента на курс",
                               font=(Theme.FONT_FAMILY, 14, "bold"),
                               bg=Theme.BACKGROUND,
                               fg=Theme.PRIMARY_BLUE)
        title_label.pack(pady=(15, 10))

        # Основной фрейм
        main_frame = tk.Frame(self.dialog, bg=Theme.BACKGROUND)
        main_frame.pack(fill="both", expand=True, padx=30, pady=10)

        # Выбор студента (если не задан)
        if not self.student_id:
            tk.Label(main_frame, text="Студент:",
                     bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=0, column=0, sticky="w", pady=5)

            # Загружаем студентов
            students = self.db_manager.search_students({'status_code': 'active'})
            student_options = [f"{s['last_name']} {s['first_name']} ({s['group_name']})" for s in students]
            
            if not student_options:
                messagebox.showwarning("Ошибка", "Нет активных студентов для зачисления")
                self.dialog.destroy()
                return
                
            self.student_var = tk.StringVar(value=student_options[0])

            self.student_combo = ttk.Combobox(main_frame,
                                              textvariable=self.student_var,
                                              values=student_options,
                                              state="readonly",
                                              width=40)
            self.student_combo.grid(row=0, column=1, sticky="ew", pady=5, padx=(10, 0))

        # Выбор курса
        tk.Label(main_frame, text="Курс:",
                 bg=Theme.BACKGROUND, fg=Theme.GRAY).grid(row=1, column=0, sticky="w", pady=5)

        self.course_var = tk.StringVar()
        self.course_combo = ttk.Combobox(main_frame,
                                         textvariable=self.course_var,
                                         values=[],  # Будет заполнено
                                         state="readonly",
                                         width=40)
        self.course_combo.grid(row=1, column=1, sticky="ew", pady=5, padx=(10, 0))

        # Для преподавателя показываем только его курсы
        if self.user_role == 'teacher':
            tk.Label(main_frame, text="Примечание:",
                     bg=Theme.BACKGROUND, fg=Theme.ORANGE,
                     font=(Theme.FONT_FAMILY, 9, "italic")).grid(row=2, column=0, columnspan=2, sticky="w",
                                                                 pady=(10, 0))

            tk.Label(main_frame, text="Вы можете зачислять только на свои курсы",
                     bg=Theme.BACKGROUND, fg=Theme.ORANGE,
                     font=(Theme.FONT_FAMILY, 9, "italic")).grid(row=3, column=0, columnspan=2, sticky="w")

        # Информация о выбранном курсе
        self.course_info_label = tk.Label(main_frame,
                                          text="",
                                          bg=Theme.BACKGROUND,
                                          fg=Theme.GRAY,
                                          font=(Theme.FONT_FAMILY, 10),
                                          justify="left")
        self.course_info_label.grid(row=4, column=0, columnspan=2, sticky="w", pady=(15, 5))

        # Привязываем событие выбора курса
        self.course_combo.bind('<<ComboboxSelected>>', self.on_course_selected)

        # Кнопки
        button_frame = tk.Frame(self.dialog, bg=Theme.BACKGROUND)
        button_frame.pack(pady=20)

        enroll_btn = tk.Button(button_frame,
                               text="✅ Зачислить",
                               command=self.enroll_student,
                               bg=Theme.GREEN,
                               fg=Theme.WHITE,
                               font=(Theme.FONT_FAMILY, 11),
                               padx=20,
                               pady=8)
        enroll_btn.pack(side="left", padx=5)

        cancel_btn = tk.Button(button_frame,
                               text="❌ Отмена",
                               command=self.dialog.destroy,
                               bg=Theme.RED,
                               fg=Theme.WHITE,
                               font=(Theme.FONT_FAMILY, 11),
                               padx=20,
                               pady=8)
        cancel_btn.pack(side="left", padx=5)

    def load_courses(self):
        """Загружает доступные курсы"""
        try:
            if self.user_role == 'teacher' and self.teacher_id:
                # Только курсы преподавателя
                courses = self.db_manager.get_courses_for_teacher(self.teacher_id)
            else:
                # Все активные курсы для админа
                courses = self.db_manager.get_courses({'is_active': True})

            if not courses:
                messagebox.showwarning("Предупреждение", "Нет доступных курсов для зачисления")
                self.dialog.destroy()
                return

            course_options = [f"{c['title']} ({c.get('course_type', '')}, семестр {c.get('semester', '')})"
                              for c in courses]

            self.course_combo['values'] = course_options
            self.courses_data = courses  # Сохраняем данные курсов

            if course_options:
                self.course_combo.set(course_options[0])
                self.on_course_selected()

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить курсы: {e}")

    def on_course_selected(self, event=None):
        """Обработчик выбора курса"""
        selected_index = self.course_combo.current()
        if selected_index >= 0 and self.courses_data:
            course = self.courses_data[selected_index]

            teacher_name = ""
            if course.get('teacher_last_name'):
                teacher_name = f"{course.get('teacher_last_name')} {course.get('teacher_first_name')}"
                if course.get('teacher_patronymic'):
                    teacher_name += f" {course.get('teacher_patronymic')}"

            info_text = f"📚 Информация о курсе:\n"
            info_text += f"   • Преподаватель: {teacher_name}\n"
            info_text += f"   • Часы: {course.get('hours_total', 0)} (лекции: {course.get('hours_lecture', 0)}, практика: {course.get('hours_practice', 0)})\n"
            info_text += f"   • Тип: {course.get('course_type', '')}, Семестр: {course.get('semester', '')}"

            self.course_info_label.config(text=info_text)
            self.selected_course_id = course.get('course_id')

    def enroll_student(self):
        """Зачисляет студента на курс"""
        try:
            # Получаем student_id
            student_id = self.student_id
            if not student_id:
                # Получаем из выпадающего списка
                selected_student = self.student_var.get()
                if not selected_student:
                    messagebox.showwarning("Выбор", "Выберите студента")
                    return

                # Извлекаем ФИО из строки
                student_str = selected_student.split(' (')[0]  # "Иванов Иван"
                name_parts = student_str.split()
                
                if len(name_parts) >= 2:
                    last_name = name_parts[0]
                    first_name = name_parts[1]
                    
                    # Ищем студента по фамилии и имени
                    students = self.db_manager.search_students({'last_name': last_name, 'first_name': first_name})
                    
                    if not students:
                        messagebox.showerror("Ошибка", f"Студент '{student_str}' не найден")
                        return
                        
                    student_id = students[0]['student_id']
                    print(f"✅ Найден студент: ID={student_id}, {last_name} {first_name}")
                else:
                    messagebox.showerror("Ошибка", "Некорректный формат имени студента")
                    return

            # Проверяем, что студент еще не зачислен
            enrollment_id = self.db_manager.get_enrollment_id(student_id, self.selected_course_id)
            if enrollment_id:
                messagebox.showwarning("Предупреждение", "Студент уже зачислен на этот курс")
                return

            # Зачисляем студента
            enrollment_id = self.db_manager.enroll_student_to_course(student_id, self.selected_course_id)

            if enrollment_id:
                messagebox.showinfo("Успех", "Студент успешно зачислен на курс")
                self.dialog.destroy()

                if self.callback:
                    self.callback()
            else:
                messagebox.showerror("Ошибка", "Не удалось зачислить студента")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при зачислении: {e}")
            print(f"Детали ошибки: {e}")