"""The small reactor: a native window, so clicks and dragging go straight to it."""
import ctypes, math
from PyQt6.QtCore import Qt, QByteArray, QRectF, QTimer
from PyQt6.QtGui import QColor, QPainter, QRegion
from PyQt6.QtSvg import QSvgRenderer
from PyQt6.QtWidgets import QApplication, QWidget
import config, features

def reactor_svg(color):
    """The same drawing as reactor(65, 65, .48) in hud.html."""
    k, c, hi = .48, color, "#bdf0ff"
    def p(r, a):
        t = math.radians(a - 90)
        return f"{65 + r * math.cos(t):.3f},{65 + r * math.sin(t):.3f}"
    def ring(r, w, o=1):
        return f'<circle cx="65" cy="65" r="{r * k}" fill="none" stroke="{c}" stroke-width="{w}" opacity="{o}"/>'
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 130 130"><defs><radialGradient id="g">'
         f'<stop offset="0" stop-color="#fff"/><stop offset=".45" stop-color="{hi}"/>'
         f'<stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient></defs>'
         f'<circle cx="65" cy="65" r="{128 * k}" fill="#02101f"/>' + ring(128, 7 * k) + ring(118, 1, .6))
    for i in range(10):
        a, far = i * 36, 108 * k
        s += (f'<path d="M{p(72 * k, a - 11)}L{p(far, a - 13)}A{far} {far} 0 0 1 {p(far, a + 13)}L{p(72 * k, a + 11)}Z" '
              f'fill="{c}" fill-opacity=".35" stroke="{hi}" stroke-width="{1.5 * k}"/>')
        for j in range(-2, 3):
            s += f'<path d="M{p(75 * k, a + j * 4)}L{p(105 * k, a + j * 4.6)}" stroke="{hi}" opacity=".55" stroke-width="{k}"/>'
    s += ring(64, 5 * k) + f'<circle cx="65" cy="65" r="{62 * k}" fill="url(#g)"/>' + ring(40, 2 * k)
    return s + (f'<path d="M{p(34 * k, 180)}L{p(34 * k, 300)}L{p(34 * k, 60)}Z" fill="none" stroke="#fff" '
                f'stroke-width="{3 * k}"/></svg>')

class Orb(QWidget):
    def __init__(self, on_click, on_menu):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setMask(QRegion(0, 0, 130, 130, QRegion.RegionType.Ellipse))
        self.setWindowTitle("JARVIS"); self.setFixedSize(130, 130)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.on_click, self.on_menu, self.press, self.moved = on_click, on_menu, None, False
        timer = QTimer(self); timer.timeout.connect(self.update); timer.start(1000)  # follow HUD color changes

    def place(self):
        g = QApplication.primaryScreen().availableGeometry()
        x, y = config.settings.get("orb") or (g.right() - 150, g.bottom() - 150)
        if not any(s.availableGeometry().contains(x + 65, y + 65) for s in QApplication.screens()):
            x, y = g.right() - 150, g.bottom() - 150
        self.move(x, y); self.show(); self.raise_()
        if hasattr(ctypes, "windll"):  # keep the reactor out of screenshots, like the HUD
            ctypes.windll.user32.SetWindowDisplayAffinity(int(self.winId()), 0x11)

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.press, self.moved = (e.globalPosition().toPoint(), e.globalPosition().toPoint() - self.pos()), False
        elif e.button() == Qt.MouseButton.RightButton:
            self.on_menu()

    def mouseMoveEvent(self, e):
        if self.press:
            now = e.globalPosition().toPoint()
            self.moved = self.moved or (now - self.press[0]).manhattanLength() >= QApplication.startDragDistance()
            if self.moved:
                self.move(now - self.press[1])

    def mouseReleaseEvent(self, e):
        if e.button() != Qt.MouseButton.LeftButton or not self.press:
            return
        self.press = None
        if self.moved:
            config.set_setting("orb", [self.x(), self.y()])
        else:
            self.on_click()

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        color = features.state.get("color") or "#1fb6ff"
        if not QColor(color).isValid():
            color = "#1fb6ff"
        p.fillRect(self.rect(), QColor("#020c18"))
        QSvgRenderer(QByteArray(reactor_svg(color).encode())).render(p, QRectF(self.rect()))
