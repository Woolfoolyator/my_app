from matplotlib.backend_bases import MouseEvent
from chart_tab import ChartTab
import database


def _add_records(sess):
    sess.add(database.Record(culture='Картофель', year=2025, area=10, yield_=200,
                             waste=7, costs=1860, unit_cost=1000.0))
    sess.add(database.Record(culture='Овощи закрытого грунта', year=2025, area=5, yield_=300,
                             waste=5, costs=2000, unit_cost=1403.51))
    sess.commit()


def test_draw_uses_filters(clean_db):
    _add_records(clean_db)
    tab = ChartTab()

    tab.f_culture.setCurrentText('Все')
    tab.draw()
    assert len(tab._rows) == 2

    tab.f_culture.setCurrentText('Картофель')
    tab.draw()
    assert len(tab._rows) == 1


def test_click_on_point_sets_window_title(clean_db):
    _add_records(clean_db)
    tab = ChartTab()
    tab.draw()

    ax = tab.figure.axes[0]
    x, y = ax.transData.transform((0, tab._rows[0].unit_cost))   # координаты первой точки в пикселях
    tab.on_click(MouseEvent('button_press_event', tab.canvas, x, y, button=1))

    assert 'Картофель' in tab.windowTitle()
    assert '1000.00' in tab.windowTitle()
