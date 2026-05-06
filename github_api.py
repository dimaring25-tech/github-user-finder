import requests
import json
from typing import Optional, Dict, List


class GitHubAPI:
    """Класс для работы с GitHub API"""
    
    BASE_URL = "https://api.github.com"
    
    def __init__(self, token: Optional[str] = None):
        """
        Инициализация API клиента
        
        Args:
            token: GitHub токен для авторизации (опционально)
        """
        self.headers = {
            "Accept": "application/vnd.github.v3+json"
        }
        if token:
            self.headers["Authorization"] = f"token {token}"
    
    def search_user(self, username: str) -> Optional[Dict]:
        """
        Поиск пользователя GitHub
        
        Args:
            username: Имя пользователя для поиска
            
        Returns:
            Словарь с информацией о пользователе или None, если не найден
        """
        try:
            url = f"{self.BASE_URL}/users/{username}"
            response = requests.get(url, headers=self.headers)
            
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 404:
                return None
            else:
                print(f"Ошибка API: {response.status_code}")
                return None
                
        except requests.RequestException as e:
            print(f"Ошибка подключения: {e}")
            return None
    
    def search_users(self, query: str, page: int = 1, per_page: int = 10) -> List[Dict]:
        """
        Поиск пользователей по запросу
        
        Args:
            query: Поисковый запрос
            page: Номер страницы
            per_page: Количество результатов на странице
            
        Returns:
            Список пользователей
        """
        try:
            url = f"{self.BASE_URL}/search/users"
            params = {
                "q": query,
                "page": page,
                "per_page": per_page
            }
            response = requests.get(url, headers=self.headers, params=params)
            
            if response.status_code == 200:
                data = response.json()
                return data.get("items", [])
            else:
                print(f"Ошибка API: {response.status_code}")
                return []
                
        except requests.RequestException as e:
            print(f"Ошибка подключения: {e}")
            return []
    
    def get_user_repos(self, username: str) -> List[Dict]:
        """
        Получение списка репозиториев пользователя
        
        Args:
            username: Имя пользователя
            
        Returns:
            Список репозиториев
        """
        try:
            url = f"{self.BASE_URL}/users/{username}/repos"
            response = requests.get(url, headers=self.headers)
            
            if response.status_code == 200:
                return response.json()
            else:
                return []
                
        except requests.RequestException as e:
            print(f"Ошибка подключения: {e}")
            return []