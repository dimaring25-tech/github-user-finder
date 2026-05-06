import json
import os
from typing import List, Dict
from datetime import datetime


class Favorites:
    """Класс для управления избранными пользователями"""
    
    def __init__(self, filename: str = "favorites.json"):
        """
        Инициализация менеджера избранного
        
        Args:
            filename: Имя файла для сохранения избранного
        """
        self.filename = filename
        self.favorites = self._load()
    
    def _load(self) -> List[Dict]:
        """
        Загрузка избранных пользователей из файла
        
        Returns:
            Список избранных пользователей
        """
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return []
        return []
    
    def _save(self) -> bool:
        """
        Сохранение избранных пользователей в файл
        
        Returns:
            True если сохранение успешно, иначе False
        """
        try:
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(self.favorites, f, ensure_ascii=False, indent=2)
            return True
        except IOError as e:
            print(f"Ошибка сохранения: {e}")
            return False
    
    def add(self, user_data: Dict) -> bool:
        """
        Добавление пользователя в избранное
        
        Args:
            user_data: Данные пользователя
            
        Returns:
            True если пользователь добавлен, False если уже существует
        """
        username = user_data.get("login")
        if not username:
            return False
        
        # Проверяем, нет ли уже такого пользователя
        if not self.is_favorite(username):
            user_data["added_date"] = datetime.now().isoformat()
            self.favorites.append(user_data)
            return self._save()
        return False
    
    def remove(self, username: str) -> bool:
        """
        Удаление пользователя из избранного
        
        Args:
            username: Имя пользователя
            
        Returns:
            True если пользователь удален, False если не найден
        """
        for i, user in enumerate(self.favorites):
            if user.get("login") == username:
                del self.favorites[i]
                return self._save()
        return False
    
    def is_favorite(self, username: str) -> bool:
        """
        Проверка, находится ли пользователь в избранном
        
        Args:
            username: Имя пользователя
            
        Returns:
            True если пользователь в избранном, иначе False
        """
        return any(user.get("login") == username for user in self.favorites)
    
    def get_all(self) -> List[Dict]:
        """
        Получение всех избранных пользователей
        
        Returns:
            Список избранных пользователей
        """
        return self.favorites