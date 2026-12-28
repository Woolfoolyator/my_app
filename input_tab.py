# Загрузка библиотек
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QComboBox, QLineEdit,
                             QPushButton, QLabel, QMessageBox, QProgressBar)
# QWidget — базовый виджет (вкладка); QVBoxLayout/QHBoxLayout — компоновщики;
# QComboBox — выпадающий список; QLineEdit — поле ввода; QPushButton — кнопка;
# QLabel — метка; QMessageBox — всплывающее окно;
# QProgressBar — индикатор-полоса (используем для «Заполненность данных»).
from database import session, Record, CULTURES, WASTE


class InputTab(QWidget):                   # вкладка 1 — ввод данных
    def __init__(self):                    # конструктор вкладки
        super().__init__()                 # инициализация родителя QWidget
        lay = QVBoxLayout(self)            # вертикальная компоновка

        # --- поля ввода ---
        self.culture = QComboBox()
        self.culture.addItems(CULTURES)                         # тип культуры
        self.year = QLineEdit()
        self.year.setPlaceholderText('Год')                     # год
        self.area = QLineEdit()
        self.area.setPlaceholderText('Площадь посева, га')      # площадь
        self.yield_ = QLineEdit()
        self.yield_.setPlaceholderText('Урожайность, ц/га')     # урожайность
        self.costs = QLineEdit()
        self.costs.setPlaceholderText('Затраты, тыс. руб.')     # производственные затраты
        self.waste = QLineEdit()                                # процент отходов из справочника
        self.waste.setReadOnly(True)                            # только для чтения: заполняется автоматически
        self.unit_cost = QLineEdit()                            # результат расчёта
        self.unit_cost.setReadOnly(True)
        self.unit_cost.setPlaceholderText('Себестоимость 1 ц, руб.')

        # доп. элемент: индикатор заполненности данных (0–100 %)
        self.fill = QProgressBar()
        self.fill.setRange(0, 100)
        self.fill.setFormat('%p %%')

        # строки «подпись + поле»
        for lbl, w in [('Культура:', self.culture), ('Год:', self.year),
                       ('Площадь, га:', self.area), ('Урожайность, ц/га:', self.yield_),
                       ('Затраты, тыс. руб.:', self.costs), ('Отходы, %:', self.waste),
                       ('Себестоимость 1 ц, руб.:', self.unit_cost),
                       ('Заполненность данных:', self.fill)]:
            row = QHBoxLayout()
            row.addWidget(QLabel(lbl))
            row.addWidget(w)                                    # подпись + поле в строку
            lay.addLayout(row)                                  # строку — в форму

        # кнопки
        b1 = QPushButton('Себестоимость 1 ц')
        b1.clicked.connect(self.calc)                           # клик → calc
        b2 = QPushButton('Сохранить в БД')
        b2.clicked.connect(self.save)                           # клик → save
        for w in (b1, b2): lay.addWidget(w)
        lay.addStretch()                                        # прижать форму кверху

        # события: смена культуры подставляет процент отходов; любое изменение поля пересчитывает индикатор
        self.culture.currentTextChanged.connect(self._set_waste)
        for e in (self.year, self.area, self.yield_, self.costs):
            e.textChanged.connect(self._update_fill)
        self._set_waste()
        self._update_fill()

    def _set_waste(self):                  # подставить процент отходов из справочника
        self.waste.setText(str(WASTE[self.culture.currentText()]))

    def _update_fill(self):                # доля заполненных полей, %
        fields = (self.year, self.area, self.yield_, self.costs)
        filled = sum(1 for e in fields if e.text().strip())
        self.fill.setValue(round(filled / len(fields) * 100))

    def _unit_cost(self):                  # себестоимость = затраты / (урожайность × площадь × (1 − отходы/100))
        try:
            costs = float(self.costs.text().replace(',', '.'))
            y = float(self.yield_.text().replace(',', '.'))
            s = float(self.area.text().replace(',', '.'))
            w = float(self.waste.text())
            if costs < 0 or y <= 0 or s <= 0:              # нулевой/отрицательный выход — расчёт невозможен
                return None
            return costs * 1000 / (y * s * (1 - w / 100))  # тыс. руб. → руб.
        except (ValueError, ZeroDivisionError):            # некорректный ввод
            return None

    def calc(self):                        # кнопка «Себестоимость 1 ц»
        c = self._unit_cost()
        if c is None:
            QMessageBox.warning(self, 'Ошибка', 'Заполните числовые поля (значения должны быть > 0)')
        else:
            self.unit_cost.setText(f'{c:.2f}')                 # вывод результата в отдельное поле

    def save(self):                        # кнопка «Сохранить в БД»
        c = self._unit_cost()
        if c is None or not self.year.text().strip().isdigit():   # валидация
            QMessageBox.warning(self, 'Ошибка', 'Заполните все поля корректно')
            return
        session.add(Record(culture=self.culture.currentText(),
                           year=int(self.year.text()),
                           area=float(self.area.text().replace(',', '.')),
                           yield_=float(self.yield_.text().replace(',', '.')),
                           waste=float(self.waste.text()),
                           costs=float(self.costs.text().replace(',', '.')),
                           unit_cost=c))
        session.commit()                   # записать в БД
        QMessageBox.information(self, 'Готово', 'Запись сохранена')
        self.unit_cost.clear()
        for e in (self.year, self.area, self.yield_, self.costs):
            e.clear()                      # очистить поля (индикатор обнулится сам)
