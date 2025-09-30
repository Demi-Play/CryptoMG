from crypt_func import crypto_vault, save_to_vault, load_from_vault

# ================================================================================================
print(" БАЗОВОЕ ИСПОЛЬЗОВАНИЕ ")
# ================================================================================================

print("Шифрование строки")
secret_text = "Мой супер-секретный пароль"
encrypted = crypto_vault("master123", secret_text)
print("Зашифровано:", encrypted)

print("Дешифрование")
decrypted = crypto_vault("master123", encrypted_package=encrypted)
print("Расшифровано:", decrypted)

# ================================================================================================
print("РАБОТА С РАЗНЫМИ ТИПАМИ ДАННЫХ")
# ================================================================================================

print("Шифрование словаря (идеально для логинов/паролей)")
account_data = {
    "service": "github.com",
    "login": "my_username",
    "password": "super_strong_password_123",
    "notes": "Рабочий аккаунт",
    "2fa": True,
}
print("Полученные данные: ", account_data)

encrypted_account = crypto_vault("master123", account_data)
print('enc_acc: ', encrypted_account)
decrypted_account = crypto_vault("master123", encrypted_package=encrypted_account)
print('dec_acc: ', decrypted_account)
print("Аккаунт:", decrypted_account)

print("Шифрование списка")
passwords_list = ["pass1", "pass2", "pass3"]
encrypted_list = crypto_vault("master123", passwords_list)
decrypted_list = crypto_vault("master123", encrypted_package=encrypted_list)
print("Список:", decrypted_list)

# ================================================================================================
print("РАБОТА С JSON СТРОКАМИ")
# ================================================================================================

print("Шифрование с возвратом JSON строки")
encrypted_json = crypto_vault("master123", account_data, return_json=True)
print("JSON строка:", encrypted_json[:100] + "...")

print("Дешифрование из JSON строки")
decrypted_from_json = crypto_vault("master123", encrypted_package=encrypted_json)
print("Из JSON:", decrypted_from_json)

# ================================================================================================
print("РАБОТА С ФАЙЛАМИ")
# ================================================================================================

print("Сохранение в файл")
save_to_vault("my_vault.dat", "master123", account_data)
print("Сохранено в файл")

print("Загрузка из файла")
loaded_data = load_from_vault("my_vault.dat", "master123")
print("Загружено:", loaded_data)

# ================================================================================================
# ОБРАБОТКА ОШИБОК(ТЕсТЫ)
# ================================================================================================

try:
    # Неверный пароль
    crypto_vault("wrong_password", encrypted_package=encrypted_account)
except ValueError as e:
    print("Ошибка (ожидаемо):", e)

# ================================================================================================
# УНИВЕРСАЛЬНОСТЬ В ДЕЙСТВИИ
# ================================================================================================


def example_usage():
    """Пример полного цикла использования"""

    # 1. Создаем разные типы данных для шифрования
    data_sets = [
        "Простая строка",
        {"login": "user", "password": "pass123"},
        ["item1", "item2", "item3"],
        42,  # Даже числа!
        # The line `None,  # И даже None!` is demonstrating that the `crypto_vault` function can
        # handle encrypting and decrypting `None` values as well. It is showing that the function is
        # versatile and can work with various types of data, including `None` values.
        # The line `None,  # И даже None!` is adding `None` to the `data_sets` list for encryption and
        # decryption in the `example_usage` function. In Python, `None` is a special constant that
        # represents the absence of a value or a null value. By including `None` in the list of data
        # sets, the code demonstrates that the `crypto_vault` function can handle encrypting and
        # decrypting various data types, including `None`.
        # None,  # И даже None!
    ]

    master_pass = "MyMasterPassword!"

    for i, data in enumerate(data_sets):
        print(f"\n--- Набор данных {i+1} ---")
        print(f"Исходные: {data}")

        print("Шифруем")
        encrypted = crypto_vault(master_pass, data)
        print('enc: ', encrypted)

        print("Дешифруем")
        decrypted = crypto_vault(master_pass, encrypted_package=encrypted)
        print('enc: ', decrypted)

        print(f"Результат: {decrypted}")
        print(f"Совпадение: {data == decrypted}")


# ================================================================================================
# Запускаем пример
# ================================================================================================
example_usage()
