"""
Окно авторизации пользователей
"""

import tkinter as tk
from tkinter import ttk, messagebox
import hashlib
import sys
import os

# Добавляем пути для импортов
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class LoginWindow:
    def __init__(self, on_login_success):
        """Инициализация окна входа"""
        self.on_login_success = on_login_success
        
        # Импортируем здесь, чтобы избежать циклических импортов
        from backend.database_manager import DatabaseManager
        
        # Правильно создаем DatabaseManager с параметрами
        self.db = DatabaseManager({
            'host': 'localhost',
            'port': '5432',
            'database': 'student_course_db',
            'user': 'postgres',
            'password': 'hyhyhyjujuju'
        })
        
        self.root = tk.Tk()
        self.root.title("СУСК - Авторизация")
        self.root.geometry("450x350")
        self.root.resizable(False, False)
        
        # Применяем тему
        try:
            from frontend.theme import Theme
            Theme.apply_theme(self.root)
        except ImportError:
            # Если тема не загружается, используем базовые цвета
            self.root.configure(bg='white')
        
        self.setup_ui()
        
    def setup_ui(self):
        """Создание интерфейса окна входа"""
        # Заголовок
        title_frame = tk.Frame(self.root, bg="#2c3e50", height=80)
        title_frame.pack(fill="x")
        
        title_label = tk.Label(
            title_frame,
            text="СУСК - Авторизация",
            font=("Arial", 16, "bold"),
            bg="#2c3e50",
            fg="white"
        )
        title_label.pack(pady=15)
        
        subtitle_label = tk.Label(
            title_frame,
            text="Владимирский государственный университет",
            font=("Arial", 10),
            bg="#2c3e50",
            fg="#bdc3c7"
        )
        subtitle_label.pack(pady=(0, 10))
        
        # Фрейм для формы
        form_frame = tk.Frame(self.root, bg="white")
        form_frame.pack(pady=25, padx=40, fill="both")
        
        # Поле для логина
        tk.Label(form_frame, text="Логин:", bg="white", 
                font=("Arial", 10)).grid(row=0, column=0, padx=5, pady=10, sticky="w")
        self.username_entry = tk.Entry(form_frame, width=35, font=("Arial", 10))
        self.username_entry.grid(row=0, column=1, padx=5, pady=10)
        self.username_entry.focus()  # Фокус на поле логина
        
        # Поле для пароля
        tk.Label(form_frame, text="Пароль:", bg="white",
                font=("Arial", 10)).grid(row=1, column=0, padx=5, pady=10, sticky="w")
        self.password_entry = tk.Entry(form_frame, width=35, show="●", font=("Arial", 10))
        self.password_entry.grid(row=1, column=1, padx=5, pady=10)
        
        # Кнопка Enter для входа
        self.password_entry.bind('<Return>', lambda event: self.login())
        
        # Кнопки
        button_frame = tk.Frame(self.root, bg="white")
        button_frame.pack(pady=15)
        
        # Стилизованные кнопки
        login_btn = tk.Button(button_frame,
                             text="ВОЙТИ",
                             command=self.login,
                             bg="#3498db",
                             fg="white",
                             font=("Arial", 11, "bold"),
                             padx=25,
                             pady=8,
                             cursor="hand2",
                             relief="flat")
        login_btn.pack(side="left", padx=5)
        
        exit_btn = tk.Button(button_frame,
                            text="ВЫХОД",
                            command=self.root.quit,
                            bg="#95a5a6",
                            fg="white",
                            font=("Arial", 11, "bold"),
                            padx=25,
                            pady=8,
                            cursor="hand2",
                            relief="flat")
        exit_btn.pack(side="left", padx=5)
        
        # Тестовые данные
        test_frame = tk.LabelFrame(self.root, text="Тестовые пользователи", 
                                  font=("Arial", 10, "bold"),
                                  bg="white", fg="#2c3e50")
        test_frame.pack(pady=15, padx=40, fill="x")
        
        users_info = [
            "👑 Администратор: admin / admin123",
            "👨‍🏫 Преподаватель: teacher1 / teacher123", 
            "👨‍🎓 Студент: student1 / student123"
        ]
        
        for info in users_info:
            tk.Label(test_frame, text=info, bg="white", 
                    font=("Arial", 9)).pack(pady=3)
        
        # Подсказка
        hint_label = tk.Label(self.root, 
                             text="Для демонстрации используйте тестовые данные выше",
                             font=("Arial", 8),
                             bg="white",
                             fg="#7f8c8d")
        hint_label.pack(pady=5)
        
    def hash_password(self, password):
        """Хеширование пароля"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def login(self):
        """Проверка логина и пароля"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not username or not password:
            messagebox.showwarning("Предупреждение", "Введите логин и пароль")
            self.username_entry.focus()
            return
        
        if len(password) < 6:
            messagebox.showwarning("Предупреждение", "Пароль должен быть не менее 6 символов")
            self.password_entry.focus()
            return
        
        # Хешируем пароль
        password_hash = self.hash_password(password)
        
        # Проверяем в базе данных
        try:
            user = self.db.authenticate_user(username, password_hash)
            
            if user:
                # user - это словарь: {'user_id': ..., 'role_name': ..., 'email': ...}
                messagebox.showinfo("Успех", f"Добро пожаловать, {username}!\nРоль: {user['role_name']}")
                self.root.destroy()
                self.on_login_success(user['user_id'], username, user['role_name'])
            else:
                messagebox.showerror("Ошибка", "Неверный логин или пароль")
                self.password_entry.delete(0, tk.END)
                self.password_entry.focus()
                
        except Exception as e:
            messagebox.showerror("Ошибка подключения", 
                               f"Не удалось подключиться к базе данных:\n{str(e)}")
    
    def run(self):
        """Запуск окна входа"""
        self.root.mainloop()