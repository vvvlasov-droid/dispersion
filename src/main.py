import os,sys,json,math,csv,io
from pathlib import Path
ROOT=Path(sys.executable).resolve().parent if getattr(sys,'frozen',False) else Path(__file__).resolve().parent.parent
# Keep application-owned state, logs, temp files and caches in the project folder.
HOME=Path(os.environ.get('DISPERSION_HOME',str(Path(os.environ.get('APPIMAGE',str(ROOT))).resolve().parent if os.environ.get('APPIMAGE') else str(ROOT))))
for folder in ['work/tmp','work/cache','work/config','reports']:(HOME/folder).mkdir(parents=True,exist_ok=True)
os.environ['TMPDIR']=str(HOME/'work/tmp');os.environ['TEMP']=os.environ['TMPDIR'];os.environ['TMP']=os.environ['TMPDIR']
os.environ['XDG_CACHE_HOME']=str(HOME/'work/cache');os.environ['XDG_CONFIG_HOME']=str(HOME/'work/config')
import tempfile
tempfile.tempdir=os.environ['TMPDIR']
from PyQt6.QtCore import Qt,QTimer,QSize
from PyQt6.QtGui import QIcon,QPixmap,QTextDocument,QKeySequence,QAction,QTextCursor
from PyQt6.QtWidgets import QApplication,QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,QComboBox,QSpinBox,QLineEdit,QTableWidget,QTableWidgetItem,QStackedWidget,QMessageBox,QFileDialog,QTextBrowser,QHeaderView,QAbstractItemView,QSplashScreen
from PyQt6.QtPrintSupport import QPrinter,QPrintDialog
from PyQt6.QtCore import QMimeData
from analysis import analyze
from report import make_report
ASSETS=Path(getattr(sys,'_MEIPASS',ROOT))/'assets' if getattr(sys,'frozen',False) else ROOT
EXAMPLE=[[22.5,23.1,23.7,23.2],[23.3,24.5,25.,24.3],[20.3,20.5,20.,20.2],[19.,18.8,19.3,22.],[18.7,19.8,19.5,21.]]

class Grid(QTableWidget):
    def keyPressEvent(self,event):
        if event.matches(QKeySequence.StandardKey.Paste):
            raw=QApplication.clipboard().text().strip('\r\n');rows=list(csv.reader(io.StringIO(raw),delimiter='\t'))
            r=max(0,self.currentRow());c=max(0,self.currentColumn())
            if r+len(rows)>self.rowCount() or any(c+len(row)>self.columnCount() for row in rows):
                QMessageBox.warning(self,'Размер таблицы','Вставляемые данные не помещаются. Измените число вариантов или повторностей.');return
            for i,row in enumerate(rows):
                for j,value in enumerate(row):self.setItem(r+i,c+j,QTableWidgetItem(value.strip()))
            return
        if event.matches(QKeySequence.StandardKey.Copy):
            cells=self.selectedRanges()
            if cells:
                a=cells[0];QApplication.clipboard().setText('\n'.join('\t'.join(self.item(i,j).text() if self.item(i,j) else '' for j in range(a.leftColumn(),a.rightColumn()+1)) for i in range(a.topRow(),a.bottomRow()+1)))
            return
        super().keyPressEvent(event)

class Window(QMainWindow):
    def __init__(self):
        super().__init__();self.setWindowTitle('Дисперсия — обработка полевых опытов');self.setWindowIcon(QIcon(str(ASSETS/'program-icon.ico')));self.resize(1160,800)
        self.stack=QStackedWidget();self.setCentralWidget(self.stack);self.dirty=False;self.html=''
        self.setup_page();self.data_page();self.report_page();self.statusBar().showMessage('Однофакторные и двухфакторные опыты · организованные повторности · α = 0,05')
        menu=self.menuBar().addMenu('Файл')
        for label,func,key in [('Открыть опыт…',self.open,'Ctrl+O'),('Сохранить опыт…',self.save,'Ctrl+S'),('Новый опыт',self.new,'Ctrl+N')]:
            action=QAction(label,self);action.setShortcut(key);action.triggered.connect(func);menu.addAction(action)
    def button(self,text,fn,layout):
        x=QPushButton(text);x.clicked.connect(fn);layout.addWidget(x);return x
    def setup_page(self):
        w=QWidget();v=QVBoxLayout(w);v.setContentsMargins(50,24,50,24)
        picture=QLabel();picture.setPixmap(QPixmap(str(ASSETS/'splash-screen.png')).scaled(850,310,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation));picture.setAlignment(Qt.AlignmentFlag.AlignCenter);v.addWidget(picture)
        heading=QLabel('Какой опыт будем обрабатывать?');heading.setObjectName('heading');v.addWidget(heading)
        self.mode=QComboBox();self.mode.addItems(['Однофакторный опыт','Двухфакторный опыт']);v.addWidget(self.mode)
        self.title=QLineEdit('Результаты полевого опыта');self.unit=QLineEdit();self.unit.setPlaceholderText('Например: т/га, ц/га, см')
        self.a=QSpinBox();self.a.setRange(2,100);self.a.setValue(5)
        self.b=QSpinBox();self.b.setRange(2,100);self.b.setValue(2)
        self.r=QSpinBox();self.r.setRange(2,50);self.r.setValue(4)
        self.alabel=QLabel('Количество вариантов опыта');self.blabel=QLabel('Количество уровней фактора Б')
        for label,control in [(QLabel('Название опыта'),self.title),(QLabel('Единицы измерения'),self.unit),(self.alabel,self.a),(self.blabel,self.b),(QLabel('Количество организованных повторностей'),self.r)]:
            row=QHBoxLayout();row.addWidget(label);row.addWidget(control);v.addLayout(row)
        self.design=QComboBox();self.design.addItems(['Организованные повторности (полные блоки)','Независимые повторности (полная рандомизация)']);v.addWidget(self.design)
        note=QLabel('Для двухфакторного опыта вводятся все сочетания уровней А × Б.\nКаждый столбец — один полный блок; пропуски не допускаются.');note.setWordWrap(True);v.addWidget(note)
        self.button('Перейти к вводу данных →',self.create_grid,v);self.button('Загрузить пример из задания',self.example,v);v.addStretch();self.stack.addWidget(w)
        self.mode.currentIndexChanged.connect(self.update_mode);self.update_mode()
    def update_mode(self):
        two=self.mode.currentIndex()==1;self.alabel.setText('Количество уровней фактора А' if two else 'Количество вариантов опыта');self.b.setVisible(two);self.blabel.setVisible(two)
    def data_page(self):
        w=QWidget();v=QVBoxLayout(w);self.data_heading=QLabel();self.data_heading.setObjectName('heading');v.addWidget(self.data_heading)
        v.addWidget(QLabel('Введите числа с запятой или точкой. Ctrl+V — вставить прямоугольный диапазон из таблицы.'))
        self.grid=Grid();self.grid.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch);self.grid.setAlternatingRowColors(True);self.grid.itemChanged.connect(self.changed);v.addWidget(self.grid)
        row=QHBoxLayout();self.button('← Настройки / новый опыт',self.new,row);self.button('Сохранить опыт',self.save,row);self.button('Рассчитать и создать отчёт →',self.calculate,row);v.addLayout(row);self.stack.addWidget(w)
    def report_page(self):
        w=QWidget();v=QVBoxLayout(w);row=QHBoxLayout()
        for text,fn in [('← Данные',lambda:self.stack.setCurrentIndex(1)),('Копировать отчёт',self.copy_report),('Сохранить HTML',self.export_html),('Сохранить PDF',self.pdf),('Печать',self.print_report)]:self.button(text,fn,row)
        v.addLayout(row);self.browser=QTextBrowser();self.browser.setOpenExternalLinks(True);v.addWidget(self.browser);self.stack.addWidget(w)
    def changed(self,*args):self.dirty=True
    def confirm(self):
        if not self.dirty:return True
        return QMessageBox.question(self,'Несохранённые данные','Продолжить без сохранения введённых данных?',QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,QMessageBox.StandardButton.No)==QMessageBox.StandardButton.Yes
    def new(self):
        if self.confirm():self.stack.setCurrentIndex(0)
    def create_grid(self):
        a=self.a.value();b=self.b.value() if self.mode.currentIndex() else 1;r=self.r.value()
        if a*b*r>30000:QMessageBox.warning(self,'Размер опыта','Допускается до 30 000 наблюдений.');return
        if self.dirty and not self.confirm():return
        self.shape=(a,b,r);self.grid.blockSignals(True);self.grid.clear();self.grid.setRowCount(a*b);self.grid.setColumnCount(r+1)
        self.grid.setHorizontalHeaderLabels(['Вариант' if b==1 else 'Сочетание А × Б']+[f'Повторность {j+1}' for j in range(r)])
        for i in range(a*b):
            label=str(i+1) if b==1 else f'А{i//b+1} × Б{i%b+1}'
            self.grid.setItem(i,0,QTableWidgetItem(label))
        self.grid.blockSignals(False);self.dirty=False;self.data_heading.setText(f'{self.title.text()} · {a*b} вариантов × {r} повторностей');self.stack.setCurrentIndex(1)
    def example(self):
        if not self.confirm():return
        self.dirty=False;self.mode.setCurrentIndex(0);self.a.setValue(5);self.r.setValue(4);self.design.setCurrentIndex(0);self.create_grid()
        for i,row in enumerate(EXAMPLE):
            for j,x in enumerate(row):self.grid.setItem(i,j+1,QTableWidgetItem(str(x).replace('.',',')))
    def collect(self):
        a,b,r=self.shape;data=[];labels=[]
        for i in range(a*b):
            label=self.grid.item(i,0);labels.append(label.text().strip() if label and label.text().strip() else str(i+1));row=[]
            for j in range(r):
                item=self.grid.item(i,j+1);raw=item.text().strip() if item else ''
                try:
                    x=float(raw.replace(',','.'))
                    if not math.isfinite(x):raise ValueError()
                except ValueError:
                    self.grid.setCurrentCell(i,j+1);raise ValueError(f'Вариант {labels[-1]}, повторность {j+1}: введите конечное число. Пустые клетки не допускаются.')
                row.append(x)
            data.append(row)
        return data,labels
    def calculate(self):
        try:
            data,labels=self.collect();a,b,r=self.shape
            QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
            try:self.result=analyze(data,a,b,self.design.currentIndex()==0);self.html=make_report(self.result,data,labels,self.title.text(),self.unit.text())
            finally:QApplication.restoreOverrideCursor()
            self.browser.setHtml(self.html);self.stack.setCurrentIndex(2)
        except ValueError as e:QMessageBox.warning(self,'Проверьте данные',str(e))
        except Exception as e:QMessageBox.critical(self,'Не удалось выполнить расчёт',str(e))
    def save(self):
        if not hasattr(self,'shape'):QMessageBox.information(self,'Сохранение','Сначала создайте таблицу данных.');return
        path,_=QFileDialog.getSaveFileName(self,'Сохранить опыт',str(HOME/'опыт.disp.json'),'Опыт Дисперсия (*.disp.json)')
        if not path:return
        try:
            a,b,r=self.shape
            cells=[[self.grid.item(i,j).text() if self.grid.item(i,j) else '' for j in range(r+1)] for i in range(a*b)]
            obj=dict(version=1,a=a,b=b,r=r,blocked=self.design.currentIndex()==0,title=self.title.text(),unit=self.unit.text(),cells=cells)
            dest=Path(path);tmp=dest.with_suffix(dest.suffix+'.tmp');tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8');tmp.replace(dest);self.dirty=False;self.statusBar().showMessage('Опыт сохранён: '+path)
        except Exception as e:QMessageBox.critical(self,'Ошибка сохранения',str(e))
    def open(self):
        if not self.confirm():return
        path,_=QFileDialog.getOpenFileName(self,'Открыть опыт',str(HOME),'Опыт Дисперсия (*.json)')
        if not path:return
        try:
            obj=json.loads(Path(path).read_text(encoding='utf-8'));a,b,r=[obj[x] for x in ['a','b','r']]
            if any(type(x)!=int for x in [a,b,r]) or not(2<=a<=100 and (b==1 or 2<=b<=100) and 2<=r<=50 and a*b*r<=30000):raise ValueError('Недопустимые размеры опыта.')
            cells=obj['cells']
            if len(cells)!=a*b or any(len(row)!=r+1 or any(not isinstance(x,str) for x in row) for row in cells):raise ValueError('Неверная структура таблицы.')
            self.dirty=False;self.mode.setCurrentIndex(int(b>1));self.a.setValue(a);self.b.setValue(max(b,2));self.r.setValue(r);self.design.setCurrentIndex(0 if obj.get('blocked',True) else 1);self.title.setText(str(obj.get('title','Опыт')));self.unit.setText(str(obj.get('unit','')));self.create_grid()
            self.grid.blockSignals(True)
            for i,row in enumerate(cells):
                for j,x in enumerate(row):self.grid.setItem(i,j,QTableWidgetItem(x))
            self.grid.blockSignals(False);self.dirty=False
        except Exception as e:QMessageBox.critical(self,'Ошибка открытия',str(e))
    def copy_report(self):
        mime=QMimeData();mime.setHtml(self.html);doc=QTextDocument();doc.setHtml(self.html);mime.setText(doc.toPlainText());QApplication.clipboard().setMimeData(mime);self.statusBar().showMessage('Отчёт скопирован: вставьте его в Word, LibreOffice или другое приложение.')
    def export_html(self):
        path,_=QFileDialog.getSaveFileName(self,'Сохранить отчёт',str(HOME/'reports/отчёт.html'),'HTML (*.html)')
        if path:
            try:Path(path).write_text(self.html,encoding='utf-8')
            except OSError as e:QMessageBox.critical(self,'Ошибка сохранения',str(e))
    def pdf(self):
        path,_=QFileDialog.getSaveFileName(self,'Сохранить PDF',str(HOME/'reports/отчёт.pdf'),'PDF (*.pdf)')
        if path:
            printer=QPrinter(QPrinter.PrinterMode.HighResolution);printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat);printer.setOutputFileName(path);self.browser.document().print(printer)
            if not Path(path).exists():QMessageBox.warning(self,'Ошибка PDF','Не удалось создать файл PDF.')
    def print_report(self):
        printer=QPrinter(QPrinter.PrinterMode.HighResolution)
        if QPrintDialog(printer,self).exec():self.browser.document().print(printer)
    def closeEvent(self,event):
        event.accept() if self.confirm() else event.ignore()

def main():
    app=QApplication(sys.argv);app.setApplicationName('Дисперсия');app.setOrganizationName('Vlasov');app.setStyle('Fusion')
    app.setStyleSheet('QMainWindow,QWidget{font-size:14px}QMainWindow{background:#f4f7f3}QPushButton{background:#20533b;color:white;border:0;border-radius:5px;padding:11px 16px}QPushButton:hover{background:#2d6b4e}QLineEdit,QSpinBox,QComboBox{padding:7px;border:1px solid #aabbad;border-radius:4px}QLabel#heading{font-size:24px;font-weight:600;color:#19442e}QTableWidget{background:white;alternate-background-color:#edf3ed;selection-background-color:#91b9a1;selection-color:#102b1c}QHeaderView::section{background:#dce9df;padding:9px;border:1px solid #b9cbbe}')
    win=Window()
    if '--smoke-test' in sys.argv:
        win.example();win.calculate();assert win.result['dfe']==12;assert 'SST' in win.html
        win.copy_report();assert QApplication.clipboard().mimeData().hasHtml()
        win.grab().save(str(HOME/'work/report-preview.png'))
        printer=QPrinter();printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat);printer.setOutputFileName(str(HOME/'work/test-report.pdf'));win.browser.document().print(printer)
        win.mode.setCurrentIndex(1);win.a.setValue(2);win.b.setValue(3);win.r.setValue(4);win.dirty=False;win.create_grid()
        for i in range(6):
            for j in range(4):win.grid.setItem(i,j+1,QTableWidgetItem(str(10+i*2+j+(i*j%3)*.2)))
        win.calculate();assert win.result['b']==3;assert win.result['dfe']==15
        print('GUI smoke test passed');return
    splash=QSplashScreen(QPixmap(str(ASSETS/'splash-screen.png')).scaled(900,510,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation));splash.show()
    QTimer.singleShot(1600,lambda:(win.show(),splash.finish(win)))
    sys.exit(app.exec())
if __name__=='__main__':main()
