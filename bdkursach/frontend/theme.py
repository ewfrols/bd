"""
Тема оформления для СУСК согласно ТЗ
Цветовая палитра: академические тона (синий, серый, белый)
"""

class Theme:
    # Основные цвета (академическая палитра)
    PRIMARY_BLUE = "#1E3A8A"  # Темно-синий
    SECONDARY_BLUE = "#3B82F6"  # Синий
    LIGHT_BLUE = "#93C5FD"  # Светло-синий
    GRAY = "#6B7280"  # Серый
    LIGHT_GRAY = "#E5E7EB"  # Светло-серый
    WHITE = "#FFFFFF"  # Белый
    BACKGROUND = "#F9FAFB"  # Фон
    
    # Семантические цвета (статусы)
    GREEN = "#10B981"  # Активный
    RED = "#EF4444"  # Отчислен/Отменен
    ORANGE = "#F59E0B"  # Академический отпуск/Модерация
    
    # Шрифты
    FONT_FAMILY = "Segoe UI"  # Пропорциональный шрифт с поддержкой кириллицы
    FONT_SIZE_TITLE = 14
    FONT_SIZE_NORMAL = 10
    FONT_SIZE_SMALL = 9
    
    @staticmethod
    def apply_theme(root):
        """Применяет тему к главному окну"""
        root.configure(bg=Theme.BACKGROUND)
        
        # Стиль для кнопок
        root.option_add("*Button*background", Theme.SECONDARY_BLUE)
        root.option_add("*Button*foreground", Theme.WHITE)
        root.option_add("*Button*font", (Theme.FONT_FAMILY, Theme.FONT_SIZE_NORMAL))
        root.option_add("*Button*relief", "flat")
        root.option_add("*Button*padX", 10)
        root.option_add("*Button*padY", 5)
        
        # Стиль для меток
        root.option_add("*Label*background", Theme.BACKGROUND)
        root.option_add("*Label*foreground", Theme.PRIMARY_BLUE)
        root.option_add("*Label*font", (Theme.FONT_FAMILY, Theme.FONT_SIZE_NORMAL))
        
        # Стиль для заголовков
        root.option_add("*Label*font", (Theme.FONT_FAMILY, Theme.FONT_SIZE_TITLE, "bold"))
        
        # Стиль для полей ввода
        root.option_add("*Entry*background", Theme.WHITE)
        root.option_add("*Entry*foreground", Theme.GRAY)
        root.option_add("*Entry*font", (Theme.FONT_FAMILY, Theme.FONT_SIZE_NORMAL))
        root.option_add("*Entry*relief", "sunken")
        root.option_add("*Entry*borderwidth", 1)
        
        # Стиль для текстовых полей
        root.option_add("*Text*background", Theme.WHITE)
        root.option_add("*Text*foreground", Theme.GRAY)
        root.option_add("*Text*font", (Theme.FONT_FAMILY, Theme.FONT_SIZE_NORMAL))
        
        # Стиль для фреймов
        root.option_add("*Frame*background", Theme.BACKGROUND)