"""
Главное окно СУСК с полным функционалом (исправленная версия)
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
from datetime import datetime

from frontend.theme import Theme
from frontend.dialogs import (
    AddStudentDialog, SearchDialog, EditStudentDialog, 
    AddCourseDialog, EditCourseDialog, ManageGradesDialog,
    StudentGradesDialog, EnrollStudentDialog
)
from backend.database_manager import DatabaseManager


class StudentManagementSystem:
    def __init__(self, user_id=None, username=None, role=None):
        self.root = tk.Tk()
        self.root.title("СУСК - Система учета студентов и курсов")
        self.root.geometry("1000x700")
        
        # Сохраняем информацию о пользователе
        self.user_id = user_id
        self.username = username
        self.user_role = role
        
        # Инициализируем db_manager как None
        self.db_manager = None
        
        # ПРИМЕНЯЕМ ТЕМУ
        Theme.apply_theme(self.root)
        
        # Подключение к базе данных
        if not self.connect_to_database():
            return  # Прерываем инициализацию если не удалось подключиться
        
        # Для teacher и student сохраняем ID
        self.teacher_id = None
        self.student_id = None
        
        # ПРОСТОЕ ИСПРАВЛЕНИЕ ДЛЯ УЧИТЕЛЯ И СТУДЕНТА
        if self.user_role == 'teacher':
            self.teacher_id = self.get_teacher_id_by_user_id_simple()
            print(f"🔍 Преподаватель ID: {self.teacher_id} (user_id: {self.user_id})")
        elif self.user_role == 'student':
            self.student_id = self.get_student_id_by_user_id_simple()
            print(f"🔍 Студент ID: {self.student_id} (user_id: {self.user_id})")
        
        # Создаем стили
        self.setup_styles()
        
        # Создаем меню
        self.create_menu()
        
        # Создаем виджеты
        self.create_widgets()
        
        # Загружаем начальные данные
        self.load_initial_data()

    def connect_to_database(self):
        """Подключается к базе данных, возвращает True если успешно"""
        try:
            self.db_manager = DatabaseManager({
                'host': 'localhost',
                'port': '5432',
                'database': 'student_course_db',
                'user': 'postgres',
                'password': 'hyhyhyjujuju'
            })
            
            # Тестируем подключение
            test_result = self.db_manager.execute_query("SELECT 1", fetch=True)
            if test_result:
                print("✅ Подключение к БД успешно")
                return True
            else:
                raise Exception("Не удалось выполнить тестовый запрос")
                
        except Exception as e:
            print(f"❌ Ошибка подключения к БД: {e}")
            
            # Простое сообщение об ошибке
            messagebox.showerror("Ошибка подключения к БД",
                               f"Не удалось подключиться к базе данных.\n\n"
                               f"Ошибка: {str(e)}\n\n"
                               f"Проверьте:\n"
                               f"1. Запущен ли PostgreSQL\n"
                               f"2. Правильный ли пароль\n"
                               f"3. Существует ли база 'student_course_db'")
            
            # Закрываем приложение
            self.root.destroy()
            return False

    def get_teacher_id_by_user_id_simple(self):
        """ПРОСТОЙ МЕТОД для получения teacher_id по user_id"""
        if not self.user_id or not self.db_manager:
            return None
        
        try:
            # Ищем преподавателя по user_id
            query = "SELECT teacher_id FROM teacher WHERE user_id = %s LIMIT 1;"
            result = self.db_manager.execute_query(query, (self.user_id,), fetch=True)
            
            if result and len(result) > 0:
                return result[0][0]
            
            # Если не нашли, берем первого преподавателя из базы
            query = "SELECT teacher_id FROM teacher LIMIT 1;"
            result = self.db_manager.execute_query(query, fetch=True)
            
            if result and len(result) > 0:
                return result[0][0]
            
            return 1  # Возвращаем 1 чтобы система работала
            
        except Exception as e:
            print(f"Ошибка при получении teacher_id: {e}")
            return 1

    def get_student_id_by_user_id_simple(self):
        """ПРОСТОЙ МЕТОД для получения student_id по user_id"""
        if not self.user_id or not self.db_manager:
            return None
        
        try:
            # Ищем студента с таким user_id
            query = """
            SELECT student_id FROM student 
            WHERE user_id = %s 
            LIMIT 1;
            """
            result = self.db_manager.execute_query(query, (self.user_id,), fetch=True)
            
            if result and len(result) > 0:
                return result[0][0]
            
            # Если не нашли, ищем любого активного студента
            query = """
            SELECT student_id FROM student 
            WHERE status_id = (SELECT status_id FROM student_status WHERE code = 'active')
            LIMIT 1;
            """
            result = self.db_manager.execute_query(query, fetch=True)
            
            if result and len(result) > 0:
                return result[0][0]
            
            return None
            
        except Exception as e:
            print(f"Ошибка при получении student_id: {e}")
            return None

    def create_menu(self):
        """Создает главное меню"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # Меню Файл
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="На главную", command=self.show_role_dashboard)
        file_menu.add_command(label="Экспорт статистики", command=self.export_statistics)
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.root.quit)

    def setup_styles(self):
        """Настраиваем стили для виджетов"""
        self.menu_button_style = {
            'bg': Theme.SECONDARY_BLUE,
            'fg': Theme.WHITE,
            'font': (Theme.FONT_FAMILY, 11, "bold"),
            'relief': 'flat',
            'padx': 15,
            'pady': 10,
            'cursor': 'hand2',
            'borderwidth': 0
        }
        
        self.home_button_style = {
            'bg': Theme.PRIMARY_BLUE,
            'fg': Theme.WHITE,
            'font': (Theme.FONT_FAMILY, 12, "bold"),
            'relief': 'flat',
            'padx': 15,
            'pady': 10,
            'cursor': 'hand2',
            'borderwidth': 0
        }
        
        self.action_button_style = {
            'bg': Theme.LIGHT_BLUE,
            'fg': Theme.PRIMARY_BLUE,
            'font': (Theme.FONT_FAMILY, 10),
            'relief': 'flat',
            'padx': 12,
            'pady': 6,
            'cursor': 'hand2'
        }
        
        # Стиль для Treeview
        style = ttk.Style()
        style.configure("Treeview",
                        background=Theme.WHITE,
                        foreground=Theme.GRAY,
                        rowheight=28,
                        fieldbackground=Theme.WHITE,
                        font=(Theme.FONT_FAMILY, 10))
        
        style.configure("Treeview.Heading",
                        background=Theme.PRIMARY_BLUE,
                        foreground=Theme.WHITE,
                        font=(Theme.FONT_FAMILY, 11, "bold"),
                        relief="flat")
        
        style.map('Treeview',
                  background=[('selected', Theme.LIGHT_BLUE)])

    def create_widgets(self):
        """Создаем виджеты интерфейса"""
        # Заголовок
        title_frame = tk.Frame(self.root, bg=Theme.PRIMARY_BLUE, height=80)
        title_frame.pack(fill="x")
        
        title_label = tk.Label(title_frame,
                              text=f"СУСК - Система учета студентов и курсов",
                              font=(Theme.FONT_FAMILY, 16, "bold"),
                              bg=Theme.PRIMARY_BLUE,
                              fg=Theme.WHITE)
        title_label.pack(pady=20)
        
        # Информация о пользователе
        if self.username:
            role_colors = {
                'admin': Theme.GREEN,
                'teacher': Theme.ORANGE,
                'student': Theme.LIGHT_BLUE
            }
            user_info_label = tk.Label(title_frame,
                                      text=f"👤 {self.username} ({self.user_role})",
                                      font=(Theme.FONT_FAMILY, 10, "bold"),
                                      bg=Theme.PRIMARY_BLUE,
                                      fg=role_colors.get(self.user_role, Theme.WHITE))
            user_info_label.pack(pady=(0, 5))
        
        # Основная панель с вкладками
        self.create_main_panel()
        
        # Статус бар
        self.create_status_bar()

    def create_main_panel(self):
        """Создает главную панель с вкладками и кнопками"""
        main_frame = tk.Frame(self.root, bg=Theme.BACKGROUND)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Верхняя панель с основными кнопками
        top_panel = tk.Frame(main_frame, bg=Theme.LIGHT_GRAY)
        top_panel.pack(fill="x", pady=(0, 10))
        
        # Кнопка На главную
        tk.Button(top_panel, text="🏠 На главную", 
                 command=self.show_role_dashboard,
                 **self.home_button_style).pack(side="left", padx=5)
        
        # Кнопки в зависимости от роли
        self.create_role_specific_buttons(top_panel)
        
        # Область контента
        self.content_frame = tk.Frame(main_frame, bg=Theme.BACKGROUND)
        self.content_frame.pack(fill="both", expand=True)
        
        # Показываем дашборд для текущей роли
        self.show_role_dashboard()

    def create_role_specific_buttons(self, parent):
        """Создает кнопки в зависимости от роли пользователя"""
        # Студенты (видна всем)
        tk.Button(parent, text="👥 Студенты", command=self.show_students,
                 **self.menu_button_style).pack(side="left", padx=5)
        
        # Курсы (видна всем)
        tk.Button(parent, text="🎓 Курсы", command=self.show_courses,
                 **self.menu_button_style).pack(side="left", padx=5)
        
        # Статистика (видна всем)
        tk.Button(parent, text="📊 Статистика", command=self.show_statistics,
                 **self.menu_button_style).pack(side="left", padx=5)
        
        # Добавить студента (ТОЛЬКО админ)
        if self.user_role == 'admin':
            tk.Button(parent, text="➕ Добавить студента",
                     command=self.open_add_student_dialog,
                     bg=Theme.GREEN, fg=Theme.WHITE,
                     font=(Theme.FONT_FAMILY, 11, "bold"),
                     relief="flat", padx=15, pady=10,
                     cursor="hand2").pack(side="left", padx=5)
        
        # Добавить курс (админ ИЛИ учитель)
        if self.user_role in ['admin', 'teacher']:
            tk.Button(parent, text="➕ Добавить курс",
                     command=self.open_add_course_dialog,
                     bg=Theme.ORANGE, fg=Theme.WHITE,
                     font=(Theme.FONT_FAMILY, 11, "bold"),
                     relief="flat", padx=15, pady=10,
                     cursor="hand2").pack(side="left", padx=5)
        
        # Оценки (админ ИЛИ учитель)
        if self.user_role in ['admin', 'teacher']:
            tk.Button(parent, text="📝 Оценки",
                     command=self.show_grades_management,
                     bg=Theme.RED, fg=Theme.WHITE,
                     font=(Theme.FONT_FAMILY, 11, "bold"),
                     relief="flat", padx=15, pady=10,
                     cursor="hand2").pack(side="left", padx=5)
        
        # Зачисление на курсы (админ ИЛИ учитель)
        if self.user_role in ['admin', 'teacher']:
            tk.Button(parent, text="🎓 Зачислить",
                     command=self.open_enroll_dialog,
                     bg="#8B5CF6", fg=Theme.WHITE,
                     font=(Theme.FONT_FAMILY, 11, "bold"),
                     relief="flat", padx=15, pady=10,
                     cursor="hand2").pack(side="left", padx=5)
        
        # Мои оценки (студент)
        if self.user_role == 'student':
            tk.Button(parent, text="📚 Мои оценки",
                     command=self.show_my_grades,
                     bg=Theme.LIGHT_BLUE, fg=Theme.PRIMARY_BLUE,
                     font=(Theme.FONT_FAMILY, 11, "bold"),
                     relief="flat", padx=15, pady=10,
                     cursor="hand2").pack(side="left", padx=5)
        
        # Поиск
        tk.Button(parent, text="🔍 Поиск", command=self.open_search_dialog,
                 bg=Theme.GRAY, fg=Theme.WHITE,
                 font=(Theme.FONT_FAMILY, 11, "bold"),
                 relief="flat", padx=15, pady=10,
                 cursor="hand2").pack(side="left", padx=5)
        
        # Выход
        tk.Button(parent, text="🚪 Выход", command=self.root.quit,
                 bg="#DC2626", fg=Theme.WHITE,
                 font=(Theme.FONT_FAMILY, 11, "bold"),
                 relief="flat", padx=15, pady=10,
                 cursor="hand2").pack(side="right", padx=5)

    def create_status_bar(self):
        """Создает статус бар внизу окна"""
        status_frame = tk.Frame(self.root, bg=Theme.LIGHT_GRAY, height=30)
        status_frame.pack(side="bottom", fill="x")
        
        self.status_label = tk.Label(status_frame,
                                    text="Готово",
                                    font=(Theme.FONT_FAMILY, 9),
                                    bg=Theme.LIGHT_GRAY,
                                    fg=Theme.GRAY)
        self.status_label.pack(side="left", padx=10)
        
        # Статистика системы
        self.update_status_stats()

    def update_status_stats(self):
        """Обновляет статистику в статус баре"""
        try:
            stats = self.db_manager.get_student_statistics()
            course_stats = self.db_manager.get_course_statistics()
            
            stats_text = f"👥 Студентов: {stats.get('total_students', 0)} | "
            stats_text += f"🎓 Курсов: {course_stats.get('total_courses', 0)} | "
            stats_text += f"✅ Активных: {stats.get('active_students', 0)}"
            
            self.status_label.config(text=stats_text)
        except Exception as e:
            self.status_label.config(text=f"⚠️  Ошибка: {str(e)[:30]}...")

    def show_role_dashboard(self):
        """Показывает дашборд для текущей роли пользователя"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # Создаем дашборд в зависимости от роли
        if self.user_role == 'admin':
            self.show_admin_dashboard()
        elif self.user_role == 'teacher':
            self.show_teacher_dashboard()
        elif self.user_role == 'student':
            self.show_student_dashboard()
        else:
            self.show_welcome()

    def show_admin_dashboard(self):
        """Дашборд для администратора"""
        title_label = tk.Label(self.content_frame,
                              text="👑 Панель администратора",
                              font=(Theme.FONT_FAMILY, 14, "bold"),
                              bg=Theme.BACKGROUND,
                              fg=Theme.PRIMARY_BLUE)
        title_label.pack(anchor="w", pady=(10, 20), padx=20)
        
        try:
            stats = self.db_manager.get_student_statistics()
            course_stats = self.db_manager.get_course_statistics()
            grade_stats = self.db_manager.get_grade_statistics()
            
            # Карточки со статистикой
            cards = [
                ("👥 Студенты", f"{stats.get('total_students', 0)}", "Всего студентов"),
                ("✅ Активные", f"{stats.get('active_students', 0)}", "Активных студентов"),
                ("🎓 Курсы", f"{course_stats.get('total_courses', 0)}", "Всего курсов"),
                ("📊 Оценки", f"{grade_stats.get('total_grades', 0)}", "Всего оценок"),
                ("⭐ Средний балл", f"{grade_stats.get('avg_grade', 0):.1f}", "По системе"),
                ("👥 Группы", f"{stats.get('total_groups', 0)}", "Всего групп")
            ]
            
            stats_frame = tk.Frame(self.content_frame, bg=Theme.BACKGROUND)
            stats_frame.pack(fill="x", padx=20, pady=(0, 20))
            
            for i, (icon, value, label) in enumerate(cards):
                if i % 3 == 0:
                    row_frame = tk.Frame(stats_frame, bg=Theme.BACKGROUND)
                    row_frame.pack(fill="x", pady=(0, 10))
                
                card = tk.Frame(row_frame, bg=Theme.WHITE, relief="raised", borderwidth=1)
                card.pack(side="left", fill="both", expand=True, padx=5)
                
                tk.Label(card, text=icon, font=(Theme.FONT_FAMILY, 24),
                        bg=Theme.WHITE, fg=Theme.PRIMARY_BLUE).pack(pady=(10, 5))
                tk.Label(card, text=value, font=(Theme.FONT_FAMILY, 18, "bold"),
                        bg=Theme.WHITE, fg=Theme.GRAY).pack()
                tk.Label(card, text=label, font=(Theme.FONT_FAMILY, 10),
                        bg=Theme.WHITE, fg=Theme.LIGHT_GRAY).pack(pady=(0, 10))
            
            # Быстрые действия
            actions_frame = tk.Frame(self.content_frame, bg=Theme.BACKGROUND)
            actions_frame.pack(fill="x", padx=20, pady=(20, 0))
            
            tk.Label(actions_frame, text="⚡ Быстрые действия:",
                    font=(Theme.FONT_FAMILY, 12, "bold"),
                    bg=Theme.BACKGROUND, fg=Theme.PRIMARY_BLUE).pack(anchor="w", pady=(0, 10))
            
            quick_actions = tk.Frame(actions_frame, bg=Theme.BACKGROUND)
            quick_actions.pack(fill="x")
            
            actions = [
                ("➕ Студент", self.open_add_student_dialog),
                ("➕ Курс", self.open_add_course_dialog),
                ("📝 Оценки", self.show_grades_management),
                ("📊 Отчет", self.show_grades_report),
                ("🎓 Зачисление", self.open_enroll_dialog),
                ("🔍 Поиск", self.open_search_dialog)
            ]
            
            for text, command in actions:
                btn = tk.Button(quick_actions, text=text, command=command,
                              bg=Theme.LIGHT_BLUE, fg=Theme.PRIMARY_BLUE,
                              font=(Theme.FONT_FAMILY, 10),
                              padx=15, pady=8, relief="flat")
                btn.pack(side="left", padx=5)
                
        except Exception as e:
            print(f"Ошибка при создании дашборда: {e}")

    def show_teacher_dashboard(self):
        """Дашборд для преподавателя"""
        title_label = tk.Label(self.content_frame,
                              text="👨‍🏫 Панель преподавателя",
                              font=(Theme.FONT_FAMILY, 14, "bold"),
                              bg=Theme.BACKGROUND,
                              fg=Theme.PRIMARY_BLUE)
        title_label.pack(anchor="w", pady=(10, 20), padx=20)
        
        try:
            # Получаем курсы преподавателя
            courses = self.db_manager.get_courses_for_teacher(self.teacher_id)
            
            if not courses:
                tk.Label(self.content_frame, text="У вас нет активных курсов",
                        bg=Theme.BACKGROUND, fg=Theme.GRAY).pack(pady=20)
                return
            
            # Карточки курсов
            tk.Label(self.content_frame, text="📚 Ваши курсы:",
                    font=(Theme.FONT_FAMILY, 12, "bold"),
                    bg=Theme.BACKGROUND, fg=Theme.PRIMARY_BLUE).pack(anchor="w", padx=20, pady=(0, 10))
            
            courses_frame = tk.Frame(self.content_frame, bg=Theme.BACKGROUND)
            courses_frame.pack(fill="x", padx=20, pady=(0, 20))
            
            for i, course in enumerate(courses[:6]):
                if i % 3 == 0:
                    row_frame = tk.Frame(courses_frame, bg=Theme.BACKGROUND)
                    row_frame.pack(fill="x", pady=(0, 10))
                
                card = tk.Frame(row_frame, bg=Theme.WHITE, relief="raised", borderwidth=1)
                card.pack(side="left", fill="both", expand=True, padx=5)
                
                # Название курса
                tk.Label(card, text=course['title'][:30] + ("..." if len(course['title']) > 30 else ""),
                        font=(Theme.FONT_FAMILY, 11, "bold"), bg=Theme.WHITE, fg=Theme.PRIMARY_BLUE,
                        wraplength=200).pack(pady=(10, 5), padx=10)
                
                # Информация
                info = f"Семестр: {course['semester']}\n"
                info += f"Часы: {course['hours_total']}\n"
                info += f"Тип: {course['course_type']}"
                
                tk.Label(card, text=info, font=(Theme.FONT_FAMILY, 9),
                        bg=Theme.WHITE, fg=Theme.GRAY, justify="left").pack(pady=5, padx=10)
                
                # Кнопка управления оценками
                btn = tk.Button(card, text="Управление оценками",
                              command=lambda cid=course['course_id']: self.open_manage_grades(cid),
                              bg=Theme.GREEN, fg=Theme.WHITE,
                              font=(Theme.FONT_FAMILY, 9), padx=10, pady=5)
                btn.pack(pady=(0, 10))
            
            # Быстрые действия
            actions_frame = tk.Frame(self.content_frame, bg=Theme.BACKGROUND)
            actions_frame.pack(fill="x", padx=20, pady=(10, 0))
            
            tk.Label(actions_frame, text="⚡ Быстрые действия:",
                    font=(Theme.FONT_FAMILY, 12, "bold"),
                    bg=Theme.BACKGROUND, fg=Theme.PRIMARY_BLUE).pack(anchor="w", pady=(0, 10))
            
            quick_actions = tk.Frame(actions_frame, bg=Theme.BACKGROUND)
            quick_actions.pack(fill="x")
            
            actions = [
                ("➕ Курс", self.open_add_course_dialog),
                ("📝 Оценки", self.show_grades_management),
                ("🎓 Зачислить", self.open_enroll_dialog),
                ("📊 Отчет", self.show_grades_report),
                ("👥 Студенты", self.show_students),
                ("🔍 Поиск", self.open_search_dialog)
            ]
            
            for text, command in actions:
                btn = tk.Button(quick_actions, text=text, command=command,
                              bg=Theme.LIGHT_BLUE, fg=Theme.PRIMARY_BLUE,
                              font=(Theme.FONT_FAMILY, 10), padx=12, pady=6)
                btn.pack(side="left", padx=5)
                
        except Exception as e:
            print(f"Ошибка при создании дашборда преподавателя: {e}")

    def show_student_dashboard(self):
        """Дашборд для студента"""
        title_label = tk.Label(self.content_frame,
                              text="👨‍🎓 Панель студента",
                              font=(Theme.FONT_FAMILY, 14, "bold"),
                              bg=Theme.BACKGROUND,
                              fg=Theme.PRIMARY_BLUE)
        title_label.pack(anchor="w", pady=(10, 20), padx=20)
        
        try:
            if not self.student_id:
                # Берем любого студента для демонстрации
                students = self.db_manager.search_students({'status_code': 'active'})
                if students:
                    self.student_id = students[0]['student_id']
                    print(f"✅ Используем студента: ID={self.student_id}")
                else:
                    tk.Label(self.content_frame, 
                            text="Нет доступных студентов для демонстрации",
                            bg=Theme.BACKGROUND, fg=Theme.RED).pack(pady=20)
                    return
            
            # Получаем информацию о студенте
            student = self.db_manager.get_student(self.student_id)
            
            if not student:
                # Если не нашли по ID, берем первого из списка
                students = self.db_manager.search_students({'status_code': 'active'})
                if students:
                    student = students[0]
                else:
                    tk.Label(self.content_frame, text="Данные студента не найдены",
                            bg=Theme.BACKGROUND, fg=Theme.RED).pack(pady=20)
                    return
            
            # Основная информация
            info_frame = tk.Frame(self.content_frame, bg=Theme.WHITE, relief="raised", borderwidth=1)
            info_frame.pack(fill="x", padx=20, pady=(0, 20))
            
            info_text = f"👤 {student.get('last_name', '')} {student.get('first_name', '')} {student.get('patronymic', '')}\n"
            info_text += f"📚 Группа: {student.get('group_name', '')} | Год поступления: {student.get('admission_year', '')}\n"
            info_text += f"📧 Email: {student.get('contact_email', 'не указан')}"
            
            tk.Label(info_frame, text=info_text, font=(Theme.FONT_FAMILY, 11),
                    bg=Theme.WHITE, fg=Theme.GRAY, justify="left").pack(padx=20, pady=15)
            
            # Получаем оценки студента
            grades = self.db_manager.get_grades_for_student(self.student_id)
            
            if grades:
                # Средний балл
                avg_grade = sum(g['grade_value'] for g in grades) / len(grades)
                
                # Карточка с успеваемостью
                grade_frame = tk.Frame(self.content_frame, bg=Theme.WHITE, relief="raised", borderwidth=1)
                grade_frame.pack(fill="x", padx=20, pady=(0, 20))
                
                grade_text = f"📊 Успеваемость:\n"
                grade_text += f"📈 Средний балл: {avg_grade:.2f}\n"
                grade_text += f"📝 Всего оценок: {len(grades)}\n"
                grade_text += f"🏆 Лучшая оценка: {max(g['grade_value'] for g in grades):.1f}"
                
                tk.Label(grade_frame, text=grade_text, font=(Theme.FONT_FAMILY, 11),
                        bg=Theme.WHITE, fg=Theme.GRAY, justify="left").pack(padx=20, pady=15)
                
                # Кнопка просмотра всех оценок
                btn_frame = tk.Frame(self.content_frame, bg=Theme.BACKGROUND)
                btn_frame.pack(fill="x", padx=20, pady=(0, 10))
                
                tk.Button(btn_frame, text="📚 Просмотреть все оценки",
                         command=self.show_my_grades,
                         bg=Theme.SECONDARY_BLUE, fg=Theme.WHITE,
                         font=(Theme.FONT_FAMILY, 11), padx=20, pady=10).pack()
            
            # Быстрые действия
            actions_frame = tk.Frame(self.content_frame, bg=Theme.BACKGROUND)
            actions_frame.pack(fill="x", padx=20, pady=(10, 0))
            
            tk.Label(actions_frame, text="⚡ Быстрые действия:",
                    font=(Theme.FONT_FAMILY, 12, "bold"),
                    bg=Theme.BACKGROUND, fg=Theme.PRIMARY_BLUE).pack(anchor="w", pady=(0, 10))
            
            quick_actions = tk.Frame(actions_frame, bg=Theme.BACKGROUND)
            quick_actions.pack(fill="x")
            
            actions = [
                ("📚 Мои оценки", self.show_my_grades),
                ("🎓 Курсы", self.show_courses),
                ("📊 Статистика", self.show_statistics),
                ("👤 Профиль", self.show_my_profile_simple)
            ]
            
            for text, command in actions:
                btn = tk.Button(quick_actions, text=text, command=command,
                              bg=Theme.LIGHT_BLUE, fg=Theme.PRIMARY_BLUE,
                              font=(Theme.FONT_FAMILY, 10), padx=12, pady=6)
                btn.pack(side="left", padx=5)
                
        except Exception as e:
            print(f"Ошибка при создании дашборда студента: {e}")

    def show_welcome(self):
        """Показывает приветственное сообщение"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        welcome_frame = tk.Frame(self.content_frame, bg=Theme.BACKGROUND)
        welcome_frame.pack(expand=True)
        
        welcome_label = tk.Label(welcome_frame,
                                text="Добро пожаловать в систему учета студентов и курсов!",
                                font=(Theme.FONT_FAMILY, 14),
                                bg=Theme.BACKGROUND,
                                fg=Theme.PRIMARY_BLUE)
        welcome_label.pack(pady=20)

    # ========== ОСНОВНЫЕ МЕТОДЫ ==========

    def show_students(self):
        """Показывает список студентов"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        title_label = tk.Label(self.content_frame,
                              text="📋 Список студентов",
                              font=(Theme.FONT_FAMILY, 14, "bold"),
                              bg=Theme.BACKGROUND,
                              fg=Theme.PRIMARY_BLUE)
        title_label.pack(anchor="w", pady=(10, 15), padx=20)
        
        # Панель инструментов
        toolbar_frame = tk.Frame(self.content_frame, bg=Theme.BACKGROUND)
        toolbar_frame.pack(fill="x", pady=(0, 10), padx=20)
        
        # Кнопка обновить
        refresh_btn = tk.Button(toolbar_frame,
                                text="🔄 Обновить",
                                command=self.load_students_table,
                                **self.action_button_style)
        refresh_btn.pack(side="left", padx=(0, 5))
        
        # Кнопка экспорт (только админ)
        if self.user_role == 'admin':
            export_btn = tk.Button(toolbar_frame,
                                   text="📥 Экспорт (CSV)",
                                   command=self.export_students,
                                   **self.action_button_style)
            export_btn.pack(side="left", padx=5)
        
        # Контейнер для таблицы и скроллбара
        table_container = tk.Frame(self.content_frame, bg=Theme.BACKGROUND)
        table_container.pack(fill="both", expand=True, padx=20)
        
        # Создаем Treeview для таблицы
        columns = ("ID", "Фамилия", "Имя", "Отчество", "Группа", "Год поступления", "Статус", "Email")
        self.students_tree = ttk.Treeview(table_container, columns=columns, show="headings", height=15)
        
        # Настраиваем колонки
        col_widths = [50, 120, 100, 100, 80, 100, 120, 150]
        for col, width in zip(columns, col_widths):
            self.students_tree.heading(col, text=col)
            self.students_tree.column(col, width=width, anchor="center")
        
        # Добавляем прокрутку
        scrollbar = ttk.Scrollbar(table_container, orient="vertical", command=self.students_tree.yview)
        self.students_tree.configure(yscrollcommand=scrollbar.set)
        
        # Размещаем Treeview и скроллбар
        self.students_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Панель действий для выбранного студента (только админ)
        if self.user_role == 'admin':
            action_frame = tk.Frame(self.content_frame, bg=Theme.BACKGROUND)
            action_frame.pack(fill="x", pady=(10, 0), padx=20)
            
            # Кнопка Редактировать
            self.edit_btn = tk.Button(action_frame,
                                      text="✏️ Редактировать выбранного",
                                      command=self.edit_selected_student,
                                      bg=Theme.LIGHT_BLUE,
                                      fg=Theme.PRIMARY_BLUE,
                                      font=(Theme.FONT_FAMILY, 10),
                                      padx=15,
                                      pady=6,
                                      state="disabled")
            self.edit_btn.pack(side="left", padx=(0, 5))
            
            # Кнопка Удалить
            self.delete_btn = tk.Button(action_frame,
                                        text="🗑️ Удалить выбранного",
                                        command=self.delete_selected_student,
                                        bg=Theme.RED,
                                        fg=Theme.WHITE,
                                        font=(Theme.FONT_FAMILY, 10),
                                        padx=15,
                                        pady=6,
                                        state="disabled")
            self.delete_btn.pack(side="left", padx=5)
        
        # Привязываем событие выбора в таблице
        self.students_tree.bind('<<TreeviewSelect>>', self.on_student_select)
        
        # Загружаем данные
        self.load_students_table()

    def on_student_select(self, event):
        """Обрабатывает выбор студента в таблице"""
        if self.user_role != 'admin':
            return
        
        selection = self.students_tree.selection()
        
        if selection:
            self.edit_btn.config(state="normal")
            self.delete_btn.config(state="normal")
        else:
            self.edit_btn.config(state="disabled")
            self.delete_btn.config(state="disabled")

    def edit_selected_student(self):
        """Редактирует выбранного студента"""
        if self.user_role != 'admin':
            messagebox.showwarning("Доступ запрещен",
                                   "Только администратор может редактировать студентов")
            return
        
        selection = self.students_tree.selection()
        
        if not selection:
            messagebox.showwarning("Выбор", "Выберите студента для редактирования")
            return
        
        item = self.students_tree.item(selection[0])
        student_id = item['values'][0]
        
        EditStudentDialog(self.root, self.db_manager, student_id, self.on_student_updated, self.user_role)

    def delete_selected_student(self):
        """Удаляет выбранного студента"""
        if self.user_role != 'admin':
            messagebox.showwarning("Доступ запрещен",
                                   "Только администратор может удалять студентов")
            return
        
        selection = self.students_tree.selection()
        
        if not selection:
            messagebox.showwarning("Выбор", "Выберите студента для удаления")
            return
        
        item = self.students_tree.item(selection[0])
        student_id = item['values'][0]
        student_name = f"{item['values'][1]} {item['values'][2]}"
        
        if messagebox.askyesno("Подтверждение удаления",
                               f"Вы уверены, что хотите удалить студента {student_name}?\n"
                               "Студент будет помечен как 'Отчислен'."):
            try:
                if self.db_manager.delete_student(student_id):
                    messagebox.showinfo("Успех", "Студент удален (статус изменен на 'Отчислен')")
                    self.on_student_updated()
                else:
                    messagebox.showerror("Ошибка", "Не удалось удалить студента")
            
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при удалении: {e}")

    def on_student_updated(self):
        """Вызывается после обновления студента"""
        self.load_students_table()
        self.update_status_stats()

    def load_students_table(self):
        """Загружает данные студентов в таблицу"""
        for item in self.students_tree.get_children():
            self.students_tree.delete(item)
        
        try:
            students = self.db_manager.search_students()
            
            for student in students:
                status_icon = ""
                if student.get('status_code') == 'active':
                    status_icon = "✅ "
                elif student.get('status_code') == 'academic_leave':
                    status_icon = "🟡 "
                elif student.get('status_code') == 'expelled':
                    status_icon = "❌ "
                
                self.students_tree.insert("", "end", values=(
                    student.get('student_id'),
                    student.get('last_name', ''),
                    student.get('first_name', ''),
                    student.get('patronymic', '') or '',
                    student.get('group_name', ''),
                    student.get('admission_year', ''),
                    status_icon + student.get('status', ''),
                    student.get('contact_email', '') or ''
                ))
        
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить студентов: {e}")

    def open_add_student_dialog(self):
        """Открывает диалог добавления студента"""
        AddStudentDialog(self.root, self.db_manager, self.on_student_updated, self.user_role)

    def open_search_dialog(self):
        """Открывает диалог поиска"""
        SearchDialog(self.root, self.db_manager)

    def export_students(self):
        """Экспортирует список студентов в CSV файл"""
        if self.user_role != 'admin':
            messagebox.showwarning("Доступ запрещен",
                                   "Только администратор может экспортировать данные")
            return
        
        try:
            students = self.db_manager.search_students()
            
            if not students:
                messagebox.showwarning("Экспорт", "Нет данных для экспорта")
                return
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"students_export_{timestamp}.csv"
            
            filepath = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                initialfile=filename
            )
            
            if not filepath:
                return
            
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['ID', 'Фамилия', 'Имя', 'Отчество', 'Группа',
                              'Год поступления', 'Статус', 'Email']
                
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                
                for student in students:
                    writer.writerow({
                        'ID': student.get('student_id', ''),
                        'Фамилия': student.get('last_name', ''),
                        'Имя': student.get('first_name', ''),
                        'Отчество': student.get('patronymic', '') or '',
                        'Группа': student.get('group_name', ''),
                        'Год поступления': student.get('admission_year', ''),
                        'Статус': student.get('status', ''),
                        'Email': student.get('contact_email', '') or ''
                    })
            
            messagebox.showinfo("Успех", f"Данные экспортированы в файл:\n{filepath}")
        
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при экспорте: {e}")

    def show_courses(self):
        """Показывает список курсов"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        title_label = tk.Label(self.content_frame,
                              text="🎓 Список курсов",
                              font=(Theme.FONT_FAMILY, 14, "bold"),
                              bg=Theme.BACKGROUND,
                              fg=Theme.PRIMARY_BLUE)
        title_label.pack(anchor="w", pady=(0, 15), padx=20)
        
        toolbar_frame = tk.Frame(self.content_frame, bg=Theme.BACKGROUND)
        toolbar_frame.pack(fill="x", pady=(0, 10), padx=20)
        
        refresh_btn = tk.Button(toolbar_frame,
                                text="🔄 Обновить",
                                command=self.load_courses_table,
                                **self.action_button_style)
        refresh_btn.pack(side="left", padx=(0, 5))
        
        # Экспорт курсов (админ или учитель)
        if self.user_role in ['admin', 'teacher']:
            export_btn = tk.Button(toolbar_frame,
                                   text="📥 Экспорт (CSV)",
                                   command=self.export_courses,
                                   **self.action_button_style)
            export_btn.pack(side="left", padx=5)
        
        # Контейнер для таблицы
        table_container = tk.Frame(self.content_frame, bg=Theme.BACKGROUND)
        table_container.pack(fill="both", expand=True, padx=20)
        
        columns = ("ID", "Название", "Преподаватель", "Тип", "Семестр", "Часы", "Статус")
        self.courses_tree = ttk.Treeview(table_container, columns=columns, show="headings", height=15)
        
        col_widths = [50, 200, 150, 100, 80, 80, 100]
        for col, width in zip(columns, col_widths):
            self.courses_tree.heading(col, text=col)
            self.courses_tree.column(col, width=width, anchor="center")
        
        scrollbar = ttk.Scrollbar(table_container, orient="vertical", command=self.courses_tree.yview)
        self.courses_tree.configure(yscrollcommand=scrollbar.set)
        
        self.courses_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Панель действий (админ ИЛИ учитель)
        if self.user_role in ['admin', 'teacher']:
            action_frame = tk.Frame(self.content_frame, bg=Theme.BACKGROUND)
            action_frame.pack(fill="x", pady=(10, 0), padx=20)
            
            self.course_edit_btn = tk.Button(action_frame,
                                             text="✏️ Редактировать выбранный",
                                             command=self.edit_selected_course,
                                             bg=Theme.LIGHT_BLUE,
                                             fg=Theme.PRIMARY_BLUE,
                                             font=(Theme.FONT_FAMILY, 10),
                                             padx=15,
                                             pady=6,
                                             state="disabled")
            self.course_edit_btn.pack(side="left", padx=(0, 5))
            
            # Удаление курса (ТОЛЬКО админ)
            if self.user_role == 'admin':
                self.course_delete_btn = tk.Button(action_frame,
                                                   text="🗑️ Удалить выбранный",
                                                   command=self.delete_selected_course,
                                                   bg=Theme.RED,
                                                   fg=Theme.WHITE,
                                                   font=(Theme.FONT_FAMILY, 10),
                                                   padx=15,
                                                   pady=6,
                                                   state="disabled")
                self.course_delete_btn.pack(side="left", padx=5)
        
        self.courses_tree.bind('<<TreeviewSelect>>', self.on_course_select)
        self.load_courses_table()

    def on_course_select(self, event):
        """Обрабатывает выбор курса в таблице"""
        if self.user_role not in ['admin', 'teacher']:
            return
        
        selection = self.courses_tree.selection()
        
        if selection:
            self.course_edit_btn.config(state="normal")
            if self.user_role == 'admin':
                self.course_delete_btn.config(state="normal")
        else:
            self.course_edit_btn.config(state="disabled")
            if self.user_role == 'admin':
                self.course_delete_btn.config(state="disabled")

    def load_courses_table(self):
        """Загружает данные курсов в таблицу"""
        for item in self.courses_tree.get_children():
            self.courses_tree.delete(item)
        
        try:
            # Для учителя показываем только его курсы
            if self.user_role == 'teacher' and self.teacher_id:
                courses = self.db_manager.get_courses_for_teacher(self.teacher_id)
            else:
                courses = self.db_manager.get_courses()
            
            for course in courses:
                status_icon = "✅ " if course.get('is_active') else "⏸️ "
                status_text = "Активен" if course.get('is_active') else "Неактивен"
                
                teacher_name = ""
                if course.get('teacher_last_name'):
                    teacher_name = f"{course.get('teacher_last_name', '')} {course.get('teacher_first_name', '')[0]}."
                    if course.get('teacher_patronymic'):
                        teacher_name += f"{course.get('teacher_patronymic', '')[0]}."
                
                hours_info = f"{course.get('hours_total', 0)}ч"
                
                self.courses_tree.insert("", "end", values=(
                    course.get('course_id'),
                    course.get('title', ''),
                    teacher_name,
                    course.get('course_type', ''),
                    course.get('semester', ''),
                    hours_info,
                    status_icon + status_text
                ))
        
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить курсы: {e}")

    def edit_selected_course(self):
        """Редактирует выбранный курс"""
        selection = self.courses_tree.selection()
        
        if not selection:
            messagebox.showwarning("Выбор", "Выберите курс для редактирования")
            return
        
        item = self.courses_tree.item(selection[0])
        course_id = item['values'][0]
        
        def on_course_updated():
            self.load_courses_table()
            self.update_status_stats()
        
        EditCourseDialog(self.root, self.db_manager, course_id, on_course_updated,
                         self.user_role, self.user_id, self.teacher_id)

    def delete_selected_course(self):
        """Удаляет выбранный курс"""
        if self.user_role != 'admin':
            messagebox.showwarning("Доступ запрещен",
                                   "Только администратор может удалять курсы")
            return
        
        selection = self.courses_tree.selection()
        
        if not selection:
            messagebox.showwarning("Выбор", "Выберите курс для удаления")
            return
        
        item = self.courses_tree.item(selection[0])
        course_id = item['values'][0]
        course_name = item['values'][1]
        
        if messagebox.askyesno("Подтверждение удаления",
                               f"Вы уверены, что хотите удалить курс '{course_name}'?\n"
                               "Это действие нельзя отменить."):
            try:
                if self.db_manager.delete_course(course_id):
                    messagebox.showinfo("Успех", f"Курс '{course_name}' удален")
                    self.load_courses_table()
                    self.update_status_stats()
                else:
                    messagebox.showerror("Ошибка", "Не удалось удалить курс")
            
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при удалении: {e}")

    def open_add_course_dialog(self):
        """Открывает диалог добавления курса"""
        def on_course_added():
            self.update_status_stats()
            self.load_courses_table()
            messagebox.showinfo("Успех", "Курс успешно добавлен!")
        
        AddCourseDialog(self.root, self.db_manager, on_course_added,
                       self.user_role, self.teacher_id)

    def export_courses(self):
        """Экспортирует список курсов в CSV файл"""
        if self.user_role not in ['admin', 'teacher']:
            messagebox.showwarning("Доступ запрещен",
                                   "Только администратор или преподаватель могут экспортировать курсы")
            return
        
        try:
            courses = self.db_manager.get_courses()
            
            if not courses:
                messagebox.showwarning("Экспорт", "Нет данных для экспорта")
                return
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"courses_export_{timestamp}.csv"
            
            filepath = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                initialfile=filename
            )
            
            if not filepath:
                return
            
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['ID', 'Название', 'Описание', 'Преподаватель',
                              'Часы всего', 'Часы лекции', 'Часы практики',
                              'Тип', 'Семестр', 'Статус']
                
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                
                for course in courses:
                    teacher_name = ""
                    if course.get('teacher_last_name'):
                        teacher_name = f"{course.get('teacher_last_name', '')} {course.get('teacher_first_name', '')}"
                        if course.get('teacher_patronymic'):
                            teacher_name += f" {course.get('teacher_patronymic', '')}"
                    
                    writer.writerow({
                        'ID': course.get('course_id', ''),
                        'Название': course.get('title', ''),
                        'Описание': course.get('description', '') or '',
                        'Преподаватель': teacher_name,
                        'Часы всего': course.get('hours_total', 0),
                        'Часы лекции': course.get('hours_lecture', 0),
                        'Часы практики': course.get('hours_practice', 0),
                        'Тип': course.get('course_type', ''),
                        'Семестр': course.get('semester', ''),
                        'Статус': 'Активен' if course.get('is_active') else 'Неактивен'
                    })
            
            messagebox.showinfo("Успех", f"Данные экспортированы в файл:\n{filepath}")
        
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при экспорте: {e}")

    def show_statistics(self):
        """Показывает статистику"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        title_label = tk.Label(self.content_frame,
                              text="📊 Статистика системы",
                              font=(Theme.FONT_FAMILY, 14, "bold"),
                              bg=Theme.BACKGROUND,
                              fg=Theme.PRIMARY_BLUE)
        title_label.pack(anchor="w", pady=20, padx=20)
        
        try:
            stats = self.db_manager.get_student_statistics()
            course_stats = self.db_manager.get_course_statistics()
            grade_stats = self.db_manager.get_grade_statistics()
            
            stats_frame = tk.Frame(self.content_frame, bg=Theme.BACKGROUND)
            stats_frame.pack(fill="both", expand=True, padx=50)
            
            statistics = [
                "📚 **СТУДЕНТЫ:**",
                f"   Всего студентов: {stats.get('total_students', 0)}",
                f"   ✅ Активных: {stats.get('active_students', 0)}",
                f"   🟡 В академотпуске: {stats.get('on_leave', 0)}",
                f"   ❌ Отчисленных: {stats.get('expelled', 0)}",
                f"   👥 Групп: {stats.get('total_groups', 0)}",
                "",
                "🎓 **КУРСЫ:**",
                f"   Всего курсов: {course_stats.get('total_courses', 0)}",
                f"   ✅ Активных: {course_stats.get('active_courses', 0)}",
                f"   📊 Типов курсов: {course_stats.get('course_types', 0)}",
                f"   📚 Семестров: {course_stats.get('semesters', 0)}",
                f"   ⏱️ Средняя нагрузка: {course_stats.get('avg_hours', 0):.1f} часов",
                "",
                "📝 **ОЦЕНКИ:**",
                f"   Всего оценок: {grade_stats.get('total_grades', 0)}",
                f"   ⭐ Средний балл: {grade_stats.get('avg_grade', 0):.1f}",
                f"   🏆 Максимальный: {grade_stats.get('max_grade', 0):.1f}",
                f"   📉 Минимальный: {grade_stats.get('min_grade', 0):.1f}",
                f"   👥 Студентов с оценками: {grade_stats.get('students_with_grades', 0)}"
            ]
            
            for stat in statistics:
                if stat.startswith("📚") or stat.startswith("🎓") or stat.startswith("📝"):
                    stat_label = tk.Label(stats_frame,
                                          text=stat,
                                          font=(Theme.FONT_FAMILY, 12, "bold"),
                                          bg=Theme.BACKGROUND,
                                          fg=Theme.PRIMARY_BLUE,
                                          anchor="w")
                    stat_label.pack(fill="x", pady=(10, 5))
                elif stat == "":
                    tk.Frame(stats_frame, height=10, bg=Theme.BACKGROUND).pack()
                else:
                    stat_label = tk.Label(stats_frame,
                                          text=stat,
                                          font=(Theme.FONT_FAMILY, 11),
                                          bg=Theme.BACKGROUND,
                                          fg=Theme.GRAY,
                                          anchor="w")
                    stat_label.pack(fill="x", pady=2)
        
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить статистику: {e}")

    # ========== СИСТЕМА ОЦЕНОК ==========

    def show_grades_management(self):
        """Показывает управление оценками"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        title_label = tk.Label(self.content_frame,
                              text="📝 Управление оценками",
                              font=(Theme.FONT_FAMILY, 14, "bold"),
                              bg=Theme.BACKGROUND,
                              fg=Theme.PRIMARY_BLUE)
        title_label.pack(anchor="w", pady=(10, 20), padx=20)
        
        # Получаем курсы (для преподавателя - только свои)
        if self.user_role == 'teacher' and self.teacher_id:
            courses = self.db_manager.get_courses_for_teacher(self.teacher_id)
        else:
            courses = self.db_manager.get_courses({'is_active': True})
        
        if not courses:
            tk.Label(self.content_frame, text="Нет доступных курсов",
                    bg=Theme.BACKGROUND, fg=Theme.GRAY).pack(pady=50)
            return
        
        # Показываем курсы в виде карточек
        courses_frame = tk.Frame(self.content_frame, bg=Theme.BACKGROUND)
        courses_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        for i, course in enumerate(courses):
            if i % 3 == 0:
                row_frame = tk.Frame(courses_frame, bg=Theme.BACKGROUND)
                row_frame.pack(fill="x", pady=(0, 15))
            
            card = tk.Frame(row_frame, bg=Theme.WHITE, relief="raised", borderwidth=1, width=250)
            card.pack(side="left", fill="both", expand=True, padx=10)
            
            # Название курса
            tk.Label(card, text=course['title'],
                    font=(Theme.FONT_FAMILY, 11, "bold"),
                    bg=Theme.WHITE, fg=Theme.PRIMARY_BLUE,
                    wraplength=200).pack(pady=(15, 5), padx=10)
            
            # Преподаватель
            teacher_name = ""
            if course.get('teacher_last_name'):
                teacher_name = f"{course['teacher_last_name']} {course['teacher_first_name'][0]}."
                if course.get('teacher_patronymic'):
                    teacher_name += f"{course['teacher_patronymic'][0]}."
            
            tk.Label(card, text=f"👨‍🏫 {teacher_name}",
                    font=(Theme.FONT_FAMILY, 9),
                    bg=Theme.WHITE, fg=Theme.GRAY).pack(pady=2)
            
            # Информация о курсе
            info = f"Семестр: {course['semester']} | Часы: {course['hours_total']}"
            tk.Label(card, text=info,
                    font=(Theme.FONT_FAMILY, 9),
                    bg=Theme.WHITE, fg=Theme.GRAY).pack(pady=2)
            
            # Кнопка управления оценками
            btn = tk.Button(card, text="Управление оценками",
                          command=lambda cid=course['course_id']: self.open_manage_grades(cid),
                          bg=Theme.GREEN, fg=Theme.WHITE,
                          font=(Theme.FONT_FAMILY, 10), padx=15, pady=8)
            btn.pack(pady=15)

    def open_manage_grades(self, course_id):
        """Открывает диалог управления оценками для курса"""
        ManageGradesDialog(self.root, self.db_manager, course_id, 
                          user_role=self.user_role, teacher_id=self.teacher_id)

    def show_my_grades(self):
        """Показывает оценки текущего студента"""
        if self.user_role != 'student':
            messagebox.showwarning("Доступ запрещен", "Эта функция доступна только студентам")
            return
        
        if not self.student_id:
            # Берем любого студента для демонстрации
            students = self.db_manager.search_students({'status_code': 'active'})
            if not students:
                messagebox.showerror("Ошибка", "Нет доступных студентов")
                return
            self.student_id = students[0]['student_id']
        
        # Получаем информацию о студенте
        student_info = self.db_manager.get_student(self.student_id)
        if not student_info:
            # Если не нашли, берем первого из списка
            students = self.db_manager.search_students({'status_code': 'active'})
            if not students:
                messagebox.showerror("Ошибка", "Информация о студенте не найдена")
                return
            student_info = students[0]
        
        student_name = f"{student_info.get('last_name', '')} {student_info.get('first_name', '')}"
        StudentGradesDialog(self.root, self.db_manager, self.student_id, student_name, self.user_role)

    # ========== ЗАЧИСЛЕНИЕ НА КУРСЫ ==========

    def open_enroll_dialog(self):
        """Открывает диалог зачисления на курс"""
        from frontend.dialogs import EnrollStudentDialog
        EnrollStudentDialog(self.root, self.db_manager, 
                          user_role=self.user_role,
                          teacher_id=self.teacher_id)

    # ========== ОТЧЕТЫ ==========

    def show_grades_report(self):
        """Показывает отчет по успеваемости"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        title_label = tk.Label(self.content_frame,
                              text="📊 Отчет по успеваемости",
                              font=(Theme.FONT_FAMILY, 14, "bold"),
                              bg=Theme.BACKGROUND,
                              fg=Theme.PRIMARY_BLUE)
        title_label.pack(anchor="w", pady=(10, 20), padx=20)
        
        try:
            grade_stats = self.db_manager.get_grade_statistics()
            
            if not grade_stats.get('total_grades'):
                tk.Label(self.content_frame, text="Нет данных об оценках",
                        bg=Theme.BACKGROUND, fg=Theme.GRAY).pack(pady=50)
                return
            
            # Статистика в карточках
            stats_frame = tk.Frame(self.content_frame, bg=Theme.BACKGROUND)
            stats_frame.pack(fill="x", padx=20, pady=(0, 20))
            
            cards = [
                ("📝 Всего оценок", f"{grade_stats.get('total_grades', 0)}", "total"),
                ("⭐ Средний балл", f"{grade_stats.get('avg_grade', 0):.1f}", "avg"),
                ("🏆 Максимальный", f"{grade_stats.get('max_grade', 0):.1f}", "max"),
                ("📉 Минимальный", f"{grade_stats.get('min_grade', 0):.1f}", "min"),
                ("👥 С оценками", f"{grade_stats.get('students_with_grades', 0)}", "students")
            ]
            
            for i, (label, value, key) in enumerate(cards):
                if i % 5 == 0:
                    row_frame = tk.Frame(stats_frame, bg=Theme.BACKGROUND)
                    row_frame.pack(fill="x", pady=(0, 10))
                
                card = tk.Frame(row_frame, bg=Theme.WHITE, relief="raised", borderwidth=1)
                card.pack(side="left", fill="both", expand=True, padx=5)
                
                tk.Label(card, text=label, font=(Theme.FONT_FAMILY, 11, "bold"),
                        bg=Theme.WHITE, fg=Theme.PRIMARY_BLUE).pack(pady=(10, 5))
                tk.Label(card, text=value, font=(Theme.FONT_FAMILY, 16),
                        bg=Theme.WHITE, fg=Theme.GRAY).pack(pady=(0, 10))
            
            # Кнопка экспорта
            btn_frame = tk.Frame(self.content_frame, bg=Theme.BACKGROUND)
            btn_frame.pack(fill="x", padx=20, pady=(10, 0))
            
            tk.Button(btn_frame, text="📥 Экспорт отчета (CSV)",
                     command=self.export_grades_report,
                     bg=Theme.SECONDARY_BLUE, fg=Theme.WHITE,
                     font=(Theme.FONT_FAMILY, 11), padx=20, pady=10).pack()
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить отчет: {e}")

    def export_grades_report(self):
        """Экспортирует отчет по оценкам в CSV"""
        try:
            # Получаем все курсы
            courses = self.db_manager.get_courses()
            
            if not courses:
                messagebox.showwarning("Экспорт", "Нет данных для экспорта")
                return
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"grades_report_{timestamp}.csv"
            
            filepath = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                initialfile=filename
            )
            
            if not filepath:
                return
            
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                
                # Заголовок
                writer.writerow(["Отчет по успеваемости", f"Дата: {datetime.now().strftime('%d.%m.%Y %H:%M')}"])
                writer.writerow([])
                
                # Для каждого курса
                for course in courses:
                    writer.writerow([f"Курс: {course['title']}"])
                    writer.writerow(["Студент", "Средний балл", "Оценок"])
                    
                    # Получаем студентов на курсе
                    students = self.db_manager.get_students_on_course(course['course_id'])
                    
                    for student in students:
                        grades = self.db_manager.get_grades_for_student(student['student_id'], course['course_id'])
                        if grades:
                            avg_grade = sum(g['grade_value'] for g in grades) / len(grades)
                            writer.writerow([
                                f"{student['last_name']} {student['first_name']}",
                                f"{avg_grade:.2f}",
                                len(grades)
                            ])
                    
                    writer.writerow([])  # Пустая строка между курсами
                
                # Статистика
                grade_stats = self.db_manager.get_grade_statistics()
                writer.writerow(["ОБЩАЯ СТАТИСТИКА"])
                writer.writerow(["Всего оценок:", grade_stats.get('total_grades', 0)])
                writer.writerow(["Средний балл:", f"{grade_stats.get('avg_grade', 0):.2f}"])
                writer.writerow(["Максимальный балл:", f"{grade_stats.get('max_grade', 0):.1f}"])
                writer.writerow(["Минимальный балл:", f"{grade_stats.get('min_grade', 0):.1f}"])
            
            messagebox.showinfo("Успех", f"Отчет экспортирован в файл:\n{filepath}")
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при экспорте: {e}")

    def export_statistics(self):
        """Экспортирует общую статистику"""
        try:
            stats = self.db_manager.get_student_statistics()
            course_stats = self.db_manager.get_course_statistics()
            grade_stats = self.db_manager.get_grade_statistics()
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"statistics_report_{timestamp}.csv"
            
            filepath = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                initialfile=filename
            )
            
            if not filepath:
                return
            
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                
                writer.writerow(["СТАТИСТИКА СИСТЕМЫ СУСК", f"Дата: {datetime.now().strftime('%d.%m.%Y %H:%M')}"])
                writer.writerow([])
                
                writer.writerow(["СТУДЕНТЫ"])
                writer.writerow(["Всего студентов:", stats.get('total_students', 0)])
                writer.writerow(["Активных:", stats.get('active_students', 0)])
                writer.writerow(["В академотпуске:", stats.get('on_leave', 0)])
                writer.writerow(["Отчисленных:", stats.get('expelled', 0)])
                writer.writerow(["Групп:", stats.get('total_groups', 0)])
                writer.writerow([])
                
                writer.writerow(["КУРСЫ"])
                writer.writerow(["Всего курсов:", course_stats.get('total_courses', 0)])
                writer.writerow(["Активных курсов:", course_stats.get('active_courses', 0)])
                writer.writerow(["Типов курсов:", course_stats.get('course_types', 0)])
                writer.writerow(["Семестров:", course_stats.get('semesters', 0)])
                writer.writerow(["Средняя нагрузка:", f"{course_stats.get('avg_hours', 0):.1f} часов"])
                writer.writerow([])
                
                writer.writerow(["ОЦЕНКИ"])
                writer.writerow(["Всего оценок:", grade_stats.get('total_grades', 0)])
                writer.writerow(["Средний балл:", f"{grade_stats.get('avg_grade', 0):.2f}"])
                writer.writerow(["Максимальный балл:", f"{grade_stats.get('max_grade', 0):.1f}"])
                writer.writerow(["Минимальный балл:", f"{grade_stats.get('min_grade', 0):.1f}"])
                writer.writerow(["Студентов с оценками:", grade_stats.get('students_with_grades', 0)])
            
            messagebox.showinfo("Успех", f"Статистика экспортирована в файл:\n{filepath}")
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при экспорте: {e}")

    def show_my_profile_simple(self):
        """ПРОСТОЙ метод показа профиля"""
        if self.user_role == 'student' and self.student_id:
            student_info = self.db_manager.get_student(self.student_id)
            if student_info:
                messagebox.showinfo("Ваш профиль",
                                   f"👤 ФИО: {student_info.get('last_name', '')} {student_info.get('first_name', '')} {student_info.get('patronymic', '')}\n"
                                   f"📚 Группа: {student_info.get('group_name', '')}\n"
                                   f"🎓 Год поступления: {student_info.get('admission_year', '')}\n"
                                   f"📧 Email: {student_info.get('contact_email', 'не указан')}")
        else:
            messagebox.showinfo("Профиль", f"Пользователь: {self.username}\nРоль: {self.user_role}")

    def load_initial_data(self):
        """Загружает начальные данные"""
        pass

    def run(self):
        """Запускает приложение"""
        self.root.mainloop()


def main(user_id=None, username=None, role=None):
    """Точка входа в приложение"""
    app = StudentManagementSystem(user_id, username, role)
    app.run()


if __name__ == "__main__":
    # Для тестирования
    main(user_id=1, username='admin', role='admin')