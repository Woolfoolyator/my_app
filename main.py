# Загрузка библиотек
import sys
# QApplication — «двигатель» программы: создаётся первым и запускает цикл событий (app.exec_()).
# QMainWindow — главное окно с готовым каркасом (заголовок, центральная область и т.д.).
# QTabWidget — контейнер с вкладками.
from PyQt5.QtWidgets import QApplication, QMainWindow, QTabWidget
from input_tab import InputTab
from chart_tab import ChartTab


class MainWindow(QMainWindow):                   # главное окно: наследуется от QMainWindow
    def __init__(self):                          # конструктор окна
        super().__init__()                       # инициализация родителя QMainWindow
        self.setWindowTitle('Производственная себестоимость продукции растениеводства')
        self.resize(900, 650)                    # стартовый размер окна
        tabs = QTabWidget()                      # контейнер с вкладками
        tabs.addTab(InputTab(), 'Ввод данных')   # вкладка 1
        tabs.addTab(ChartTab(), 'Диаграмма')     # вкладка 2
        self.setCentralWidget(tabs)              # центральный виджет окна (только один)


if __name__ == '__main__':                       # запуск только при прямом вызове файла
    app = QApplication(sys.argv)                 # объект-приложение Qt (создаётся первым)
    w = MainWindow()                             # экземпляр главного окна
    w.show()                                     # показать окно
    sys.exit(app.exec_())                        # цикл событий + корректный код выхода
