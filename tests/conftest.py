import os
import pytest

# Qt без реального окна (тесты можно запускать без экрана)
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

from PyQt5.QtWidgets import QApplication


@pytest.fixture(scope='session', autouse=True)
def qapp():
    """Один QApplication на все тесты."""
    return QApplication.instance() or QApplication([])


@pytest.fixture(autouse=True)
def clean_db(monkeypatch):
    """Свежая БД в памяти для каждого теста (файл harvest.db не трогаем)."""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    import database, input_tab, chart_tab

    engine = create_engine('sqlite:///:memory:')
    database.Base.metadata.create_all(engine)
    sess = sessionmaker(bind=engine)()

    # input_tab и chart_tab делают `from database import session`, поэтому подменяем во всех модулях
    for mod in (database, input_tab, chart_tab):
        monkeypatch.setattr(mod, 'session', sess)

    yield sess
    sess.close()
