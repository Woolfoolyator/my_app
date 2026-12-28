from PyQt5.QtWidgets import QMessageBox, QPushButton
from input_tab import InputTab


def _click(tab, text):
    for btn in tab.findChildren(QPushButton):
        if text in btn.text():
            btn.click()
            return


def test_click_calc_shows_warning(monkeypatch):
    warnings = []
    monkeypatch.setattr(QMessageBox, 'warning', lambda *a, **kw: warnings.append(a))

    tab = InputTab()                             # поля пустые
    _click(tab, 'Себестоимость')
    assert len(warnings) == 1


def test_click_save_empty_shows_warning(monkeypatch):
    warnings = []
    monkeypatch.setattr(QMessageBox, 'warning', lambda *a, **kw: warnings.append(a))

    tab = InputTab()
    _click(tab, 'Сохранить')
    assert len(warnings) == 1
