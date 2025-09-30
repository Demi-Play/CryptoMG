import customtkinter as ctk
from tkinter import messagebox
import json
from datetime import datetime
import pyperclip


class PasswordEntryDialog(ctk.CTkToplevel):
    def __init__(self, parent, api_client, entry_data=None, mode="create"):
        super().__init__(parent)
        self.api_client = api_client
        self.entry_data = entry_data
        self.mode = mode
        self.result = None

        self.title("Добавить запись" if mode == "create" else "Редактировать запись")
        self.geometry("600x700")
        self.resizable(False, False)

        self.transient(parent)
        self.grab_set()

        self.create_widgets()
        if mode == "edit" and entry_data:
            self.load_entry_data()

    def create_widgets(self):
        # Основной фрейм с прокруткой
        main_frame = ctk.CTkScrollableFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Заголовок
        ctk.CTkLabel(
            main_frame,
            text="Название записи:",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).pack(anchor="w", pady=(0, 5))
        self.title_entry = ctk.CTkEntry(
            main_frame,
            placeholder_text="Например: GitHub, Банковская карта, Заметка...",
        )
        self.title_entry.pack(fill="x", pady=(0, 15))

        # Тип записи
        ctk.CTkLabel(
            main_frame, text="Тип записи:", font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", pady=(0, 5))

        self.entry_type = ctk.StringVar(value="login")
        type_frame = ctk.CTkFrame(main_frame)
        type_frame.pack(fill="x", pady=(0, 15))

        ctk.CTkRadioButton(
            type_frame,
            text="Логин/Пароль",
            variable=self.entry_type,
            value="login",
            command=self.on_type_change,
        ).pack(side="left", padx=10, pady=5)
        ctk.CTkRadioButton(
            type_frame,
            text="Банковская карта",
            variable=self.entry_type,
            value="card",
            command=self.on_type_change,
        ).pack(side="left", padx=10, pady=5)
        ctk.CTkRadioButton(
            type_frame,
            text="Заметка",
            variable=self.entry_type,
            value="note",
            command=self.on_type_change,
        ).pack(side="left", padx=10, pady=5)
        ctk.CTkRadioButton(
            type_frame,
            text="Другое",
            variable=self.entry_type,
            value="other",
            command=self.on_type_change,
        ).pack(side="left", padx=10, pady=5)

        # Динамические поля
        self.fields_frame = ctk.CTkFrame(main_frame)
        self.fields_frame.pack(fill="x", pady=(0, 15))

        self.create_login_fields()

        # Дополнительные поля
        ctk.CTkLabel(
            main_frame,
            text="Дополнительные поля:",
            font=ctk.CTkFont(size=12, weight="bold"),
        ).pack(anchor="w", pady=(0, 5))

        additional_frame = ctk.CTkFrame(main_frame)
        additional_frame.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(additional_frame, text="Ключ:").grid(
            row=0, column=0, sticky="w", padx=10, pady=5
        )
        ctk.CTkLabel(additional_frame, text="Значение:").grid(
            row=0, column=1, sticky="w", padx=10, pady=5
        )

        self.key_entry = ctk.CTkEntry(
            additional_frame, placeholder_text="например, PIN-код"
        )
        self.key_entry.grid(row=1, column=0, sticky="ew", padx=10, pady=5)

        self.value_entry = ctk.CTkEntry(additional_frame, placeholder_text="значение")
        self.value_entry.grid(row=1, column=1, sticky="ew", padx=10, pady=5)

        ctk.CTkButton(
            additional_frame,
            text="Добавить поле",
            command=self.add_custom_field,
            width=120,
        ).grid(row=1, column=2, padx=10, pady=5)

        additional_frame.columnconfigure(0, weight=1)
        additional_frame.columnconfigure(1, weight=1)

        # Пользовательские поля
        self.custom_fields_frame = ctk.CTkFrame(main_frame)
        self.custom_fields_frame.pack(fill="x", pady=(0, 15))
        self.custom_fields = []

        # Заметки
        ctk.CTkLabel(
            main_frame, text="Заметки:", font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", pady=(0, 5))
        self.notes_text = ctk.CTkTextbox(main_frame, height=100)
        self.notes_text.pack(fill="x", pady=(0, 15))

        # Теги
        ctk.CTkLabel(
            main_frame, text="Теги (через запятую):", font=ctk.CTkFont(size=12)
        ).pack(anchor="w", pady=(0, 5))
        self.tags_entry = ctk.CTkEntry(
            main_frame, placeholder_text="работа, личное, важное..."
        )
        self.tags_entry.pack(fill="x", pady=(0, 20))

        # Кнопки
        button_frame = ctk.CTkFrame(main_frame)
        button_frame.pack(fill="x", pady=10)

        ctk.CTkButton(
            button_frame,
            text="Отмена",
            command=self.cancel,
            fg_color="transparent",
            border_width=2,
        ).pack(side="right", padx=5)

        ctk.CTkButton(button_frame, text="Сохранить", command=self.save).pack(
            side="right", padx=5
        )

    def on_type_change(self):
        """Изменение полей в зависимости от типа записи"""
        for widget in self.fields_frame.winfo_children():
            widget.destroy()

        if self.entry_type.get() == "login":
            self.create_login_fields()
        elif self.entry_type.get() == "card":
            self.create_card_fields()
        elif self.entry_type.get() == "note":
            self.create_note_fields()
        else:
            self.create_other_fields()

    def create_login_fields(self):
        """Поля для логина/пароля"""
        # Сайт/Сервис
        ctk.CTkLabel(self.fields_frame, text="Сайт/Сервис:").grid(
            row=0, column=0, sticky="w", padx=10, pady=5
        )
        self.service_entry = ctk.CTkEntry(
            self.fields_frame, placeholder_text="example.com"
        )
        self.service_entry.grid(row=0, column=1, sticky="ew", padx=10, pady=5)

        # Логин
        ctk.CTkLabel(self.fields_frame, text="Логин/Email:").grid(
            row=1, column=0, sticky="w", padx=10, pady=5
        )
        self.login_entry = ctk.CTkEntry(
            self.fields_frame, placeholder_text="username@example.com"
        )
        self.login_entry.grid(row=1, column=1, sticky="ew", padx=10, pady=5)

        # Пароль
        ctk.CTkLabel(self.fields_frame, text="Пароль:").grid(
            row=2, column=0, sticky="w", padx=10, pady=5
        )
        self.password_entry = ctk.CTkEntry(
            self.fields_frame, placeholder_text="Ваш пароль", show="•"
        )
        self.password_entry.grid(row=2, column=1, sticky="ew", padx=10, pady=5)

        # Генератор пароля
        pass_button_frame = ctk.CTkFrame(self.fields_frame, fg_color="transparent")
        pass_button_frame.grid(row=2, column=2, padx=10, pady=5)

        self.show_password_var = ctk.BooleanVar()
        ctk.CTkCheckBox(
            pass_button_frame,
            text="Показать",
            variable=self.show_password_var,
            command=self.toggle_password_visibility,
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            pass_button_frame,
            text="Сгенерировать",
            width=100,
            command=self.generate_password,
        ).pack(side="left", padx=5)

        self.fields_frame.columnconfigure(1, weight=1)

    def create_card_fields(self):
        """Поля для банковской карты"""
        ctk.CTkLabel(self.fields_frame, text="Номер карты:").grid(
            row=0, column=0, sticky="w", padx=10, pady=5
        )
        self.card_number = ctk.CTkEntry(
            self.fields_frame, placeholder_text="1234 5678 9012 3456"
        )
        self.card_number.grid(row=0, column=1, sticky="ew", padx=10, pady=5)

        ctk.CTkLabel(self.fields_frame, text="Держатель:").grid(
            row=1, column=0, sticky="w", padx=10, pady=5
        )
        self.card_holder = ctk.CTkEntry(
            self.fields_frame, placeholder_text="IVAN IVANOV"
        )
        self.card_holder.grid(row=1, column=1, sticky="ew", padx=10, pady=5)

        ctk.CTkLabel(self.fields_frame, text="Срок:").grid(
            row=2, column=0, sticky="w", padx=10, pady=5
        )
        self.card_expiry = ctk.CTkEntry(self.fields_frame, placeholder_text="MM/YY")
        self.card_expiry.grid(row=2, column=1, sticky="ew", padx=10, pady=5)

        ctk.CTkLabel(self.fields_frame, text="CVV:").grid(
            row=3, column=0, sticky="w", padx=10, pady=5
        )
        self.card_cvv = ctk.CTkEntry(
            self.fields_frame, placeholder_text="123", show="•"
        )
        self.card_cvv.grid(row=3, column=1, sticky="ew", padx=10, pady=5)

        self.fields_frame.columnconfigure(1, weight=1)

    def create_note_fields(self):
        """Поля для заметки"""
        ctk.CTkLabel(
            self.fields_frame,
            text="Этот тип записи предназначен для хранения текстовых заметок. "
            "Используйте поле 'Заметки' ниже.",
            wraplength=400,
            justify="left",
        ).pack(padx=10, pady=10)

    def create_other_fields(self):
        """Поля для других типов записей"""
        ctk.CTkLabel(
            self.fields_frame,
            text="Используйте дополнительные поля ниже для хранения любой информации.",
            wraplength=400,
            justify="left",
        ).pack(padx=10, pady=10)

    def add_custom_field(self):
        """Добавление пользовательского поля"""
        key = self.key_entry.get().strip()
        value = self.value_entry.get().strip()

        if key and value:
            field_frame = ctk.CTkFrame(self.custom_fields_frame)
            field_frame.pack(fill="x", padx=5, pady=2)

            ctk.CTkLabel(field_frame, text=f"{key}:").pack(side="left", padx=5)
            ctk.CTkLabel(field_frame, text=value).pack(side="left", padx=5)

            ctk.CTkButton(
                field_frame,
                text="✕",
                width=30,
                height=20,
                command=lambda f=field_frame, k=key: self.remove_custom_field(f, k),
            ).pack(side="right", padx=5)

            self.custom_fields.append({"key": key, "value": value})

            self.key_entry.delete(0, "end")
            self.value_entry.delete(0, "end")

    def remove_custom_field(self, field_frame, key):
        """Удаление пользовательского поля"""
        field_frame.destroy()
        self.custom_fields = [f for f in self.custom_fields if f["key"] != key]

    def generate_password(self):
        """Генерация случайного пароля"""
        import random
        import string

        length = 16
        characters = string.ascii_letters + string.digits + "!@#$%^&*"
        password = "".join(random.choice(characters) for _ in range(length))
        self.password_entry.delete(0, "end")
        self.password_entry.insert(0, password)

    def toggle_password_visibility(self):
        if self.show_password_var.get():
            self.password_entry.configure(show="")
            if hasattr(self, "card_cvv"):
                self.card_cvv.configure(show="")
        else:
            self.password_entry.configure(show="•")
            if hasattr(self, "card_cvv"):
                self.card_cvv.configure(show="•")

    def load_entry_data(self):
        """Загрузка данных записи для редактирования"""
        if self.entry_data:
            self.title_entry.insert(0, self.entry_data.get("title", ""))
            self.tags_entry.insert(0, self.entry_data.get("tags", ""))

            # Здесь можно добавить логику для заполнения полей на основе расшифрованных данных
            # Для этого нужно сначала расшифровать запись

    def save(self):
        """Сохранение записи"""
        title = self.title_entry.get().strip()
        tags = self.tags_entry.get().strip()
        notes = self.notes_text.get("1.0", "end-1c").strip()

        if not title:
            messagebox.showerror("Ошибка", "Введите название записи")
            return

        # Формируем данные в зависимости от типа
        data = {"type": self.entry_type.get()}

        if self.entry_type.get() == "login":
            data.update(
                {
                    "service": self.service_entry.get().strip(),
                    "login": self.login_entry.get().strip(),
                    "password": self.password_entry.get().strip(),
                }
            )
        elif self.entry_type.get() == "card":
            data.update(
                {
                    "card_number": self.card_number.get().strip(),
                    "card_holder": self.card_holder.get().strip(),
                    "expiry": self.card_expiry.get().strip(),
                    "cvv": self.card_cvv.get().strip(),
                }
            )

        if notes:
            data["notes"] = notes

        # Добавляем пользовательские поля
        for field in self.custom_fields:
            data[field["key"]] = field["value"]

        # Проверяем, что есть хотя бы одно поле с данными
        has_data = any(value for key, value in data.items() if key != "type")
        if not has_data:
            messagebox.showerror("Ошибка", "Заполните хотя бы одно поле с данными")
            return

        self.result = {"title": title, "data": data, "tags": tags}
        self.destroy()

    def cancel(self):
        self.result = None
        self.destroy()


class DecryptDialog(ctk.CTkToplevel):
    def __init__(self, parent, entry_title, action="просмотра"):
        super().__init__(parent)
        self.title(f"Подтверждение пароля")
        self.geometry("400x200")
        self.resizable(False, False)
        self.result = None
        self.action = action

        self.transient(parent)
        self.grab_set()

        self.create_widgets(entry_title)

    def create_widgets(self, entry_title):
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            main_frame,
            text=f"Введите мастер-пароль для {self.action}:",
            font=ctk.CTkFont(size=14),
        ).pack(anchor="w", pady=(0, 5))

        ctk.CTkLabel(
            main_frame, text=f"'{entry_title}'", font=ctk.CTkFont(weight="bold")
        ).pack(anchor="w", pady=(0, 10))

        self.password_entry = ctk.CTkEntry(
            main_frame, placeholder_text="Мастер-пароль", show="•"
        )
        self.password_entry.pack(fill="x", pady=(0, 20))
        self.password_entry.bind("<Return>", lambda e: self.decrypt())

        button_frame = ctk.CTkFrame(main_frame)
        button_frame.pack(fill="x", pady=10)

        ctk.CTkButton(
            button_frame,
            text="Отмена",
            command=self.cancel,
            fg_color="transparent",
            border_width=2,
        ).pack(side="right", padx=5)

        ctk.CTkButton(button_frame, text="Подтвердить", command=self.decrypt).pack(
            side="right", padx=5
        )

    def decrypt(self):
        password = self.password_entry.get().strip()
        if not password:
            messagebox.showerror("Ошибка", "Введите мастер-пароль")
            return

        self.result = password
        self.destroy()

    def cancel(self):
        self.result = None
        self.destroy()


class EntryDetailsDialog(ctk.CTkToplevel):
    def __init__(self, parent, entry_title, entry_data):
        super().__init__(parent)
        self.title(f"Детали записи: {entry_title}")
        self.geometry("600x500")
        self.resizable(False, False)

        self.transient(parent)
        self.grab_set()

        self.entry_data = entry_data
        self.create_widgets()

    def create_widgets(self):
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Прокручиваемый фрейм
        scroll_frame = ctk.CTkScrollableFrame(main_frame)
        scroll_frame.pack(fill="both", expand=True)

        # Отображение данных
        self.display_data(scroll_frame, self.entry_data)

        # Кнопки действий
        button_frame = ctk.CTkFrame(main_frame)
        button_frame.pack(fill="x", pady=10)

        ctk.CTkButton(
            button_frame, text="Копировать логин", command=self.copy_login
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            button_frame, text="Копировать пароль", command=self.copy_password
        ).pack(side="left", padx=5)

        ctk.CTkButton(button_frame, text="Закрыть", command=self.destroy).pack(
            side="right", padx=5
        )

    def display_data(self, parent, data):
        """Рекурсивное отображение данных"""
        for key, value in data.items():
            if key == "type":
                continue

            if isinstance(value, dict):
                # Вложенный словарь
                ctk.CTkLabel(
                    parent, text=f"{key}:", font=ctk.CTkFont(weight="bold")
                ).pack(anchor="w", pady=(15, 5))
                self.display_data(parent, value)
            else:
                # Простое значение
                value_frame = ctk.CTkFrame(parent, fg_color="transparent")
                value_frame.pack(fill="x", pady=5)

                ctk.CTkLabel(
                    value_frame,
                    text=f"{key}:",
                    font=ctk.CTkFont(weight="bold"),
                    width=120,
                ).pack(side="left")

                # Скрываем пароли и чувствительные данные
                display_value = value
                is_sensitive = any(
                    sensitive in key.lower()
                    for sensitive in ["password", "cvv", "pin", "secret", "key"]
                )

                if is_sensitive and value:
                    display_value = "•" * 8
                    # Кнопка показа/скрытия
                    btn = ctk.CTkButton(
                        value_frame,
                        text="👁️",
                        width=30,
                        command=lambda v=value, l=ctk.CTkLabel(
                            value_frame, text="•" * 8
                        ): self.toggle_sensitive_data(v, l),
                    )
                    btn.pack(side="right", padx=5)

                value_label = ctk.CTkLabel(
                    value_frame, text=str(display_value), wraplength=400, justify="left"
                )
                value_label.pack(side="left", fill="x", expand=True)

    def toggle_sensitive_data(self, real_value, label):
        """Переключение отображения чувствительных данных"""
        current_text = label.cget("text")
        if current_text == "•" * 8:
            label.configure(text=real_value)
        else:
            label.configure(text="•" * 8)

    def copy_login(self):
        """Копирование логина в буфер обмена"""
        login = self.find_value(self.entry_data, "login")
        if login:
            pyperclip.copy(login)
            messagebox.showinfo("Успех", "Логин скопирован в буфер обмена")
        else:
            messagebox.showinfo("Информация", "Логин не найден")

    def copy_password(self):
        """Копирование пароля в буфер обмена"""
        password = self.find_value(self.entry_data, "password")
        if password:
            pyperclip.copy(password)
            messagebox.showinfo("Успех", "Пароль скопирован в буфер обмена")
        else:
            messagebox.showinfo("Информация", "Пароль не найден")

    def find_value(self, data, key):
        """Рекурсивный поиск значения по ключу"""
        if isinstance(data, dict):
            for k, v in data.items():
                if k == key:
                    return v
                if isinstance(v, dict):
                    result = self.find_value(v, key)
                    if result:
                        return result
        return None
