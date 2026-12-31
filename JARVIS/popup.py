"""Confirm / Cancel box beside the small reactor. It never takes the keyboard from the browser."""
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import QApplication, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

class Popup(QWidget):
    def __init__(self, answer, orb):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint
                         | Qt.WindowType.Tool | Qt.WindowType.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setStyleSheet("QWidget{background:#02101f;color:#bdf0ff;font-size:14px}"
                           "QPushButton{border:1px solid #1fb6ff;padding:8px 16px}")
        self.answer, self.orb, self.left, self.text = answer, orb, 0, QLabel()
        self.text.setWordWrap(True); self.text.setTextFormat(Qt.TextFormat.PlainText)
        self.count = QLabel()
        box, row = QVBoxLayout(self), QHBoxLayout()
        box.addWidget(self.text); box.addWidget(self.count); box.addLayout(row)
        for label, yes in (("✔ Confirm", True), ("✘ Cancel", False)):
            b = QPushButton(label)
            b.clicked.connect(lambda _, y=yes: (self.hide(), self.answer(y)))
            row.addWidget(b)
        self.setFixedWidth(340)
        self.timer = QTimer(self); self.timer.timeout.connect(self.tick)

    def ask(self, desc):
        self.text.setText(desc[:600]); self.left = 90; self.count.setText("90 s")
        self.adjustSize()
        screen = QApplication.screenAt(self.orb.geometry().center()) or QApplication.primaryScreen()
        g = screen.availableGeometry()
        x = max(g.left(), min(self.orb.x() - self.width() - 10, g.right() - self.width()))
        y = max(g.top(), min(self.orb.y(), g.bottom() - self.height()))
        self.move(x, y); self.show(); self.raise_(); self.timer.start(1000)

    def tick(self):
        self.left -= 1; self.count.setText(f"{self.left} s")
        if self.left <= 0 or not self.isVisible():
            self.timer.stop(); self.hide()
