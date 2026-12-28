import sys, time
from PyQt6.QtCore import QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QTextCursor
from PyQt6.QtWidgets import QApplication,QWidget,QVBoxLayout,QHBoxLayout,QLabel,QTextBrowser,QLineEdit,QPushButton,QCheckBox,QMessageBox
from core import Memory,ask,capture,execute
from voice import listen,speak

class Worker(QThread):
    result=pyqtSignal(object); error=pyqtSignal(str)
    def __init__(self,fn): super().__init__(); self.fn=fn
    def run(self):
        try: self.result.emit(self.fn())
        except Exception as e: self.error.emit(str(e))

class Nexus(QWidget):
    def __init__(self):
        super().__init__(); self.mem=Memory(); self.worker=None; self.setWindowTitle('NEXUS AI 2.0'); self.resize(850,650)
        layout=QVBoxLayout(self); layout.addWidget(QLabel('N E X U S   /   AI 2.0'))
        self.chat=QTextBrowser(); layout.addWidget(self.chat)
        self.input=QLineEdit(); self.input.setPlaceholderText('Ask Nexus or request an action'); layout.addWidget(self.input)
        row=QHBoxLayout(); layout.addLayout(row); self.buttons=[]
        for label,fn in [('Send',self.send),('Speak (6s)',self.mic),('Analyze screen',self.screen),('Clear memory',self.clear)]:
            b=QPushButton(label); b.clicked.connect(fn); row.addWidget(b); self.buttons.append(b)
        self.cloud=QCheckBox('Cloud AI (sends recent chat)'); self.tts=QCheckBox('Read replies aloud'); layout.addWidget(self.cloud); layout.addWidget(self.tts)
        self.status=QLabel('Ready'); layout.addWidget(self.status); self.input.returnPressed.connect(self.send)
        self.setStyleSheet('QWidget{background:#101827;color:#dbeafe;font-size:15px} QLineEdit,QTextBrowser{background:#182438;padding:10px;border:1px solid #36516e} QPushButton{background:#214b70;padding:10px;border-radius:5px} QPushButton:disabled{color:#777}')
        for m in self.mem.recent(): self.log(m['role'],m['content'])
    def log(self,role,text):
        self.chat.moveCursor(QTextCursor.MoveOperation.End); self.chat.insertPlainText(f'{role.upper()}: {text}\n\n'); self.chat.ensureCursorVisible()
    def busy(self,value):
        for b in self.buttons: b.setDisabled(value)
        self.input.setDisabled(value); self.cloud.setDisabled(value); self.tts.setDisabled(value); self.status.setText('Working…' if value else 'Ready')
    def start(self,fn,callback):
        if self.worker and self.worker.isRunning(): return
        self.busy(True); self.worker=Worker(fn); self.worker.result.connect(callback); self.worker.error.connect(lambda e:self.log('error',e)); self.worker.finished.connect(lambda:self.busy(False)); self.worker.start()
    def send(self):
        q=self.input.text().strip()
        if not q:return
        self.input.clear(); self.request(q)
    def request(self,q,screen=False):
        cloud=self.cloud.isChecked() and not screen
        if cloud and QMessageBox.question(self,'Cloud privacy','Send recent conversation to the cloud provider?')!=QMessageBox.StandardButton.Yes:return
        self.mem.add('user',q); self.log('user',q); history=self.mem.recent()
        def task():
            if screen: time.sleep(2)
            return ask(history,cloud,capture() if screen else None)
        if screen:self.showMinimized()
        self.start(task,self.answer)
        if screen:self.worker.finished.connect(self.showNormal)
    def answer(self,result):
        reply,actions=result; self.mem.add('assistant',reply); self.log('nexus',reply)
        for action in actions:
            if QMessageBox.question(self,'Approve action',f"Execute {action['tool']} with argument {action['arg']!r}? For typing or key presses, switch to the intended window during the 4-second delay.")!=QMessageBox.StandardButton.Yes:
                self.log('system','Action declined'); continue
            try:
                if action['tool'] in ('type_text','press_key'):
                    self.showMinimized(); QApplication.processEvents(); time.sleep(4)
                outcome=execute(action); self.log('system',outcome); self.mem.add('assistant','Tool result: '+outcome)
            except Exception as e:self.log('error',str(e))
            finally:self.showNormal()
        if self.tts.isChecked():
            # Start speech after the current worker finishes.
            self.worker.finished.connect(lambda:QTimer.singleShot(0, lambda:self.start(lambda:speak(reply),lambda _:None)))
    def mic(self): self.start(listen,lambda text:self.input.setText(text))
    def screen(self):
        if QMessageBox.question(self,'Screen privacy','Capture your screen for local AI analysis? Hide sensitive windows first.')==QMessageBox.StandardButton.Yes:self.request(self.input.text().strip() or 'Explain what is visible on my screen.',True)
    def clear(self):
        if QMessageBox.question(self,'Clear history','Delete stored conversation history?')==QMessageBox.StandardButton.Yes:self.mem.clear(); self.chat.clear()
    def closeEvent(self,event):
        if self.worker and self.worker.isRunning():event.ignore(); self.status.setText('Wait for current operation to finish.')
        else:event.accept()

if __name__=='__main__':
    app=QApplication(sys.argv); window=Nexus(); window.show(); sys.exit(app.exec())
