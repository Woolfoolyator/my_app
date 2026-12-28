from input_tab import InputTab


def test_calc_shows_result_in_field():
    tab = InputTab()
    tab.culture.setCurrentText('Картофель')
    tab.area.setText('10')
    tab.yield_.setText('200')
    tab.costs.setText('1860')

    tab.calc()

    assert '1000.00' in tab.unit_cost.text()


def test_calc_open_ground_default():
    tab = InputTab()                             # по умолчанию «Овощи открытого грунта», 10 %
    tab.area.setText('10')
    tab.yield_.setText('100')
    tab.costs.setText('2000')

    tab.calc()

    assert '2222.22' in tab.unit_cost.text()
