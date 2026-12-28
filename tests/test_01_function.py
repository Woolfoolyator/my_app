import pytest
from input_tab import InputTab


def test_unit_cost_formula():
    tab = InputTab()
    tab.culture.setCurrentText('Картофель')      # отходы 7 %
    tab.area.setText('10')
    tab.yield_.setText('200')
    tab.costs.setText('1860')
    # 1860 * 1000 / (200 * 10 * (1 - 0.07)) = 1000
    assert tab._unit_cost() == pytest.approx(1000.0)


def test_unit_cost_invalid_returns_none():
    tab = InputTab()
    tab.area.setText('0')                        # нулевая площадь — расчёт невозможен
    tab.yield_.setText('200')
    tab.costs.setText('1860')
    assert tab._unit_cost() is None
