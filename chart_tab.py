# QWidget — базовый класс визуального элемента; QVBoxLayout/QHBoxLayout — компоновщики;
# QComboBox — выпадающий список (культура, год); QPushButton — кнопка; QLabel — метка
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QComboBox,
                             QPushButton, QLabel)
from PyQt5.QtCore import Qt
# FigureCanvasQTAgg — «холст»: адаптер между фигурой matplotlib и виджетом Qt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from database import session, Record, CULTURES, PLAN_COST


class ChartTab(QWidget):                   # вкладка 2 — фильтры и диаграмма
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)

        # ---- панель фильтров ----
        flt = QHBoxLayout()
        self.f_culture = QComboBox()
        self.f_culture.addItem('Все')                    # «Все» = без фильтра по культуре
        self.f_culture.addItems(CULTURES)
        self.f_year = QComboBox()
        self._reload_years()                             # годы берём из БД
        btn = QPushButton('Структура цены')
        btn.clicked.connect(self.draw)
        for w in (QLabel('Культура:'), self.f_culture,
                  QLabel('Год:'), self.f_year, btn): flt.addWidget(w)
        lay.addLayout(flt)

        # ---- график matplotlib ----
        self.figure = Figure(figsize=(6, 4))
        self.canvas = FigureCanvas(self.figure)
        lay.addWidget(self.canvas)

        # ---- события мыши ----
        self.canvas.mpl_connect('button_press_event', self.on_click)   # клик по точке
        self.canvas.mpl_connect('motion_notify_event', self.on_move)   # курсор-«рука»

    def _reload_years(self):               # обновить список годов из БД
        years = sorted({r.year for r in session.query(Record).all()})
        self.f_year.clear()
        self.f_year.addItem('Все')
        for y in years: self.f_year.addItem(str(y))

    def draw(self):                        # построить график «факт vs план»
        self._reload_years()
        q = session.query(Record)
        if self.f_culture.currentText() != 'Все':
            q = q.filter(Record.culture == self.f_culture.currentText())
        if self.f_year.currentText() != 'Все':
            q = q.filter(Record.year == int(self.f_year.currentText()))
        rows = q.order_by(Record.year, Record.culture).all()

        self.figure.clear()
        ax = self.figure.add_subplot(111)
        self._points, self._rows = None, []
        if not rows:
            ax.text(0.5, 0.5, 'Нет данных', ha='center', va='center')
        else:
            x = list(range(len(rows)))
            labels = [f'{r.culture}\n{r.year}' for r in rows]
            fact = [r.unit_cost for r in rows]
            ax.plot(x, fact, '-', color='#4a90d9', alpha=0.4)                    # соединительная линия (не кликается)
            self._points = ax.plot(x, fact, 'o', color='#4a90d9', markersize=9,
                                   label='Факт')[0]                              # точки факта — по ним кликаем
            ax.plot(x, [PLAN_COST] * len(rows), '--s', color='#d9534f',
                    label=f'План ({PLAN_COST} руб.)')                            # плановая себестоимость
            ax.set_xticks(x)
            ax.set_xticklabels(labels, rotation=45, ha='right', fontsize=8)
            ax.set_ylabel('Себестоимость 1 ц, руб.')
            ax.set_title('Себестоимость 1 ц: факт vs план')
            ax.grid(axis='y', alpha=0.3)
            ax.legend()
            self._rows = rows
            self.figure.tight_layout()
        self.canvas.draw()

    def _hit(self, event):                 # индекс точки факта под курсором или None
        if self._points is None or event.inaxes is None:
            return None
        hit, info = self._points.contains(event)           # contains → (bool, {'ind': [индексы]})
        return int(info['ind'][0]) if hit else None

    def on_click(self, event):             # клик по точке — данные в заголовок окна
        i = self._hit(event) if hasattr(self, '_points') else None
        if i is not None:
            r = self._rows[i]
            self.window().setWindowTitle(
                f'{r.culture} {r.year}: {r.unit_cost:.2f} руб/ц (план {PLAN_COST})')

    def on_move(self, event):              # курсор-«рука» над точкой
        over = hasattr(self, '_points') and self._hit(event) is not None
        self.canvas.setCursor(Qt.PointingHandCursor if over else Qt.ArrowCursor)
