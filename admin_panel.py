#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Административная панель для просмотра обращений
Запускается отдельно от основного бота
"""

import json
import os
from datetime import datetime
from typing import List, Dict
from database import Database

class AdminPanel:
    def __init__(self):
        self.db = Database()
    
    def show_statistics(self):
        """Показывает статистику обращений"""
        complaints = self.db.get_all_complaints()
        users = self.db.data["users"]
        
        print("=" * 50)
        print("📊 СТАТИСТИКА ОБРАЩЕНИЙ")
        print("=" * 50)
        print(f"Всего пользователей: {len(users)}")
        print(f"Всего обращений: {len(complaints)}")
        
        # Статистика по языкам
        ru_complaints = [c for c in complaints if c["language"] == "ru"]
        uz_complaints = [c for c in complaints if c["language"] == "uz"]
        
        print(f"Обращений на русском: {len(ru_complaints)}")
        print(f"Обращений на узбекском: {len(uz_complaints)}")
        
        # Статистика по статусам
        new_complaints = [c for c in complaints if c["status"] == "new"]
        print(f"Новых обращений: {len(new_complaints)}")
        
        print("=" * 50)
    
    def show_recent_complaints(self, limit: int = 10):
        """Показывает последние обращения"""
        complaints = self.db.get_all_complaints()
        recent = sorted(complaints, key=lambda x: x["created_at"], reverse=True)[:limit]
        
        print(f"\n📝 ПОСЛЕДНИЕ {len(recent)} ОБРАЩЕНИЙ")
        print("=" * 50)
        
        for i, complaint in enumerate(recent, 1):
            created = datetime.fromisoformat(complaint["created_at"])
            contact = complaint.get("contact", {})
            
            print(f"{i}. ID: {complaint['id']}")
            print(f"   Дата: {created.strftime('%d.%m.%Y %H:%M')}")
            print(f"   Язык: {'🇷🇺 Русский' if complaint['language'] == 'ru' else '🇺🇿 O\'zbekcha'}")
            print(f"   Статус: {complaint['status']}")
            print(f"   Контакт: {contact.get('first_name', '')} {contact.get('last_name', '')}")
            print(f"   Телефон: {contact.get('phone_number', 'Не указан')}")
            print(f"   Текст: {complaint['text'][:100]}{'...' if len(complaint['text']) > 100 else ''}")
            print("-" * 30)
    
    def show_complaint_details(self, complaint_id: int):
        """Показывает детали конкретного обращения"""
        complaints = self.db.get_all_complaints()
        complaint = next((c for c in complaints if c["id"] == complaint_id), None)
        
        if not complaint:
            print(f"❌ Обращение с ID {complaint_id} не найдено")
            return
        
        contact = complaint.get("contact", {})
        created = datetime.fromisoformat(complaint["created_at"])
        
        print(f"\n📋 ДЕТАЛИ ОБРАЩЕНИЯ #{complaint_id}")
        print("=" * 50)
        print(f"Дата создания: {created.strftime('%d.%m.%Y %H:%M:%S')}")
        print(f"Язык: {'🇷🇺 Русский' if complaint['language'] == 'ru' else '🇺🇿 O\'zbekcha'}")
        print(f"Статус: {complaint['status']}")
        print(f"ID пользователя: {complaint['user_id']}")
        print("\n👤 КОНТАКТНАЯ ИНФОРМАЦИЯ:")
        print(f"Имя: {contact.get('first_name', 'Не указано')}")
        print(f"Фамилия: {contact.get('last_name', 'Не указано')}")
        print(f"Телефон: {contact.get('phone_number', 'Не указан')}")
        print(f"Telegram ID: {contact.get('user_id', 'Не указан')}")
        print("\n📝 ТЕКСТ ОБРАЩЕНИЯ:")
        print("-" * 30)
        print(complaint['text'])
        print("-" * 30)
    
    def update_complaint_status(self, complaint_id: int, new_status: str):
        """Обновляет статус обращения"""
        complaints = self.db.get_all_complaints()
        complaint = next((c for c in complaints if c["id"] == complaint_id), None)
        
        if not complaint:
            print(f"❌ Обращение с ID {complaint_id} не найдено")
            return
        
        # Обновляем статус
        for c in self.db.data["complaints"]:
            if c["id"] == complaint_id:
                c["status"] = new_status
                c["updated_at"] = datetime.now().isoformat()
                break
        
        self.db._save_data()
        print(f"✅ Статус обращения #{complaint_id} обновлен на '{new_status}'")
    
    def export_complaints(self, filename: str = "complaints_export.json"):
        """Экспортирует все обращения в JSON файл"""
        data = {
            "export_date": datetime.now().isoformat(),
            "total_complaints": len(self.db.data["complaints"]),
            "total_users": len(self.db.data["users"]),
            "complaints": self.db.data["complaints"],
            "users": self.db.data["users"]
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ Данные экспортированы в файл {filename}")
    
    def search_complaints(self, query: str):
        """Поиск обращений по тексту"""
        complaints = self.db.get_all_complaints()
        results = []
        
        query_lower = query.lower()
        for complaint in complaints:
            if query_lower in complaint["text"].lower():
                results.append(complaint)
        
        print(f"\n🔍 РЕЗУЛЬТАТЫ ПОИСКА: '{query}'")
        print(f"Найдено обращений: {len(results)}")
        print("=" * 50)
        
        for i, complaint in enumerate(results, 1):
            created = datetime.fromisoformat(complaint["created_at"])
            print(f"{i}. ID: {complaint['id']} | {created.strftime('%d.%m.%Y')}")
            print(f"   {complaint['text'][:80]}...")
            print("-" * 30)

def main():
    """Основная функция административной панели"""
    admin = AdminPanel()
    
    while True:
        print("\n" + "=" * 50)
        print("🔧 АДМИНИСТРАТИВНАЯ ПАНЕЛЬ")
        print("=" * 50)
        print("1. 📊 Показать статистику")
        print("2. 📝 Последние обращения")
        print("3. 🔍 Поиск обращений")
        print("4. 📋 Детали обращения")
        print("5. ✏️  Обновить статус")
        print("6. 📤 Экспорт данных")
        print("0. 🚪 Выход")
        print("=" * 50)
        
        choice = input("Выберите действие: ").strip()
        
        if choice == "1":
            admin.show_statistics()
        
        elif choice == "2":
            try:
                limit = int(input("Количество обращений (по умолчанию 10): ") or "10")
                admin.show_recent_complaints(limit)
            except ValueError:
                admin.show_recent_complaints()
        
        elif choice == "3":
            query = input("Введите текст для поиска: ").strip()
            if query:
                admin.search_complaints(query)
            else:
                print("❌ Введите текст для поиска")
        
        elif choice == "4":
            try:
                complaint_id = int(input("Введите ID обращения: "))
                admin.show_complaint_details(complaint_id)
            except ValueError:
                print("❌ Введите корректный ID")
        
        elif choice == "5":
            try:
                complaint_id = int(input("Введите ID обращения: "))
                print("Доступные статусы: new, in_progress, completed, rejected")
                new_status = input("Новый статус: ").strip()
                if new_status:
                    admin.update_complaint_status(complaint_id, new_status)
                else:
                    print("❌ Введите статус")
            except ValueError:
                print("❌ Введите корректный ID")
        
        elif choice == "6":
            filename = input("Имя файла (по умолчанию complaints_export.json): ").strip()
            if not filename:
                filename = "complaints_export.json"
            admin.export_complaints(filename)
        
        elif choice == "0":
            print("👋 До свидания!")
            break
        
        else:
            print("❌ Неверный выбор")

if __name__ == "__main__":
    main() 