from crypt_func import crypto_vault, save_to_vault, load_from_vault
import os


# =============================
# Шифрование данных
# =============================

# master_password = str(input("Введите мастер-пароль: "))
# login = str(input("Введите логин: "))
# password = str(input("Введите пароль: "))
# adress = str(input("Введите адрес ресурса: "))
# data = {"login": login, "password": password, "adress": adress}
# print(data)


# crypted_data = crypto_vault(master_password, data)

# print("Создание учетной записи...")
# os.system("cls")
# print("Создание учетной записи. .")
# os.system("cls")
# print("Создание учетной записи ..")
# os.system("cls")
# print("Создание учетной записи  .")
# os.system("cls")
# print("Учетная запись создана успешно")

# print(crypted_data)

# print("Сохранение в файл")
# save_to_vault("my_vault.cpm", master_password, crypted_data)
# print("Сохранено в файл")

# =============================
# Дешифрование данных
# =============================

os.system("cls")

print("Загрузка из файла")
check_master_pass = str(input("Введите мастер-пароль для доступа к данным: "))
loaded_data = load_from_vault("my_vault.cpm", check_master_pass)
print("Загружено из файла по введенному ключу:", loaded_data)


print("Расшифровано по введенному ключу:", crypto_vault(check_master_pass, encrypted_package=loaded_data))
