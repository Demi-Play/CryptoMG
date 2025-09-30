import customtkinter as ctk
from tkinter import messagebox
import threading
import time
from api_client import CryptoManagerAPI
from ui_components import PasswordEntryDialog, DecryptDialog, EntryDetailsDialog

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class CryptoManagerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Crypto Password Manager - Secure Vault")
        self.geometry("900x800")
        self.minsize(700, 500)

        self.api_client = CryptoManagerAPI()
        self.master_password = None
        self.entries = []
        self.current_view = "vault"  # vault, stats, settings

        self.create_widgets()
        self.check_backend_connection()

    def create_widgets(self):
        # Создаем сетку
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # Боковая панель
        self.create_sidebar()

        # Основная область
        self.main_frame = ctk.CTkFrame(self, corner_radius=0)
        self.main_frame.grid(row=0, column=1, sticky="nsew")
        self.main_frame.grid_rowconfigure(1, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)

        # Создаем разные вкладки
        self.create_vault_view()
        self.create_stats_view()
        self.create_settings_view()

        # Показываем начальную вкладку
        self.show_vault_view()

    def create_sidebar(self):
        """Создание боковой панели"""
        self.sidebar_frame = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(6, weight=1)

        # Логотип
        self.logo_label = ctk.CTkLabel(
            self.sidebar_frame,
            text="🔒 Secure Vault",
            font=ctk.CTkFont(size=22, weight="bold"),
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        # Навигация
        nav_frame = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
        nav_frame.grid(row=1, column=0, padx=10, pady=10, sticky="ew")

        self.vault_button = ctk.CTkButton(
            nav_frame,
            text="🗄️ Мой сейф",
            command=self.show_vault_view,
            fg_color="transparent",
            anchor="w",
        )
        self.vault_button.pack(fill="x", pady=5)

        self.stats_button = ctk.CTkButton(
            nav_frame,
            text="📊 Статистика",
            command=self.show_stats_view,
            fg_color="transparent",
            anchor="w",
        )
        self.stats_button.pack(fill="x", pady=5)

        self.settings_button = ctk.CTkButton(
            nav_frame,
            text="⚙️ Настройки",
            command=self.show_settings_view,
            fg_color="transparent",
            anchor="w",
        )
        self.settings_button.pack(fill="x", pady=5)

        # Быстрые действия
        action_frame = ctk.CTkFrame(self.sidebar_frame)
        action_frame.grid(row=2, column=0, padx=10, pady=10, sticky="ew")

        ctk.CTkLabel(
            action_frame, text="Быстрые действия:", font=ctk.CTkFont(weight="bold")
        ).pack(anchor="w", pady=(5, 10))

        self.add_entry_button = ctk.CTkButton(
            action_frame, text="➕ Новая запись", command=self.add_entry_dialog
        )
        self.add_entry_button.pack(fill="x", pady=5)

        self.refresh_button = ctk.CTkButton(
            action_frame, text="🔄 Обновить", command=self.load_entries
        )
        self.refresh_button.pack(fill="x", pady=5)

        # Статус
        status_frame = ctk.CTkFrame(self.sidebar_frame)
        status_frame.grid(row=3, column=0, padx=10, pady=10, sticky="ew")

        ctk.CTkLabel(
            status_frame, text="Статус системы:", font=ctk.CTkFont(weight="bold")
        ).pack(anchor="w", pady=(5, 5))

        self.connection_status = ctk.CTkLabel(
            status_frame, text="Проверка...", text_color="yellow"
        )
        self.connection_status.pack(anchor="w", pady=(0, 10))

        self.entries_count = ctk.CTkLabel(status_frame, text="Записей: 0")
        self.entries_count.pack(anchor="w", pady=2)

        # Настройки темы
        theme_frame = ctk.CTkFrame(self.sidebar_frame)
        theme_frame.grid(row=7, column=0, padx=10, pady=10, sticky="ew")

        ctk.CTkLabel(theme_frame, text="Тема интерфейса:").pack(anchor="w", pady=(5, 5))

        self.appearance_mode = ctk.StringVar(value="Dark")
        ctk.CTkOptionMenu(
            theme_frame,
            values=["Dark", "Light", "System"],
            variable=self.appearance_mode,
            command=self.change_appearance_mode,
        ).pack(fill="x", pady=5)

    def create_vault_view(self):
        """Создание представления сейфа"""
        self.vault_frame = ctk.CTkFrame(
            self.main_frame, corner_radius=0, fg_color="transparent"
        )

        # Заголовок и поиск
        header_frame = ctk.CTkFrame(self.vault_frame, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        header_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            header_frame, text="🗄️ Мой сейф", font=ctk.CTkFont(size=24, weight="bold")
        ).grid(row=0, column=0, sticky="w")

        # Поиск
        search_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        search_frame.grid(row=0, column=1, sticky="e")

        self.search_entry = ctk.CTkEntry(
            search_frame, placeholder_text="Поиск...", width=200
        )
        self.search_entry.pack(side="left", padx=5)
        self.search_entry.bind("<KeyRelease>", self.on_search)

        ctk.CTkButton(search_frame, text="🔍", width=40, command=self.on_search).pack(
            side="left", padx=5
        )

        # Область с записями
        self.entries_container = ctk.CTkScrollableFrame(self.vault_frame, height=200)
        self.entries_container.grid(row=1, column=0, padx=20, pady=20, sticky="nsew")
        self.entries_container.grid_columnconfigure(2, weight=1)

        self.vault_frame.grid_rowconfigure(1, weight=0)
        self.vault_frame.grid_columnconfigure(0, weight=6)

    def create_stats_view(self):
        """Создание представления статистики"""
        self.stats_frame = ctk.CTkFrame(
            self.main_frame, corner_radius=0, fg_color="transparent"
        )

        ctk.CTkLabel(
            self.stats_frame,
            text="📊 Статистика",
            font=ctk.CTkFont(size=24, weight="bold"),
        ).pack(anchor="w", padx=20, pady=20)

        # Статистические карточки
        stats_container = ctk.CTkFrame(self.stats_frame, fg_color="transparent")
        stats_container.pack(fill="both", expand=True, padx=20, pady=20)

        self.stats_cards_frame = ctk.CTkFrame(stats_container)
        self.stats_cards_frame.pack(fill="x", pady=20)

        # Заполнитель
        ctk.CTkLabel(self.stats_frame, text="Загрузка статистики...").pack(pady=50)

    def create_settings_view(self):
        """Создание представления настроек"""
        self.settings_frame = ctk.CTkFrame(
            self.main_frame, corner_radius=0, fg_color="transparent"
        )

        ctk.CTkLabel(
            self.settings_frame,
            text="⚙️ Настройки",
            font=ctk.CTkFont(size=24, weight="bold"),
        ).pack(anchor="w", padx=20, pady=20)

        # Настройки безопасности
        security_frame = ctk.CTkFrame(self.settings_frame)
        security_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            security_frame,
            text="Безопасность",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).pack(anchor="w", padx=15, pady=15)

        ctk.CTkButton(
            security_frame,
            text="Сменить мастер-пароль",
            command=self.change_master_password,
        ).pack(anchor="w", padx=15, pady=10)

        ctk.CTkButton(
            security_frame, text="Экспорт данных", command=self.export_data
        ).pack(anchor="w", padx=15, pady=10)

        # Настройки приложения
        app_frame = ctk.CTkFrame(self.settings_frame)
        app_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            app_frame, text="Приложение", font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=15, pady=15)

        self.auto_lock_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            app_frame, text="Автоблокировка через 5 минут", variable=self.auto_lock_var
        ).pack(anchor="w", padx=15, pady=5)

        self.clipboard_clear_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            app_frame,
            text="Очищать буфер через 30 секунд",
            variable=self.clipboard_clear_var,
        ).pack(anchor="w", padx=15, pady=5)

    def show_vault_view(self):
        """Показать представление сейфа"""
        self.hide_all_views()
        self.vault_frame.grid(row=0, column=0, sticky="nsew")
        self.current_view = "vault"
        self.load_entries()

    def show_stats_view(self):
        """Показать представление статистики"""
        self.hide_all_views()
        self.stats_frame.grid(row=0, column=0, sticky="nsew")
        self.current_view = "stats"
        self.load_stats()

    def show_settings_view(self):
        """Показать представление настроек"""
        self.hide_all_views()
        self.settings_frame.grid(row=0, column=0, sticky="nsew")
        self.current_view = "settings"

    def hide_all_views(self):
        """Скрыть все представления"""
        for frame in [self.vault_frame, self.stats_frame, self.settings_frame]:
            frame.grid_forget()

    def change_appearance_mode(self, new_mode):
        ctk.set_appearance_mode(new_mode)

    def check_backend_connection(self):
        """Проверка подключения к бэкенду"""

        def check_connection():
            while True:
                try:
                    response = self.api_client.session.get("http://localhost:8005/")
                    if response.status_code == 200:
                        self.connection_status.configure(
                            text="✓ Подключено", text_color="green"
                        )
                        if self.current_view == "vault":
                            self.load_entries()
                        elif self.current_view == "stats":
                            self.load_stats()
                        break
                    else:
                        self.connection_status.configure(
                            text="❌ Ошибка сервера", text_color="red"
                        )
                except:
                    self.connection_status.configure(
                        text="❌ Нет подключения", text_color="red"
                    )

                time.sleep(2)

        thread = threading.Thread(target=check_connection, daemon=True)
        thread.start()

    def load_entries(self):
        """Загрузка записей с сервера"""
        def load():
            response = self.api_client.get_all_entries()
            
            # Очищаем область записей
            for widget in self.entries_container.winfo_children():
                widget.destroy()
            
            if response and isinstance(response, list):
                self.entries = response
                self.entries_count.configure(text=f"Записей: {len(response)}")
                
                if not response:
                    no_data_label = ctk.CTkLabel(self.entries_container, 
                                            text="Нет сохраненных записей\n\n"
                                                    "Нажмите 'Новая запись' чтобы создать первую запись",
                                            font=ctk.CTkFont(size=16))
                    no_data_label.grid(row=0, column=0, padx=20, pady=50)
                    return
                
                # Создаем фрейм для сетки карточек
                grid_frame = ctk.CTkFrame(self.entries_container, fg_color="transparent")
                grid_frame.pack(fill="both", expand=True, padx=10, pady=10)
                
                # Настраиваем сетку 2 колонки
                grid_frame.grid_columnconfigure(0, weight=1)
                grid_frame.grid_columnconfigure(1, weight=1)
                grid_frame.grid_rowconfigure(0, weight=0)
                
                # Отображаем записи в виде сетки 2 колонки
                for i, entry in enumerate(response):
                    row = i // 2  # Целочисленное деление для определения строки
                    col = i % 2   # Остаток для определения колонки
                    
                    self.create_entry_card(grid_frame, entry, row, col)
            else:
                error_label = ctk.CTkLabel(self.entries_container, 
                                        text="Ошибка загрузки данных",
                                        text_color="red")
                error_label.pack(pady=20)
        
        # Показываем индикатор загрузки
        for widget in self.entries_container.winfo_children():
            widget.destroy()
        
        loading_label = ctk.CTkLabel(self.entries_container, text="Загрузка...")
        loading_label.pack(pady=20)
        
        thread = threading.Thread(target=load, daemon=True)
        thread.start()

    def create_entry_card(self, parent, entry, row, col):
        """Создание карточки записи в сетке"""
        card_frame = ctk.CTkFrame(parent, corner_radius=15, height=180)
        card_frame.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        card_frame.grid_propagate(False)  # Фиксируем размер карточки
        card_frame.grid_columnconfigure(0, weight=1)
        
        # Заголовок с иконкой
        icon = self.get_entry_icon(entry.get('data', {}))
        title_frame = ctk.CTkFrame(card_frame, fg_color="transparent")
        title_frame.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 10))
        
        ctk.CTkLabel(title_frame, text=icon, font=ctk.CTkFont(size=16)).pack(side="left")
        title_label = ctk.CTkLabel(title_frame, text=entry['title'],
                                font=ctk.CTkFont(size=14, weight="bold"))
        title_label.pack(side="left", padx=8, fill="x", expand=True)
        
        # Теги
        if entry.get('tags'):
            tags_text = entry['tags']
            # Обрезаем длинные теги
            if len(tags_text) > 30:
                tags_text = tags_text[:27] + "..."
                
            tags_label = ctk.CTkLabel(card_frame, text=f"🏷️ {tags_text}",
                                    text_color=("gray50", "gray40"),
                                    font=ctk.CTkFont(size=11))
            tags_label.grid(row=1, column=0, sticky="w", padx=15, pady=(0, 5))
        
        # Дата
        created = ""
        if 'created_at' in entry:
            try:
                # Парсим дату и форматируем
                from datetime import datetime
                if 'T' in entry['created_at']:
                    date_obj = datetime.fromisoformat(entry['created_at'].replace('Z', '+00:00'))
                    created = date_obj.strftime("%d.%m.%Y")
                else:
                    created = entry['created_at']
            except:
                created = entry['created_at']
        else:
            created = 'Неизвестно'
            
        date_label = ctk.CTkLabel(card_frame, text=f"📅 {created}",
                                text_color=("gray50", "gray40"),
                                font=ctk.CTkFont(size=11))
        date_label.grid(row=2, column=0, sticky="w", padx=15, pady=(0, 15))
        
        # Кнопки действий
        button_frame = ctk.CTkFrame(card_frame, fg_color="transparent")
        button_frame.grid(row=3, column=0, sticky="ew", padx=15, pady=(0, 15))
        
        # Левая группа кнопок
        left_button_frame = ctk.CTkFrame(button_frame, fg_color="transparent")
        left_button_frame.pack(side="left", fill="x", expand=True)
        
        ctk.CTkButton(left_button_frame, text="👁️ Просмотр", 
                    command=lambda e=entry: self.view_entry(e),
                    width=80, height=32).pack(side="left", padx=2)
        
        ctk.CTkButton(left_button_frame, text="📋 Копировать", 
                    command=lambda e=entry: self.copy_entry_data(e),
                    width=80, height=32).pack(side="left", padx=2)
        
        # Правая кнопка удаления
        ctk.CTkButton(button_frame, text="🗑️", 
                    command=lambda e=entry: self.delete_entry(e),
                    width=40, height=32,
                    fg_color="#e74c3c", hover_color="#c0392b").pack(side="right", padx=2)

    def get_entry_icon(self, data):
        """Получение иконки для типа записи"""
        entry_type = data.get('type', 'login')
        if entry_type == 'login':
            return '🔐'
        elif entry_type == 'card':
            return '💳'
        elif entry_type == 'note':
            return '📝'
        else:
            return '📁'

    def load_stats(self):
        """Загрузка статистики"""

        def load():
            response = self.api_client.get_stats()

            # Очищаем старые карточки
            for widget in self.stats_cards_frame.winfo_children():
                widget.destroy()

            if response.get("success"):
                stats = response["stats"]

                # Создаем карточки статистики
                stats_data = [
                    ("📊 Всего записей", stats["total_entries"], "blue"),
                    ("🏷️ Уникальных тегов", stats["unique_tags"], "green"),
                    ("🕒 Недавние записи", stats["recent_entries"], "orange"),
                ]

                for i, (title, value, color) in enumerate(stats_data):
                    card = ctk.CTkFrame(self.stats_cards_frame)
                    card.grid(row=0, column=i, padx=10, pady=10, sticky="nsew")

                    ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=14)).pack(
                        pady=(15, 5)
                    )

                    ctk.CTkLabel(
                        card,
                        text=str(value),
                        font=ctk.CTkFont(size=24, weight="bold"),
                        text_color=color,
                    ).pack(pady=(5, 15))

                self.stats_cards_frame.grid_columnconfigure((0, 1, 2), weight=1)

        thread = threading.Thread(target=load, daemon=True)
        thread.start()

    def on_search(self, event=None):
        """Поиск по записям"""
        search_term = self.search_entry.get().lower().strip()
        
        if not hasattr(self, 'entries_container'):
            return
            
        # Ищем grid_frame внутри entries_container
        for widget in self.entries_container.winfo_children():
            if isinstance(widget, ctk.CTkFrame):
                # Это наш grid_frame с карточками
                for card in widget.winfo_children():
                    if isinstance(card, ctk.CTkFrame):
                        # Ищем заголовок в карточке
                        title_frame = card.winfo_children()[0]
                        if len(title_frame.winfo_children()) > 1:
                            title_label = title_frame.winfo_children()[1]
                            title = title_label.cget("text").lower()
                            
                            if search_term in title:
                                card.grid()
                            else:
                                card.grid_remove()

    def add_entry_dialog(self):
        """Диалог добавления новой записи"""
        if not self.check_master_password():
            return
        
        dialog = PasswordEntryDialog(self, self.api_client)
        self.wait_window(dialog)
        
        if dialog.result:
            self.save_entry(dialog.result)
    
    def check_master_password(self):
        """Проверка установки мастер-пароля"""
        if not self.master_password:
            # Запрашиваем мастер-пароль
            password_dialog = DecryptDialog(self, "установки мастер-пароля", "настройки")
            self.wait_window(password_dialog)
            
            if password_dialog.result:
                response = self.api_client.set_master_password(password_dialog.result)
                if response.get('success'):
                    self.master_password = password_dialog.result
                    messagebox.showinfo("Успех", "Мастер-пароль установлен")
                    return True
                else:
                    messagebox.showerror("Ошибка", response.get('error', 'Неизвестная ошибка'))
                    return False
            else:
                return False
        return True
    
    def save_entry(self, entry_data):
        """Сохранение записи на сервер"""
        response = self.api_client.create_entry(
            entry_data['title'],
            entry_data['data'],
            entry_data['tags']
        )
        
        if isinstance(response, dict) and 'id' in response:
            messagebox.showinfo("Успех", "Запись успешно сохранена")
            self.load_entries()
        else:
            error_msg = response.get('error', 'Неизвестная ошибка') if isinstance(response, dict) else 'Ошибка сервера'
            messagebox.showerror("Ошибка", f"Не удалось сохранить запись: {error_msg}")
    
    def view_entry(self, entry):
        """Просмотр деталей записи"""
        password_dialog = DecryptDialog(self, entry['title'], "просмотра")
        self.wait_window(password_dialog)
        
        if password_dialog.result:
            response = self.api_client.decrypt_entry(entry['id'], password_dialog.result)
            
            if response.get('success'):
                EntryDetailsDialog(self, entry['title'], response['data'])
            else:
                messagebox.showerror("Ошибка", response.get('error', 'Неизвестная ошибка'))
    
    def copy_entry_data(self, entry):
        """Копирование данных записи в буфер"""
        password_dialog = DecryptDialog(self, entry['title'], "копирования")
        self.wait_window(password_dialog)
        
        if password_dialog.result:
            response = self.api_client.decrypt_entry(entry['id'], password_dialog.result)
            
            if response.get('success'):
                data = response['data']
                # Предлагаем выбрать что копировать
                self.show_copy_options(data, entry['title'])
            else:
                messagebox.showerror("Ошибка", response.get('error', 'Неизвестная ошибка'))
    
    def show_copy_options(self, data, title):
        """Диалог выбора данных для копирования"""
        copy_dialog = ctk.CTkToplevel(self)
        copy_dialog.title(f"Копирование: {title}")
        copy_dialog.geometry("400x300")
        copy_dialog.resizable(False, False)
        copy_dialog.transient(self)
        copy_dialog.grab_set()
        
        main_frame = ctk.CTkFrame(copy_dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(main_frame, text="Выберите данные для копирования:",
                    font=ctk.CTkFont(weight="bold")).pack(pady=(0, 15))
        
        # Создаем кнопки для каждого поля
        fields_to_copy = []
        
        def find_fields(data, prefix=""):
            for key, value in data.items():
                if key == "type":
                    continue
                if isinstance(value, dict):
                    find_fields(value, f"{prefix}{key}.")
                elif value and isinstance(value, str):
                    fields_to_copy.append((f"{prefix}{key}", value))
        
        find_fields(data)
        
        scroll_frame = ctk.CTkScrollableFrame(main_frame)
        scroll_frame.pack(fill="both", expand=True)
        
        for field_name, field_value in fields_to_copy:
            btn_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
            btn_frame.pack(fill="x", pady=2)
            
            ctk.CTkButton(btn_frame, text=field_name, width=200,
                         command=lambda v=field_value: self.copy_and_close(v, copy_dialog)).pack(side="left")
            
            # Показываем превью значения (скрываем чувствительные данные)
            preview = field_value
            if any(sensitive in field_name.lower() for sensitive in 
                  ['password', 'cvv', 'pin', 'secret', 'key']):
                preview = "•" * min(8, len(field_value))
            
            ctk.CTkLabel(btn_frame, text=preview, 
                        text_color=("gray50", "gray40")).pack(side="left", padx=10)
        
        ctk.CTkButton(main_frame, text="Отмена", 
                     command=copy_dialog.destroy).pack(pady=10)
    
    def copy_and_close(self, value, dialog):
        """Копирование значения и закрытие диалога"""
        pyperclip.copy(value)
        messagebox.showinfo("Успех", "Данные скопированы в буфер обмена")
        dialog.destroy()
    
    def delete_entry(self, entry):
        """Удаление записи"""
        password_dialog = DecryptDialog(self, entry['title'], "удаления")
        self.wait_window(password_dialog)
        
        if password_dialog.result:
            if messagebox.askyesno("Подтверждение", 
                                 f"Вы уверены, что хотите удалить запись '{entry['title']}'?"):
                response = self.api_client.delete_entry(entry['id'])
                
                if response.get('success'):
                    messagebox.showinfo("Успех", "Запись удалена")
                    self.load_entries()
                else:
                    messagebox.showerror("Ошибка", response.get('error', 'Неизвестная ошибка'))
    
    def change_master_password(self):
        """Смена мастер-пароля"""
        # Запрашиваем текущий пароль
        current_dialog = DecryptDialog(self, "смены мастер-пароля", "подтверждения")
        self.wait_window(current_dialog)
        
        if not current_dialog.result:
            return
        
        # Запрашиваем новый пароль
        new_dialog = ctk.CTkToplevel(self)
        new_dialog.title("Новый мастер-пароль")
        new_dialog.geometry("400x250")
        new_dialog.resizable(False, False)
        new_dialog.transient(self)
        new_dialog.grab_set()
        
        main_frame = ctk.CTkFrame(new_dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(main_frame, text="Введите новый мастер-пароль:",
                    font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(0, 10))
        
        new_password = ctk.CTkEntry(main_frame, placeholder_text="Новый пароль", show="•")
        new_password.pack(fill="x", pady=(0, 10))
        
        confirm_password = ctk.CTkEntry(main_frame, placeholder_text="Подтвердите пароль", show="•")
        confirm_password.pack(fill="x", pady=(0, 20))
        
        def save_new_password():
            new_pass = new_password.get()
            confirm_pass = confirm_password.get()
            
            if len(new_pass) < 8:
                messagebox.showerror("Ошибка", "Пароль должен быть не менее 8 символов")
                return
            
            if new_pass != confirm_pass:
                messagebox.showerror("Ошибка", "Пароли не совпадают")
                return
            
            # Здесь должна быть логика смены пароля
            # Пока просто устанавливаем новый
            response = self.api_client.set_master_password(new_pass)
            if response.get('success'):
                self.master_password = new_pass
                messagebox.showinfo("Успех", "Мастер-пароль успешно изменен")
                new_dialog.destroy()
            else:
                messagebox.showerror("Ошибка", response.get('error', 'Неизвестная ошибка'))
        
        button_frame = ctk.CTkFrame(main_frame)
        button_frame.pack(fill="x", pady=10)
        
        ctk.CTkButton(button_frame, text="Отмена", 
                     command=new_dialog.destroy).pack(side="right", padx=5)
        
        ctk.CTkButton(button_frame, text="Сохранить", 
                     command=save_new_password).pack(side="right", padx=5)
    
    def export_data(self):
        """Экспорт данных"""
        password_dialog = DecryptDialog(self, "экспорта данных", "подтверждения")
        self.wait_window(password_dialog)
        
        if password_dialog.result:
            # Получаем все записи
            entries = self.api_client.get_all_entries()
            if isinstance(entries, list):
                # Расшифровываем все записи
                decrypted_data = []
                for entry in entries:
                    response = self.api_client.decrypt_entry(entry['id'], password_dialog.result)
                    if response.get('success'):
                        decrypted_data.append({
                            'title': entry['title'],
                            'data': response['data'],
                            'tags': entry.get('tags', ''),
                            'created_at': entry.get('created_at', '')
                        })
                
                # Сохраняем в файл
                import json
                from datetime import datetime
                
                filename = f"crypto_vault_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(decrypted_data, f, ensure_ascii=False, indent=2)
                
                messagebox.showinfo("Успех", f"Данные экспортированы в файл: {filename}")
            else:
                messagebox.showerror("Ошибка", "Не удалось получить данные для экспорта")

if __name__ == "__main__":
    app = CryptoManagerApp()
    app.mainloop()