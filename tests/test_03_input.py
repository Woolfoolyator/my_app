import pytest
from PyQt5.QtWidgets import QMessageBox
from input_tab import InputTab
import database


def test_save_writes_record(monkeypatch):
    monkeypatch.setattr(QMessageBox, 'information', lambda *a, **kw: None)

    tab = InputTab()
    tab.culture.setCurrentText('Картофель')
    tab.year.setText('2025')
    tab.area.setText('10')
    tab.yield_.setText('200')
    tab.costs.setText('1860')
    tab.save()

    records = database.session.query(database.Record).all()
    assert len(records) == 1
    r = records[0]
    assert r.culture == 'Картофель'
    assert r.year == 2025
    assert r.area == 10
    assert r.yield_ == 200
    assert r.waste == 7
    assert r.costs == 1860
    assert r.unit_cost == pytest.approx(1000.0)


def test_waste_taken_from_reference():
    tab = InputTab()
    tab.culture.setCurrentText('Овощи открытого грунта')
    assert tab.waste.text() == '10'
    tab.culture.setCurrentText('Картофель')
    assert tab.waste.text() == '7'
    tab.culture.setCurrentText('Овощи закрытого грунта')
    assert tab.waste.text() == '5'
