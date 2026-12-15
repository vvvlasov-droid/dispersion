import os,sys,unittest,tempfile
from pathlib import Path
os.environ['QT_QPA_PLATFORM']='offscreen'
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from unittest.mock import patch
from PyQt6.QtWidgets import QApplication,QFileDialog,QTableWidgetItem
from PyQt6.QtGui import QKeyEvent
from PyQt6.QtCore import Qt,QEvent
from main import Window,HOME

class GuiTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.app=QApplication.instance() or QApplication([])
 def test_roundtrip_and_paste(self):
  w=Window();w.example()
  with tempfile.TemporaryDirectory(dir=HOME/'work/tmp') as folder:
   dest=str(Path(folder)/'test.disp.json')
   with patch.object(QFileDialog,'getSaveFileName',return_value=(dest,'')):w.save()
   self.assertFalse(w.dirty)
   with patch.object(QFileDialog,'getOpenFileName',return_value=(dest,'')):w.open()
   self.assertEqual(w.collect()[0][0],[22.5,23.1,23.7,23.2])
  w.grid.setCurrentCell(0,1);self.app.clipboard().setText('1,5\t2.5\n3\t4')
  w.grid.keyPressEvent(QKeyEvent(QEvent.Type.KeyPress,Qt.Key.Key_V,Qt.KeyboardModifier.ControlModifier))
  self.assertEqual(w.collect()[0][0][:2],[1.5,2.5]);self.assertEqual(w.collect()[0][1][:2],[3,4])
  w.grid.setItem(0,1,QTableWidgetItem('nan'))
  with self.assertRaises(ValueError):w.collect()
 def test_both_reports(self):
  w=Window();w.example();w.calculate();self.assertEqual(w.result['dfe'],12);w.copy_report();self.assertTrue(self.app.clipboard().mimeData().hasHtml())
  w.dirty=False;w.mode.setCurrentIndex(1);w.a.setValue(2);w.b.setValue(2);w.r.setValue(3);w.create_grid()
  for i in range(4):
   for j in range(3):w.grid.setItem(i,j+1,QTableWidgetItem(str(i*2+j+(i*j%2)*.1)))
  w.calculate();self.assertIn('Взаимодействие А×Б',w.html);self.assertEqual(w.result['dfe'],6)
if __name__=='__main__':unittest.main()
