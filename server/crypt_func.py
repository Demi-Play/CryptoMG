import os
import json
import base64
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag
from typing import Union, Any

def crypto_vault(
    master_password: str,
    data: Any = None,
    encrypted_package: Union[str, dict] = None,
    return_json: bool = False
) -> Union[str, dict, Any]:
    """
    Универсальная функция для шифрования и дешифрования данных.
    
    Параметры:
    ----------
    master_password : str
        Главный пароль для шифрования/дешифрования
    data : Any, optional
        Данные для шифрования (любой тип, который можно сериализовать в JSON)
    encrypted_package : str или dict, optional
        Зашифрованный пакет для дешифрования (строка JSON или словарь)
    return_json : bool, default False
        Если True, возвращает строку JSON вместо словаря
    
    Возвращает:
    -----------
    - При шифровании: зашифрованный пакет (dict или str)
    - При дешифровании: исходные данные (исходный тип)
    
    Примеры использования:
    ----------------------
    # Шифрование
    encrypted = crypto_vault("my_password", "секретный текст")
    encrypted = crypto_vault("my_password", {"login": "user", "password": "pass"})
    
    # Дешифрование  
    decrypted = crypto_vault("my_password", encrypted_package=encrypted)
    
    # Сохранение в файл
    with open("vault.dat", "w") as f:
        json.dump(crypto_vault("pass", my_data), f)
    
    # Загрузка из файла
    with open("vault.dat", "r") as f:
        decrypted = crypto_vault("pass", encrypted_package=json.load(f))
    """
    
    # Константы
    KDF_ITERATIONS = 100000
    
    def _derive_key(password: str, salt: bytes) -> bytes:
        """Создает ключ из пароля используя PBKDF2"""
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=KDF_ITERATIONS,
        )
        return kdf.derive(password.encode('utf-8'))
    
    def _encrypt_data(password: str, plaintext_data: Any) -> dict:
        """Шифрует данные"""
        # Сериализуем данные в JSON если это не строка
        if not isinstance(plaintext_data, str):
            plaintext_str = json.dumps(plaintext_data, ensure_ascii=False)
        else:
            plaintext_str = plaintext_data
        
        # Генерируем соль и создаем мастер-ключ
        salt = os.urandom(32)
        master_key = _derive_key(password, salt)
        
        # Генерируем ключ данных и IV
        data_key = os.urandom(32)
        iv = os.urandom(12)
        
        # Шифруем данные
        aesgcm = AESGCM(data_key)
        ciphertext = aesgcm.encrypt(iv, plaintext_str.encode('utf-8'), None)
        encrypted_data = ciphertext[:-16]
        auth_tag = ciphertext[-16:]
        
        # Шифруем ключ данных
        key_iv = os.urandom(12)
        key_aesgcm = AESGCM(master_key)
        encrypted_data_key = key_aesgcm.encrypt(key_iv, data_key, None)
        encrypted_key_data = encrypted_data_key[:-16]
        key_auth_tag = encrypted_data_key[-16:]
        
        return {
            'version': '1.0',
            'salt': base64.b64encode(salt).decode('utf-8'),
            'encrypted_data_key': base64.b64encode(encrypted_key_data).decode('utf-8'),
            'key_iv': base64.b64encode(key_iv).decode('utf-8'),
            'key_auth_tag': base64.b64encode(key_auth_tag).decode('utf-8'),
            'data_iv': base64.b64encode(iv).decode('utf-8'),
            'data_auth_tag': base64.b64encode(auth_tag).decode('utf-8'),
            'encrypted_data': base64.b64encode(encrypted_data).decode('utf-8'),
            'kdf_iterations': KDF_ITERATIONS
        }
    
    def _decrypt_data(password: str, encrypted_package: dict) -> Any:
        """Расшифровывает данные"""
        try:
            # Декодируем компоненты
            salt = base64.b64decode(encrypted_package['salt'])
            encrypted_data_key = base64.b64decode(encrypted_package['encrypted_data_key'])
            key_iv = base64.b64decode(encrypted_package['key_iv'])
            key_auth_tag = base64.b64decode(encrypted_package['key_auth_tag'])
            data_iv = base64.b64decode(encrypted_package['data_iv'])
            data_auth_tag = base64.b64decode(encrypted_package['data_auth_tag'])
            encrypted_data = base64.b64decode(encrypted_package['encrypted_data'])
            
            # Восстанавливаем мастер-ключ и ключ данных
            master_key = _derive_key(password, salt)
            
            key_ciphertext = encrypted_data_key + key_auth_tag
            key_aesgcm = AESGCM(master_key)
            data_key = key_aesgcm.decrypt(key_iv, key_ciphertext, None)
            
            # Расшифровываем данные
            data_ciphertext = encrypted_data + data_auth_tag
            aesgcm = AESGCM(data_key)
            plaintext_bytes = aesgcm.decrypt(data_iv, data_ciphertext, None)
            plaintext_str = plaintext_bytes.decode('utf-8')
            
            # Пытаемся десериализовать JSON, если не получается - возвращаем строку
            try:
                return json.loads(plaintext_str)
            except json.JSONDecodeError:
                return plaintext_str
                
        except InvalidTag:
            raise ValueError("Неверный пароль или поврежденные данные")
        except Exception as e:
            raise ValueError(f"Ошибка расшифровки: {str(e)}")
    
    # Определяем режим работы
    if data is not None and encrypted_package is None:
        # Режим шифрования
        result = _encrypt_data(master_password, data)
        return json.dumps(result, ensure_ascii=False) if return_json else result
    
    elif encrypted_package is not None and data is None:
        # Режим дешифрования
        if isinstance(encrypted_package, str):
            # Если передана строка JSON, парсим её
            package_dict = json.loads(encrypted_package)
        else:
            # Если передан словарь, используем как есть
            package_dict = encrypted_package
        
        return _decrypt_data(master_password, package_dict)
    
    else:
        raise ValueError("Укажите либо data для шифрования, либо encrypted_package для дешифрования")

# Дополнительные утилиты для удобства
def save_to_vault(filename: str, master_password: str, data: Any):
    """Сохраняет данные в зашифрованный файл"""
    encrypted = crypto_vault(master_password, data)
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(encrypted, f, indent=2, ensure_ascii=False)

def load_from_vault(filename: str, master_password: str) -> Any:
    """Загружает данные из зашифрованного файла"""
    with open(filename, 'r', encoding='utf-8') as f:
        encrypted_package = json.load(f)
    return crypto_vault(master_password, encrypted_package=encrypted_package)