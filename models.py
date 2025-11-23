from sqlalchemy import Column, Integer, String, DateTime, Numeric, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()  # Базовый класс для всех моделей


class Publisher(Base):
    __tablename__ = 'publisher'
    id = Column(Integer, primary_key=True, autoincrement=True)  # Уникальный идентификатор издателя
    name = Column(String(100), nullable=False, unique=True)  # Имя издателя (уникальное)

    books = relationship("Book", back_populates="publisher")  # Связь: один издатель → много книг


class Book(Base):
    __tablename__ = 'book'
    id = Column(Integer, primary_key=True, autoincrement=True)  # Уникальный идентификатор книги
    title = Column(String(200), nullable=False)  # Название книги
    publisher_id = Column(Integer, ForeignKey('publisher.id'), nullable=False)  # Связь с издателем

    publisher = relationship("Publisher", back_populates="books")  # Связь: книга → издатель
    stocks = relationship("Stock", back_populates="book")  # Связь: книга → складские записи


class Shop(Base):
    __tablename__ = 'shop'
    id = Column(Integer, primary_key=True, autoincrement=True)  # Уникальный идентификатор магазина
    name = Column(String(100), nullable=False, unique=True)  # Название магазина

    stocks = relationship("Stock", back_populates="shop")  # Связь: магазин → складские записи


class Stock(Base):
    __tablename__ = 'stock'
    id = Column(Integer, primary_key=True, autoincrement=True)  # Уникальный идентификатор складской записи
    book_id = Column(Integer, ForeignKey('book.id'), nullable=False)  # Связь с книгой
    shop_id = Column(Integer, ForeignKey('shop.id'), nullable=False)  # Связь с магазином
    count = Column(Integer, default=0)  # Количество книг на складе (по умолчанию 0)

    book = relationship("Book", back_populates="stocks")  # Связь: склад → книга
    shop = relationship("Shop", back_populates="stocks")  # Связь: склад → магазин
    sales = relationship("Sale", back_populates="stock")  # Связь: склад → продажи


class Sale(Base):
    __tablename__ = 'sale'
    id = Column(Integer, primary_key=True, autoincrement=True)  # Уникальный идентификатор продажи
    stock_id = Column(Integer, ForeignKey('stock.id'), nullable=False)  # Связь со складской записью
    price = Column(Numeric(10, 2), nullable=False)  # Цена продажи (до 2 знаков после запятой)
    count = Column(Integer, nullable=False)  # Количество проданных экземпляров
    date_sale = Column(DateTime, nullable=False)  # Дата и время продажи

    stock = relationship("Stock", back_populates="sales")  # Связь: продажа → склад


def create_tables(engine):
    Base.metadata.create_all(engine)  # Создаёт все таблицы в БД, если они ещё не существуют