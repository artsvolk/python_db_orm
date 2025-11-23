# main.py

import os  # Работа с файловой системой
import json  # Чтение JSON-файла
import sqlalchemy  # Импорт библиотеки для работы с БД
from sqlalchemy.orm import sessionmaker  # Создание сессии для работы с ORM
from models import create_tables, Publisher, Shop, Book, Stock, Sale  # Импорт моделей и функции создания таблиц

DSN = 'sqlite:///bookstore.db'  # Строка подключения к SQLite (файл bookstore.db в папке проекта)
engine = sqlalchemy.create_engine(DSN, echo=False)  # Создание движка подключения (без вывода SQL-запросов)

create_tables(engine)  # Создание всех таблиц в базе данных

Session = sessionmaker(bind=engine)  # Настройка фабрики сессий
session = Session()  # Открытие сессии

# Проверяем, есть ли уже данные в таблице Publisher
publisher_count = session.query(Publisher).count()

if publisher_count == 0:  # Если данных нет — загружаем тестовые
    fixtures_path = os.path.join('fixtures', 'tests_data.json')  # Путь к файлу с тестовыми данными
    with open(fixtures_path, 'r', encoding='utf-8') as fd:  # Открываем файл
        data = json.load(fd)  # Загружаем JSON

    for record in data:  # Проходим по всем записям
        model_class = {
            'publisher': Publisher,
            'shop': Shop,
            'book': Book,
            'stock': Stock,
            'sale': Sale,
        }[record.get('model')]  # Определяем класс модели по имени

        obj = model_class(id=record.get('pk'), **record.get('fields'))  # Создаём объект
        session.add(obj)  # Добавляем в сессию

    session.commit()  # Сохраняем изменения в БД

# Запрос у пользователя имени или ID издателя
publisher_input = input("Введите имя или ID издателя: ")

try:
    publisher_id = int(publisher_input)  # Пробуем преобразовать в число (ID)
    publisher_filter = Publisher.id == publisher_id
except ValueError:
    publisher_filter = Publisher.name == publisher_input  # Иначе — фильтр по имени

# Выполняем запрос: соединяем все таблицы и выбираем нужные поля
query = session.query(Book.title, Shop.name, Sale.price, Sale.date_sale) \
    .join(Publisher, Publisher.id == Book.publisher_id) \
    .join(Stock, Stock.book_id == Book.id) \
    .join(Shop, Shop.id == Stock.shop_id) \
    .join(Sale, Sale.stock_id == Stock.id) \
    .filter(publisher_filter)

results = query.all()  # Получаем результаты

# Форматированный вывод
if results:
    for title, shop_name, price, date_sale in results:
        print(f"{title:<20} | {shop_name:<15} | {price:<7} | {date_sale.strftime('%d-%m-%Y')}")
else:
    print("Ничего не найдено для указанного издателя.")

session.close()  # Закрываем сессию