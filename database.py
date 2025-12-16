import json
import os
from datetime import datetime
from typing import Dict, List, Optional

class Database:
    def __init__(self, db_file: str = "database.json"):
        self.db_file = db_file
        self.data = self._load_data()
    
    def _load_data(self) -> Dict:
        """Загружает данные из файла базы данных"""
        if os.path.exists(self.db_file):
            try:
                with open(self.db_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                return {"users": {}, "complaints": []}
        return {"users": {}, "complaints": []}
    
    def _save_data(self):
        """Сохраняет данные в файл базы данных"""
        with open(self.db_file, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
    
    def set_user_language(self, user_id: int, language: str):
        """Устанавливает язык пользователя"""
        if str(user_id) not in self.data["users"]:
            self.data["users"][str(user_id)] = {}
        self.data["users"][str(user_id)]["language"] = language
        self.data["users"][str(user_id)]["created_at"] = datetime.now().isoformat()
        self._save_data()
    
    def get_user_language(self, user_id: int) -> Optional[str]:
        """Получает язык пользователя"""
        return self.data["users"].get(str(user_id), {}).get("language")
    
    def set_user_contact(self, user_id: int, contact_data: Dict):
        """Сохраняет контакт пользователя"""
        if str(user_id) not in self.data["users"]:
            self.data["users"][str(user_id)] = {}
        self.data["users"][str(user_id)]["contact"] = contact_data
        self.data["users"][str(user_id)]["contact_updated_at"] = datetime.now().isoformat()
        self._save_data()
    
    def get_user_contact(self, user_id: int) -> Optional[Dict]:
        """Получает контакт пользователя"""
        return self.data["users"].get(str(user_id), {}).get("contact")
    
    def add_complaint(self, user_id: int, complaint_text: str, language: str):
        """Добавляет новое обращение"""
        complaint = {
            "id": len(self.data["complaints"]) + 1,
            "user_id": user_id,
            "text": complaint_text,
            "language": language,
            "status": "new",
            "created_at": datetime.now().isoformat(),
            "contact": self.get_user_contact(user_id)
        }
        self.data["complaints"].append(complaint)
        self._save_data()
        return complaint["id"]
    
    def get_user_complaints(self, user_id: int) -> List[Dict]:
        """Получает все обращения пользователя"""
        return [c for c in self.data["complaints"] if c["user_id"] == user_id]
    
    def get_all_complaints(self) -> List[Dict]:
        """Получает все обращения"""
        return self.data["complaints"] 