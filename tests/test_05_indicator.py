from input_tab import InputTab


def test_fill_indicator():
    tab = InputTab()
    assert tab.fill.value() == 0                 # пустая форма
    tab.year.setText('2025')
    assert tab.fill.value() == 25
    tab.area.setText('10')
    assert tab.fill.value() == 50
    tab.yield_.setText('200')
    tab.costs.setText('1860')
    assert tab.fill.value() == 100               # всё заполнено
    tab.costs.clear()
    assert tab.fill.value() == 75
