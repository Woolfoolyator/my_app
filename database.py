# Загрузка библиотек
from sqlalchemy import create_engine, Column, Integer, String, Float, inspect
# create_engine — подключение к БД; Column — колонка таблицы; Integer, String, Float — типы данных;
# inspect — позволяет посмотреть, какие таблицы и колонки уже есть в файле БД.
from sqlalchemy.orm import declarative_base, sessionmaker
# declarative_base — базовый класс для моделей (таблиц); sessionmaker — фабрика сессий (чтение/запись в БД).
import os, sys

Base = declarative_base()                        # базовый класс моделей


class Record(Base):                              # таблица записей: одна строка БД = один объект Record
    __tablename__ = 'records'                    # имя таблицы в базе данных
    id      = Column(Integer, primary_key=True)  # первичный ключ (автоинкремент)
    culture = Column(String)                     # культура
    year    = Column(Integer)                    # год
    area    = Column(Float)                      # площадь посева, га
    yield_  = Column(Float)                      # урожайность, ц/га (yield — слово Python, поэтому «_»)
    waste   = Column(Float)                      # процент отходов, %
    costs   = Column(Float)                      # производственные затраты, тыс. руб.
    unit_cost = Column(Float)                    # себестоимость 1 ц, руб.


def db_path():                                   # путь к harvest.db рядом с кодом (или с exe-файлом)
    base = os.path.dirname(sys.executable if getattr(sys, 'frozen', False)
                           else os.path.abspath(__file__))
    return os.path.join(base, 'harvest.db')


engine = create_engine(f'sqlite:///{db_path()}')  # подключение к SQLite

# Если в harvest.db осталась таблица records от другого варианта (другие колонки) — пересоздаём её,
# иначе запись в БД упадёт с ошибкой «no such column».
_insp = inspect(engine)
if _insp.has_table('records'):
    _cols = {c['name'] for c in _insp.get_columns('records')}
    if _cols != set(Record.__table__.columns.keys()):
        Record.__table__.drop(engine)
Base.metadata.create_all(engine)                 # создать таблицу records, если её нет
session = sessionmaker(bind=engine)()            # общая сессия для обеих вкладок

# Справочник: культура -> процент отходов, %
WASTE = {
    'Овощи открытого грунта': 10,
    'Картофель': 7,
    'Овощи закрытого грунта': 5,
}
CULTURES = list(WASTE.keys())                    # список культур для выпадающих списков
PLAN_COST = 1200                                 # плановая себестоимость 1 ц, руб.
