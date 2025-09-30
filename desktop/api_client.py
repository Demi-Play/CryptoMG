import requests
import json
from typing import Optional, Dict, Any

class CryptoManagerAPI:
    def __init__(self, base_url: str = "http://localhost:8005"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def set_master_password(self, master_password: str) -> Dict[str, Any]:
        """Установка мастер-пароля"""
        try:
            response = self.session.post(
                f"{self.base_url}/setup/master-password",
                json={"master_password": master_password}
            )
            return response.json()
        except requests.exceptions.ConnectionError:
            return {"success": False, "error": "Не удалось подключиться к серверу"}
    
    def create_entry(self, title: str, data: dict, tags: str = "") -> Dict[str, Any]:
        """Создание новой записи"""
        try:
            response = self.session.post(
                f"{self.base_url}/entries/",
                json={"title": title, "data": data, "tags": tags}
            )
            return response.json()
        except requests.exceptions.ConnectionError:
            return {"success": False, "error": "Не удалось подключиться к серверу"}
    
    def get_all_entries(self) -> Dict[str, Any]:
        """Получение всех записей"""
        try:
            response = self.session.get(f"{self.base_url}/entries/")
            return response.json()
        except requests.exceptions.ConnectionError:
            return {"success": False, "error": "Не удалось подключиться к серверу"}
    
    def decrypt_entry(self, entry_id: int, master_password: str) -> Dict[str, Any]:
        """Расшифровка записи"""
        try:
            response = self.session.post(
                f"{self.base_url}/entries/{entry_id}/decrypt",
                json={"master_password": master_password}
            )
            return response.json()
        except requests.exceptions.ConnectionError:
            return {"success": False, "error": "Не удалось подключиться к серверу"}
    
    def update_entry(self, entry_id: int, title: str = None, data: dict = None, tags: str = None) -> Dict[str, Any]:
        """Обновление записи"""
        try:
            update_data = {}
            if title is not None:
                update_data["title"] = title
            if data is not None:
                update_data["data"] = data
            if tags is not None:
                update_data["tags"] = tags
                
            response = self.session.put(
                f"{self.base_url}/entries/{entry_id}",
                json=update_data
            )
            return response.json()
        except requests.exceptions.ConnectionError:
            return {"success": False, "error": "Не удалось подключиться к серверу"}
    
    def delete_entry(self, entry_id: int) -> Dict[str, Any]:
        """Удаление записи"""
        try:
            response = self.session.delete(f"{self.base_url}/entries/{entry_id}")
            if response.status_code == 200:
                return {"success": True, "message": "Запись удалена"}
            return response.json()
        except requests.exceptions.ConnectionError:
            return {"success": False, "error": "Не удалось подключиться к серверу"}
    
    def get_stats(self) -> Dict[str, Any]:
        """Получение статистики"""
        try:
            entries = self.get_all_entries()
            if isinstance(entries, list):
                total_entries = len(entries)
                tags = []
                for entry in entries:
                    if entry.get('tags'):
                        tags.extend([tag.strip() for tag in entry['tags'].split(',')])
                
                unique_tags = len(set(tags))
                
                return {
                    "success": True,
                    "stats": {
                        "total_entries": total_entries,
                        "unique_tags": unique_tags,
                        "recent_entries": min(5, total_entries)
                    }
                }
            return {"success": False, "error": "Не удалось получить данные"}
        except:
            return {"success": False, "error": "Ошибка расчета статистики"}