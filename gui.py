import tkinter as tk
from tkinter import ttk, messagebox
import webbrowser
from typing import Optional
from github_api import GitHubAPI
from favorites import Favorites


class GitHubUserFinder:
    """Главный класс GUI приложения"""
    
    def __init__(self):
        """Инициализация приложения"""
        self.root = tk.Tk()
        self.root.title("GitHub User Finder")
        self.root.geometry("800x600")
        self.root.minsize(600, 400)
        
        # Инициализация API и избранного
        self.api = GitHubAPI()
        self.favorites_manager = Favorites()
        
        # Настройка стилей
        self._setup_styles()
        
        # Создание интерфейса
        self._create_widgets()
        
        # Загрузка избранных при старте
        self._load_favorites()
    
    def _setup_styles(self):
        """Настройка стилей приложения"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Настройка цветов
        self.bg_color = "#f0f0f0"
        self.fg_color = "#333333"
        self.accent_color = "#0366d6"
        
        self.root.configure(bg=self.bg_color)
        
        # Стиль для кнопок
        style.configure('Accent.TButton',
                       background=self.accent_color,
                       foreground='white',
                       padding=5)
    
    def _create_widgets(self):
        """Создание элементов интерфейса"""
        # Главный контейнер
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Поисковая панель
        search_frame = ttk.LabelFrame(main_frame, text="Поиск пользователей", padding="10")
        search_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(search_frame, text="Имя пользователя:").grid(row=0, column=0, sticky=tk.W)
        
        self.search_entry = ttk.Entry(search_frame, width=40)
        self.search_entry.grid(row=0, column=1, padx=(5, 5))
        self.search_entry.bind('<Return>', lambda e: self._search())
        
        self.search_btn = ttk.Button(search_frame, text="Поиск", 
                                     command=self._search, style='Accent.TButton')
        self.search_btn.grid(row=0, column=2, padx=2)
        
        self.add_fav_btn = ttk.Button(search_frame, text="★ В избранное",
                                      command=self._add_to_favorites, state='disabled')
        self.add_fav_btn.grid(row=0, column=3, padx=2)
        
        # Панель с результатами
        results_frame = ttk.LabelFrame(main_frame, text="Результаты поиска", padding="10")
        results_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))
        
        # Дерево для отображения результатов
        self.tree = ttk.Treeview(results_frame, columns=('name', 'repos'), 
                                show='headings', height=10)
        self.tree.heading('name', text='Пользователь')
        self.tree.heading('repos', text='Репозитории')
        self.tree.column('name', width=200)
        self.tree.column('repos', width=100)
        
        # Полоса прокрутки
        scrollbar = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Привязка событий
        self.tree.bind('<Double-1>', self._on_user_double_click)
        self.tree.bind('<<TreeviewSelect>>', self._on_user_select)
        
        # Детальная информация
        detail_frame = ttk.LabelFrame(main_frame, text="Информация", padding="10")
        detail_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.detail_text = tk.Text(detail_frame, width=35, height=15, wrap=tk.WORD)
        self.detail_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        detail_scrollbar = ttk.Scrollbar(detail_frame, orient=tk.VERTICAL, 
                                        command=self.detail_text.yview)
        self.detail_text.configure(yscrollcommand=detail_scrollbar.set)
        detail_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Кнопка открытия профиля
        self.open_profile_btn = ttk.Button(detail_frame, text="Открыть профиль в браузере",
                                          command=self._open_profile, state='disabled')
        self.open_profile_btn.grid(row=1, column=0, pady=5)
        
        # Панель избранных
        fav_frame = ttk.LabelFrame(main_frame, text="Избранные пользователи", padding="10")
        fav_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self.fav_tree = ttk.Treeview(fav_frame, columns=('name',), 
                                     show='headings', height=5)
        self.fav_tree.heading('name', text='Пользователь')
        self.fav_tree.column('name', width=300)
        
        fav_scrollbar = ttk.Scrollbar(fav_frame, orient=tk.VERTICAL, 
                                     command=self.fav_tree.yview)
        self.fav_tree.configure(yscrollcommand=fav_scrollbar.set)
        
        self.fav_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        fav_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Кнопки для избранного
        fav_btn_frame = ttk.Frame(fav_frame)
        fav_btn_frame.grid(row=1, column=0, pady=5)
        
        self.remove_fav_btn = ttk.Button(fav_btn_frame, text="Удалить из избранного",
                                        command=self._remove_from_favorites, state='disabled')
        self.remove_fav_btn.pack(side=tk.LEFT, padx=2)
        
        self.show_fav_btn = ttk.Button(fav_btn_frame, text="Показать информацию",
                                      command=self._show_favorite_info, state='disabled')
        self.show_fav_btn.pack(side=tk.LEFT, padx=2)
        
        # Настройка расширения
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=3)
        main_frame.columnconfigure(1, weight=2)
        main_frame.rowconfigure(1, weight=1)
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(0, weight=1)
        detail_frame.columnconfigure(0, weight=1)
        detail_frame.rowconfigure(0, weight=1)
        fav_frame.columnconfigure(0, weight=1)
        fav_frame.rowconfigure(0, weight=1)
        
        # Текущий выбранный пользователь
        self.current_user = None
        self.current_user_data = None
    
    def _search(self):
        """Поиск пользователя"""
        username = self.search_entry.get().strip()
        
        # Проверка на пустой ввод
        if not username:
            messagebox.showwarning("Предупреждение", "Поле поиска не должно быть пустым!")
            return
        
        # Очистка предыдущих результатов
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Очистка детальной информации
        self.detail_text.delete(1.0, tk.END)
        
        # Поиск пользователя
        user_data = self.api.search_user(username)
        
        if user_data:
            self.current_user_data = user_data
            self.current_user = user_data.get("login")
            
            # Отображение в таблице
            self.tree.insert('', 'end', values=(
                user_data.get("login", "N/A"),
                user_data.get("public_repos", 0)
            ))
            
            # Отображение детальной информации
            self._show_user_details(user_data)
            
            # Обновление кнопок
            self._update_buttons()
        else:
            messagebox.showinfo("Информация", f"Пользователь '{username}' не найден")
    
    def _show_user_details(self, user_data):
        """Отображение детальной информации о пользователе"""
        self.detail_text.delete(1.0, tk.END)
        
        details = f"""Логин: {user_data.get('login', 'N/A')}
Имя: {user_data.get('name', 'N/A')}
Компания: {user_data.get('company', 'N/A')}
Блог: {user_data.get('blog', 'N/A')}
Локация: {user_data.get('location', 'N/A')}
Email: {user_data.get('email', 'N/A')}
Биография: {user_data.get('bio', 'N/A')}
Публичные репозитории: {user_data.get('public_repos', 0)}
Подписчики: {user_data.get('followers', 0)}
Подписки: {user_data.get('following', 0)}
Создан: {user_data.get('created_at', 'N/A')}
"""
        
        self.detail_text.insert(1.0, details)
    
    def _on_user_select(self, event):
        """Обработчик выбора пользователя в таблице результатов"""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            username = item['values'][0]
            self.current_user = username
            
            # Загружаем детальную информацию
            user_data = self.api.search_user(username)
            if user_data:
                self.current_user_data = user_data
                self._show_user_details(user_data)
            
            self._update_buttons()
    
    def _on_user_double_click(self, event):
        """Обработчик двойного клика по пользователю"""
        if self.current_user:
            self._open_profile()
    
    def _open_profile(self):
        """Открытие профиля пользователя в браузере"""
        if self.current_user_data:
            html_url = self.current_user_data.get("html_url")
            if html_url:
                webbrowser.open(html_url)
    
    def _add_to_favorites(self):
        """Добавление пользователя в избранное"""
        if self.current_user_data:
            if self.favorites_manager.add(self.current_user_data):
                messagebox.showinfo("Успех", 
                                  f"Пользователь {self.current_user} добавлен в избранное")
                self._load_favorites()
                self._update_buttons()
            else:
                messagebox.showinfo("Информация", 
                                  f"Пользователь {self.current_user} уже в избранном")
    
    def _remove_from_favorites(self):
        """Удаление пользователя из избранного"""
        selection = self.fav_tree.selection()
        if selection:
            item = self.fav_tree.item(selection[0])
            username = item['values'][0]
            
            if messagebox.askyesno("Подтверждение", 
                                  f"Удалить пользователя {username} из избранного?"):
                if self.favorites_manager.remove(username):
                    self._load_favorites()
                    self._update_buttons()
    
    def _show_favorite_info(self):
        """Показать информацию о избранном пользователе"""
        selection = self.fav_tree.selection()
        if selection:
            item = self.fav_tree.item(selection[0])
            username = item['values'][0]
            
            # Поиск в избранных
            user_data = None
            for fav in self.favorites_manager.get_all():
                if fav.get("login") == username:
                    user_data = fav
                    break
            
            if user_data:
                self.current_user_data = user_data
                self.current_user = username
                self._show_user_details(user_data)
                self._update_buttons()
    
    def _load_favorites(self):
        """Загрузка избранных пользователей в таблицу"""
        # Очистка таблицы
        for item in self.fav_tree.get_children():
            self.fav_tree.delete(item)
        
        # Загрузка избранных
        for user in self.favorites_manager.get_all():
            self.fav_tree.insert('', 'end', values=(user.get("login", "N/A"),))
    
    def _update_buttons(self):
        """Обновление состояния кнопок"""
        # Кнопка открытия профиля
        if self.current_user_data and self.current_user_data.get("html_url"):
            self.open_profile_btn['state'] = 'normal'
        else:
            self.open_profile_btn['state'] = 'disabled'
        
        # Кнопка добавления в избранное
        if self.current_user:
            self.add_fav_btn['state'] = 'normal'
            
            # Изменение текста кнопки если уже в избранном
            if self.favorites_manager.is_favorite(self.current_user):
                self.add_fav_btn['text'] = "✓ В избранном"
            else:
                self.add_fav_btn['text'] = "★ В избранное"
        else:
            self.add_fav_btn['state'] = 'disabled'
        
        # Кнопки избранного
        if self.fav_tree.selection():
            self.remove_fav_btn['state'] = 'normal'
            self.show_fav_btn['state'] = 'normal'
        else:
            self.remove_fav_btn['state'] = 'disabled'
            self.show_fav_btn['state'] = 'disabled'
    
    def run(self):
        """Запуск приложения"""
        # Привязка событий для избранного
        self.fav_tree.bind('<<TreeviewSelect>>', lambda e: self._update_buttons())
        self.fav_tree.bind('<Double-1>', lambda e: self._show_favorite_info())
        
        self.root.mainloop()


def main():
    """Точка входа"""
    app = GitHubUserFinder()
    app.run()