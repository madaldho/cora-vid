"""
OpenAI Studio — Sora Video + DALL·E Image Generator
Modern PyQt6 UI
"""

import sys
import os
import json
import time
import threading
import webbrowser
import urllib.request
import io
from datetime import datetime

import requests
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QLineEdit,
    QTextEdit,
    QComboBox,
    QFrame,
    QScrollArea,
    QSizePolicy,
    QProgressBar,
    QFileDialog,
    QMessageBox,
    QStackedWidget,
    QGraphicsDropShadowEffect,
    QSpacerItem,
)
from PyQt6.QtCore import (
    Qt,
    QThread,
    pyqtSignal,
    QPropertyAnimation,
    QEasingCurve,
    QTimer,
    QSize,
    QRect,
    pyqtProperty,
)
from PyQt6.QtGui import (
    QFont,
    QPixmap,
    QImage,
    QColor,
    QPalette,
    QIcon,
    QLinearGradient,
    QPainter,
    QBrush,
    QPen,
    QFontDatabase,
    QCursor,
)

# ──────────────────────────────────────────
#  CONSTANTS
# ──────────────────────────────────────────
CONFIG_FILE = os.path.join(os.path.dirname(__file__), "config.json")
HISTORY_FILE = os.path.join(os.path.dirname(__file__), "history.json")
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)

SORA_DURATIONS = ["5s", "10s", "15s", "20s"]
SORA_RESOLUTIONS = ["480p", "720p", "1080p"]
DALLE_MODELS = ["dall-e-3", "dall-e-2"]
DALLE_SIZES = ["1024x1024", "1792x1024", "1024x1792"]
DALLE_QUALITY = ["hd", "standard"]
DALLE_STYLE = ["vivid", "natural"]

# ──────────────────────────────────────────
#  GLOBAL STYLESHEET
# ──────────────────────────────────────────
APP_STYLE = """
/* ── Base ── */
QWidget {
    background-color: #0d0d0f;
    color: #e8e8ed;
    font-family: -apple-system, "SF Pro Display", "Segoe UI", "Helvetica Neue", Arial;
    font-size: 13px;
    border: none;
    outline: none;
}

QMainWindow {
    background-color: #0d0d0f;
}

/* ── Scroll ── */
QScrollArea {
    background: transparent;
    border: none;
}
QScrollBar:vertical {
    background: #1a1a1f;
    width: 6px;
    border-radius: 3px;
}
QScrollBar::handle:vertical {
    background: #3a3a4a;
    border-radius: 3px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover {
    background: #6c4fd6;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

/* ── Sidebar Nav Button ── */
QPushButton#navBtn {
    background: transparent;
    color: #888899;
    border: none;
    border-radius: 10px;
    padding: 12px 14px;
    text-align: left;
    font-size: 13px;
    font-weight: 500;
}
QPushButton#navBtn:hover {
    background: rgba(108, 79, 214, 0.1);
    color: #d4d4e0;
}
QPushButton#navBtn[active="true"] {
    background: rgba(108, 79, 214, 0.2);
    color: #a78bfa;
    font-weight: 600;
}

/* ── Primary Button ── */
QPushButton#primaryBtn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #7c3aed, stop:1 #6d28d9);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 12px 24px;
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 0.3px;
}
QPushButton#primaryBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #8b5cf6, stop:1 #7c3aed);
}
QPushButton#primaryBtn:pressed {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #6d28d9, stop:1 #5b21b6);
}
QPushButton#primaryBtn:disabled {
    background: #2a2a35;
    color: #555570;
}

/* ── Green Button ── */
QPushButton#greenBtn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #059669, stop:1 #047857);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 12px 24px;
    font-size: 13px;
    font-weight: 600;
}
QPushButton#greenBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #10b981, stop:1 #059669);
}
QPushButton#greenBtn:pressed {
    background: #047857;
}
QPushButton#greenBtn:disabled {
    background: #2a2a35;
    color: #555570;
}

/* ── Ghost Button ── */
QPushButton#ghostBtn {
    background: rgba(255,255,255,0.05);
    color: #888899;
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 8px;
    padding: 7px 16px;
    font-size: 12px;
    font-weight: 500;
}
QPushButton#ghostBtn:hover {
    background: rgba(255,255,255,0.09);
    color: #aaaacc;
    border-color: rgba(255,255,255,0.1);
}

/* ── Danger Ghost ── */
QPushButton#dangerBtn {
    background: rgba(239, 68, 68, 0.08);
    color: #f87171;
    border: 1px solid rgba(239, 68, 68, 0.15);
    border-radius: 8px;
    padding: 7px 16px;
    font-size: 12px;
    font-weight: 500;
}
QPushButton#dangerBtn:hover {
    background: rgba(239, 68, 68, 0.15);
}

/* ── Input Fields ── */
QLineEdit, QTextEdit {
    background: #16161e;
    color: #e8e8ed;
    border: 1.5px solid #2a2a3a;
    border-radius: 10px;
    padding: 10px 14px;
    font-size: 13px;
    selection-background-color: #6c4fd6;
}
QLineEdit:focus, QTextEdit:focus {
    border-color: #6c4fd6;
    background: #18181f;
}
QLineEdit::placeholder {
    color: #444455;
}

/* ── Combo Box ── */
QComboBox {
    background: #16161e;
    color: #e8e8ed;
    border: 1.5px solid #2a2a3a;
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 13px;
    min-width: 80px;
}
QComboBox:hover {
    border-color: #6c4fd6;
}
QComboBox:focus {
    border-color: #7c3aed;
}
QComboBox::drop-down {
    border: none;
    width: 28px;
}
QComboBox::down-arrow {
    image: url(assets/chevron-down.svg);
    width: 14px;
    height: 14px;
    margin-right: 8px;
}
QComboBox QAbstractItemView {
    background: #1e1e2a;
    color: #e8e8ed;
    border: 1px solid #2a2a3a;
    border-radius: 8px;
    selection-background-color: #6c4fd6;
    outline: none;
    padding: 4px;
}

/* ── Progress Bar ── */
QProgressBar {
    background: #1a1a24;
    border: none;
    border-radius: 4px;
    height: 4px;
    text-align: center;
}
QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #7c3aed, stop:1 #a78bfa);
    border-radius: 4px;
}

/* ── Card ── */
QFrame#card {
    background: #13131a;
    border: 1px solid rgba(255,255,255,0.05);
    border-radius: 14px;
}
QFrame#card:hover {
    border-color: rgba(108, 79, 214, 0.2);
}

/* ── Sidebar ── */
QFrame#sidebar {
    background: #0a0a10;
    border-right: 1px solid rgba(255,255,255,0.04);
}

/* ── Header ── */
QFrame#topbar {
    background: rgba(10, 10, 16, 0.95);
    border-bottom: 1px solid rgba(255,255,255,0.05);
}

/* ── Labels ── */
QLabel#pageTitle {
    color: #f0f0f5;
    font-size: 22px;
    font-weight: 700;
    letter-spacing: -0.5px;
}
QLabel#sectionTitle {
    color: #c4b5fd;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 1.2px;
}
QLabel#dimLabel {
    color: #555570;
    font-size: 12px;
}
QLabel#tagLabel {
    color: #a78bfa;
    background: rgba(108, 79, 214, 0.15);
    border-radius: 5px;
    padding: 2px 8px;
    font-size: 11px;
    font-weight: 600;
}
QLabel#tagGreen {
    color: #34d399;
    background: rgba(5, 150, 105, 0.15);
    border-radius: 5px;
    padding: 2px 8px;
    font-size: 11px;
    font-weight: 600;
}

/* ── Status Bar ── */
QFrame#statusBar {
    background: #07070c;
    border-top: 1px solid rgba(255,255,255,0.04);
}

/* ── API Key Entry ── */
QLineEdit#apiKeyEntry {
    background: #111118;
    color: #e8e8ed;
    border: 1.5px solid #222230;
    border-radius: 8px;
    padding: 7px 12px;
    font-size: 12px;
    font-family: "SF Mono", "Fira Code", monospace;
    letter-spacing: 1px;
}
QLineEdit#apiKeyEntry:focus {
    border-color: #6c4fd6;
}
"""


# ──────────────────────────────────────────
#  PERSISTENCE
# ──────────────────────────────────────────
def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE) as f:
            return json.load(f)
    return {"api_key": ""}


def save_config(cfg):
    with open(CONFIG_FILE, "w") as f:
        json.dump(cfg, f, indent=2)


def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE) as f:
            return json.load(f)
    return []


def save_history(h):
    with open(HISTORY_FILE, "w") as f:
        json.dump(h, f, indent=2, ensure_ascii=False)


def add_history(entry):
    h = load_history()
    h.insert(0, entry)
    save_history(h[:100])


# ──────────────────────────────────────────
#  WORKER THREADS
# ──────────────────────────────────────────
class SoraWorker(QThread):
    progress = pyqtSignal(str)
    success = pyqtSignal(dict)
    error = pyqtSignal(str)

    def __init__(self, api_key, prompt, duration, resolution, n):
        super().__init__()
        self.api_key = api_key
        self.prompt = prompt
        self.duration = duration
        self.resolution = resolution
        self.n = n

    def run(self):
        try:
            result = self._call_api()
            self.success.emit(result)
        except Exception as e:
            self.error.emit(str(e))

    def _call_api(self):
        dur_map = {"5s": 5, "10s": 10, "15s": 15, "20s": 20}
        res_map = {
            "480p": (854, 480),
            "720p": (1280, 720),
            "1080p": (1920, 1080),
        }
        w, h = res_map.get(self.resolution, (1280, 720))
        dur = dur_map.get(self.duration, 5)

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": "sora-preview",
            "prompt": self.prompt,
            "n": self.n,
            "duration": dur,
            "width": w,
            "height": h,
        }

        self.progress.emit("Submitting to Sora API...")
        resp = requests.post(
            "https://api.openai.com/v1/video/generations",
            headers=headers,
            json=payload,
            timeout=60,
        )

        if resp.status_code not in (200, 201, 202):
            raise Exception(f"API Error {resp.status_code}: {resp.text}")

        data = resp.json()

        # Direct response with URLs
        if "data" in data and isinstance(data["data"], list):
            for item in data["data"]:
                if item.get("url") or item.get("video_url"):
                    return data

        # Async job — poll
        job_id = data.get("id") or data.get("job_id")
        if not job_id:
            raise Exception(f"Unexpected response:\n{json.dumps(data)[:400]}")

        for i in range(120):
            time.sleep(3)
            elapsed = i * 3
            self.progress.emit(
                f"Processing... {elapsed}s elapsed (job: {job_id[:10]}…)"
            )
            r = requests.get(
                f"https://api.openai.com/v1/video/generations/{job_id}",
                headers=headers,
                timeout=30,
            )
            if r.status_code != 200:
                raise Exception(f"Poll error {r.status_code}: {r.text}")
            pdata = r.json()
            status = pdata.get("status", "")
            if status in ("completed", "succeeded", "done"):
                return pdata
            elif status in ("failed", "error", "cancelled"):
                raise Exception(f"Job {status}: {pdata.get('error', 'Unknown')}")

        raise Exception("Timeout: job did not complete within 6 minutes.")


class DalleWorker(QThread):
    progress = pyqtSignal(str)
    success = pyqtSignal(dict)
    error = pyqtSignal(str)

    def __init__(self, api_key, prompt, model, size, quality, style, n):
        super().__init__()
        self.api_key = api_key
        self.prompt = prompt
        self.model = model
        self.size = size
        self.quality = quality
        self.style = style
        self.n = n

    def run(self):
        try:
            result = self._call_api()
            self.success.emit(result)
        except Exception as e:
            self.error.emit(str(e))

    def _call_api(self):
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "prompt": self.prompt,
            "n": self.n if self.model == "dall-e-2" else 1,
            "size": self.size,
            "response_format": "url",
        }
        if self.model == "dall-e-3":
            payload["quality"] = self.quality
            payload["style"] = self.style

        self.progress.emit("Calling DALL·E API...")
        resp = requests.post(
            "https://api.openai.com/v1/images/generations",
            headers=headers,
            json=payload,
            timeout=60,
        )
        if resp.status_code != 200:
            raise Exception(f"API Error {resp.status_code}: {resp.text}")

        data = resp.json()

        if self.model == "dall-e-3" and self.n > 1:
            urls = [data["data"][0]["url"]]
            for _ in range(self.n - 1):
                self.progress.emit(f"Generating image {len(urls) + 1}/{self.n}...")
                r2 = requests.post(
                    "https://api.openai.com/v1/images/generations",
                    headers=headers,
                    json=payload,
                    timeout=60,
                )
                if r2.status_code == 200:
                    urls.append(r2.json()["data"][0]["url"])
            data = {"data": [{"url": u} for u in urls]}

        return data


class ImageLoader(QThread):
    done = pyqtSignal(QPixmap)

    def __init__(self, url):
        super().__init__()
        self.url = url

    def run(self):
        try:
            req = urllib.request.urlopen(self.url, timeout=20)
            img_data = req.read()
            img = QImage.fromData(img_data)
            if not img.isNull():
                pix = QPixmap.fromImage(img)
                pix = pix.scaledToWidth(
                    min(520, pix.width()), Qt.TransformationMode.SmoothTransformation
                )
                self.done.emit(pix)
        except Exception:
            pass


# ──────────────────────────────────────────
#  REUSABLE COMPONENTS
# ──────────────────────────────────────────
def make_label(text, obj_name=None, parent=None):
    lbl = QLabel(text, parent)
    if obj_name:
        lbl.setObjectName(obj_name)
    return lbl


def make_separator():
    line = QFrame()
    line.setFrameShape(QFrame.Shape.HLine)
    line.setStyleSheet(
        "background: rgba(255,255,255,0.05); max-height: 1px; border: none;"
    )
    return line


def card_widget(parent=None):
    f = QFrame(parent)
    f.setObjectName("card")
    return f


# ──────────────────────────────────────────
#  SIDEBAR
# ──────────────────────────────────────────
class Sidebar(QFrame):
    nav_changed = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setFixedWidth(220)
        self._active = 0
        self._btns = []
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 32, 16, 24)
        layout.setSpacing(6)

        # Logo
        logo_row = QHBoxLayout()
        dot = QLabel("●")
        dot.setStyleSheet("color: #7c3aed; font-size: 18px;")
        logo_lbl = QLabel("OpenAI Studio")
        logo_lbl.setStyleSheet(
            "color: #ffffff; font-size: 16px; font-weight: 800; letter-spacing: -0.5px;"
        )
        logo_row.addWidget(dot)
        logo_row.addWidget(logo_lbl)
        logo_row.addStretch()
        layout.addLayout(logo_row)
        layout.addSpacing(4)

        version = QLabel("v2.1")
        version.setObjectName("dimLabel")
        version.setStyleSheet("color: #666680; font-size: 11px; padding-left: 2px;")
        layout.addWidget(version)
        layout.addSpacing(32)

        nav_label = QLabel("MENU")
        nav_label.setObjectName("sectionTitle")
        layout.addWidget(nav_label)
        layout.addSpacing(8)

        items = [
            ("Video Generation", 0, "assets/video.svg"),
            ("Image Generation", 1, "assets/image.svg"),
            ("Activity History", 2, "assets/clock.svg"),
        ]
        for text, idx, icon_path in items:
            btn = QPushButton(text)
            btn.setObjectName("navBtn")
            btn.setIcon(QIcon(icon_path))
            btn.setIconSize(QSize(18, 18))
            btn.setStyleSheet("text-align: left; padding: 12px 14px;")
            btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            btn.clicked.connect(lambda checked, i=idx: self._on_nav(i))
            self._btns.append(btn)
            layout.addWidget(btn)

        layout.addStretch()

        # API Key section label
        key_label = QLabel("OPENAI KEY")
        key_label.setObjectName("sectionTitle")
        layout.addWidget(key_label)
        layout.addSpacing(8)

        self.key_input = QLineEdit()
        self.key_input.setObjectName("apiKeyEntry")
        self.key_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.key_input.setPlaceholderText("sk-…")
        self.key_input.textChanged.connect(self._reset_validation)
        layout.addWidget(self.key_input)
        layout.addSpacing(8)

        # Status & Action row
        status_row = QHBoxLayout()

        # Indicator Dot
        self.key_status_icon = QLabel()
        self.key_status_icon.setFixedSize(8, 8)
        self.key_status_icon.setStyleSheet("background: #444455; border-radius: 4px;")
        status_row.addWidget(self.key_status_icon)

        self.key_status_text = QLabel("Not checked")
        self.key_status_text.setStyleSheet("color: #666680; font-size: 11px;")
        status_row.addWidget(self.key_status_text)

        status_row.addStretch()

        validate_btn = QPushButton("Check")
        validate_btn.setObjectName("ghostBtn")
        validate_btn.setFixedHeight(24)
        validate_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        validate_btn.clicked.connect(self._validate_key)
        self._validate_btn = validate_btn
        status_row.addWidget(validate_btn)

        layout.addLayout(status_row)
        layout.addSpacing(16)

        self._set_active(0)

    def _reset_validation(self):
        self.key_status_icon.setStyleSheet("background: #fbbf24; border-radius: 4px;")
        self.key_status_text.setStyleSheet("color: #fbbf24; font-size: 11px;")
        self.key_status_text.setText("Unsaved/Unverified")

    def _validate_key(self):
        key = self.key_input.text().strip()
        if not key:
            self.key_status_icon.setStyleSheet(
                "background: #ef4444; border-radius: 4px;"
            )
            self.key_status_text.setStyleSheet("color: #ef4444; font-size: 11px;")
            self.key_status_text.setText("Empty key")
            return

        self._validate_btn.setText("…")
        self._validate_btn.setEnabled(False)
        self.key_status_text.setText("Checking…")
        self.key_status_icon.setStyleSheet("background: #fbbf24; border-radius: 4px;")

        def _run_val():
            try:
                r = requests.get(
                    "https://api.openai.com/v1/models",
                    headers={"Authorization": f"Bearer {key}"},
                    timeout=5,
                )
                if r.status_code == 200:
                    self._set_valid(True)
                    # Save automatically if valid
                    cfg = load_config()
                    cfg["api_key"] = key
                    save_config(cfg)
                else:
                    self._set_valid(False)
            except Exception:
                self._set_valid(False)

            # Reset button state
            # (In Qt you should use signals to update UI from thread, but for this quick demo using after/timer or just running it knowing it blocks slightly. A proper QThread is better, let's just do inline here for simplicity since it's 1 req, but we wrap it in a thread and use QMetaObject.invokeMethod)

        # Proper threading
        class ValThread(QThread):
            done = pyqtSignal(bool)

            def run(self):
                try:
                    r = requests.get(
                        "https://api.openai.com/v1/models",
                        headers={"Authorization": f"Bearer {key}"},
                        timeout=8,
                    )
                    self.done.emit(r.status_code == 200)
                except:
                    self.done.emit(False)

        self.val_thread = ValThread()
        self.val_thread.done.connect(self._handle_validation_result)
        self.val_thread.start()

    def _handle_validation_result(self, is_valid):
        self._validate_btn.setText("Check")
        self._validate_btn.setEnabled(True)
        if is_valid:
            self.key_status_icon.setStyleSheet(
                "background: #10b981; border-radius: 4px; border: 2px solid rgba(16, 185, 129, 0.3);"
            )
            self.key_status_text.setStyleSheet(
                "color: #10b981; font-size: 11px; font-weight: 500;"
            )
            self.key_status_text.setText("Valid & Saved")

            cfg = load_config()
            cfg["api_key"] = self.key_input.text().strip()
            save_config(cfg)
        else:
            self.key_status_icon.setStyleSheet(
                "background: #ef4444; border-radius: 4px;"
            )
            self.key_status_text.setStyleSheet("color: #ef4444; font-size: 11px;")
            self.key_status_text.setText("Invalid key")

    def _on_nav(self, idx):
        self._set_active(idx)
        self.nav_changed.emit(idx)

    def _set_active(self, idx):
        self._active = idx
        for i, btn in enumerate(self._btns):
            btn.setProperty("active", "true" if i == idx else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def _toggle_key(self):
        if self.key_input.echoMode() == QLineEdit.EchoMode.Password:
            self.key_input.setEchoMode(QLineEdit.EchoMode.Normal)
            self._show_btn.setText("Hide")
        else:
            self.key_input.setEchoMode(QLineEdit.EchoMode.Password)
            self._show_btn.setText("Show")

    def _save_key(self):
        cfg = load_config()
        cfg["api_key"] = self.key_input.text().strip()
        save_config(cfg)
        self._save_btn.setText("Saved ✓")
        QTimer.singleShot(2000, lambda: self._save_btn.setText("Save"))

    def get_api_key(self):
        return self.key_input.text().strip()

    def set_api_key(self, key):
        self.key_input.setText(key)
        if key:
            self._validate_key()


# ──────────────────────────────────────────
#  SORA PAGE
# ──────────────────────────────────────────
class SoraPage(QWidget):
    status_signal = pyqtSignal(str, str)

    def __init__(self, get_key_fn, parent=None):
        super().__init__(parent)
        self.get_key = get_key_fn
        self._worker = None
        self._build()

    def _build(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Left config panel ──
        left_scroll = QScrollArea()
        left_scroll.setWidgetResizable(True)
        left_scroll.setFixedWidth(360)
        left_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        left_scroll.setStyleSheet(
            "background: #0a0a12; border-right: 1px solid rgba(255,255,255,0.04);"
        )

        left_inner = QWidget()
        left_inner.setStyleSheet("background: #0a0a12;")
        lv = QVBoxLayout(left_inner)
        lv.setContentsMargins(24, 28, 24, 28)
        lv.setSpacing(0)
        left_scroll.setWidget(left_inner)

        # Title
        title = QLabel("Sora Video")
        title.setObjectName("pageTitle")
        lv.addWidget(title)

        sub = QLabel("Generate AI videos from text prompts")
        sub.setObjectName("dimLabel")
        sub.setStyleSheet("color: #555570; font-size: 12px; margin-top: 4px;")
        lv.addWidget(sub)
        lv.addSpacing(28)

        # Prompt
        prompt_lbl = QLabel("PROMPT")
        prompt_lbl.setObjectName("sectionTitle")
        lv.addWidget(prompt_lbl)
        lv.addSpacing(8)

        self.prompt_input = QTextEdit()
        self.prompt_input.setPlaceholderText(
            "Describe your video... e.g. A cinematic drone shot flying over a misty mountain forest at golden hour"
        )
        self.prompt_input.setFixedHeight(130)
        self.prompt_input.setStyleSheet("""
            QTextEdit {
                background: #0e0e17;
                border: 1.5px solid #1e1e2e;
                border-radius: 12px;
                padding: 12px 14px;
                font-size: 13px;
                line-height: 1.5;
                color: #d4d4e0;
            }
            QTextEdit:focus { border-color: #6c4fd6; }
        """)
        lv.addWidget(self.prompt_input)
        lv.addSpacing(20)

        # Settings
        settings_lbl = QLabel("SETTINGS")
        settings_lbl.setObjectName("sectionTitle")
        lv.addWidget(settings_lbl)
        lv.addSpacing(10)

        grid_w = QWidget()
        grid_w.setStyleSheet("background: transparent;")
        grid = QVBoxLayout(grid_w)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(12)

        row1 = QHBoxLayout()
        row1.setSpacing(12)
        row1.addWidget(
            self._setting_group(
                "Duration", ["5s", "10s", "15s", "20s"], "duration_combo"
            )
        )
        row1.addWidget(
            self._setting_group(
                "Resolution", SORA_RESOLUTIONS, "res_combo", default="720p"
            )
        )
        grid.addLayout(row1)

        row2 = QHBoxLayout()
        row2.addWidget(self._setting_group("# Videos", ["1", "2", "3", "4"], "n_combo"))
        row2.addStretch()
        grid.addLayout(row2)

        lv.addWidget(grid_w)
        lv.addSpacing(24)

        # Progress area
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)
        self.progress_bar.setFixedHeight(4)
        self.progress_bar.setVisible(False)
        lv.addWidget(self.progress_bar)

        self.progress_label = QLabel("")
        self.progress_label.setObjectName("dimLabel")
        self.progress_label.setStyleSheet(
            "color: #6c4fd6; font-size: 11px; margin-top: 4px;"
        )
        self.progress_label.setVisible(False)
        lv.addWidget(self.progress_label)
        lv.addSpacing(16)

        # Generate button
        self.gen_btn = QPushButton("  Generate Video")
        self.gen_btn.setObjectName("primaryBtn")
        self.gen_btn.setFixedHeight(46)
        self.gen_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.gen_btn.clicked.connect(self._generate)
        lv.addWidget(self.gen_btn)
        lv.addStretch()

        root.addWidget(left_scroll)

        # ── Right output panel ──
        right = QWidget()
        right.setStyleSheet("background: #0d0d0f;")
        rv = QVBoxLayout(right)
        rv.setContentsMargins(28, 28, 28, 28)
        rv.setSpacing(0)

        out_hdr = QHBoxLayout()
        out_title = QLabel("Output")
        out_title.setObjectName("pageTitle")
        out_hdr.addWidget(out_title)
        out_hdr.addStretch()
        rv.addLayout(out_hdr)
        rv.addSpacing(16)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("background: transparent; border: none;")
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.output_widget = QWidget()
        self.output_widget.setStyleSheet("background: transparent;")
        self.output_layout = QVBoxLayout(self.output_widget)
        self.output_layout.setContentsMargins(0, 0, 0, 0)
        self.output_layout.setSpacing(12)

        self.placeholder_lbl = QLabel("Your generated videos will appear here")
        self.placeholder_lbl.setObjectName("dimLabel")
        self.placeholder_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.placeholder_lbl.setStyleSheet(
            "color: #333345; font-size: 14px; margin-top: 80px;"
        )
        self.output_layout.addWidget(self.placeholder_lbl)
        self.output_layout.addStretch()

        scroll.setWidget(self.output_widget)
        rv.addWidget(scroll)
        root.addWidget(right)

    def _setting_group(self, label, values, attr_name, default=None):
        w = QWidget()
        w.setStyleSheet("background: transparent;")
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(6)

        lbl = QLabel(label)
        lbl.setStyleSheet(
            "color: #666680; font-size: 11px; font-weight: 600; letter-spacing: 0.5px;"
        )
        v.addWidget(lbl)

        combo = QComboBox()
        combo.addItems(values)
        if default and default in values:
            combo.setCurrentText(default)
        v.addWidget(combo)

        setattr(self, attr_name, combo)
        return w

    def _generate(self):
        key = self.get_key()
        if not key:
            QMessageBox.warning(
                self, "No API Key", "Please enter your OpenAI API key in the sidebar."
            )
            return
        prompt = self.prompt_input.toPlainText().strip()
        if not prompt:
            QMessageBox.warning(self, "Empty Prompt", "Please enter a prompt.")
            return

        self.gen_btn.setEnabled(False)
        self.gen_btn.setText("  Generating…")
        self.progress_bar.setVisible(True)
        self.progress_label.setVisible(True)
        self.progress_label.setText("Initializing…")

        self._worker = SoraWorker(
            key,
            prompt,
            self.duration_combo.currentText(),
            self.res_combo.currentText(),
            int(self.n_combo.currentText()),
        )
        self._worker.progress.connect(self._on_progress)
        self._worker.success.connect(self._on_success)
        self._worker.error.connect(self._on_error)
        self._worker.start()

        self.status_signal.emit("Generating video… this may take a while.", "purple")

    def _on_progress(self, msg):
        self.progress_label.setText(msg)

    def _on_success(self, data):
        self.gen_btn.setEnabled(True)
        self.gen_btn.setText("  Generate Video")
        self.progress_bar.setVisible(False)
        self.progress_label.setVisible(False)

        urls = []
        for src in (data.get("data", []), data.get("output", [])):
            for item in src if isinstance(src, list) else [src]:
                u = item.get("url") or item.get("video_url")
                if u:
                    urls.append(u)
        if not urls:
            u = data.get("url") or data.get("video_url")
            if u:
                urls.append(u)

        if not urls:
            QMessageBox.information(
                self, "Done", f"Video generated!\n\n{json.dumps(data)[:400]}"
            )
            self.status_signal.emit("Done — but no URL in response.", "yellow")
            return

        self.placeholder_lbl.setVisible(False)
        prompt_text = self.prompt_input.toPlainText().strip()[:80]
        ts = datetime.now().strftime("%b %d, %H:%M")

        for url in urls:
            self._add_video_card(url, prompt_text, ts)
            add_history(
                {
                    "type": "video",
                    "url": url,
                    "prompt": prompt_text,
                    "timestamp": datetime.now().isoformat(),
                    "settings": {
                        "duration": self.duration_combo.currentText(),
                        "resolution": self.res_combo.currentText(),
                    },
                }
            )

        self.status_signal.emit("Video generated successfully!", "green")

    def _on_error(self, msg):
        self.gen_btn.setEnabled(True)
        self.gen_btn.setText("  Generate Video")
        self.progress_bar.setVisible(False)
        self.progress_label.setVisible(False)
        self.status_signal.emit(f"Error: {msg[:80]}", "red")
        QMessageBox.critical(self, "Generation Failed", msg)

    def _add_video_card(self, url, prompt, ts):
        card = card_widget()
        card.setStyleSheet("""
            QFrame#card {
                background: #10101a;
                border: 1px solid rgba(108, 79, 214, 0.2);
                border-radius: 14px;
            }
        """)
        cv = QVBoxLayout(card)
        cv.setContentsMargins(18, 16, 18, 16)
        cv.setSpacing(10)

        # Header row
        hdr = QHBoxLayout()
        tag = QLabel("VIDEO")
        tag.setObjectName("tagLabel")
        ts_lbl = QLabel(ts)
        ts_lbl.setObjectName("dimLabel")
        ts_lbl.setStyleSheet("color: #444455; font-size: 11px;")
        hdr.addWidget(tag)
        hdr.addStretch()
        hdr.addWidget(ts_lbl)
        cv.addLayout(hdr)

        # Prompt preview
        p_lbl = QLabel(prompt)
        p_lbl.setWordWrap(True)
        p_lbl.setStyleSheet("color: #c4c4d4; font-size: 12px; line-height: 1.5;")
        cv.addWidget(p_lbl)

        cv.addWidget(make_separator())

        # URL
        url_lbl = QLabel(url[:72] + "…" if len(url) > 72 else url)
        url_lbl.setStyleSheet(
            "color: #6c4fd6; font-size: 11px; font-family: monospace;"
        )
        url_lbl.setWordWrap(True)
        cv.addWidget(url_lbl)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        open_btn = QPushButton("Open in Browser")
        open_btn.setObjectName("primaryBtn")
        open_btn.setFixedHeight(34)
        open_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        open_btn.setStyleSheet("""
            QPushButton#primaryBtn { padding: 6px 16px; font-size: 12px; border-radius: 8px; }
        """)
        open_btn.clicked.connect(lambda: webbrowser.open(url))

        dl_btn = QPushButton("Download")
        dl_btn.setObjectName("ghostBtn")
        dl_btn.setFixedHeight(34)
        dl_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        dl_btn.clicked.connect(lambda: self._download(url))

        btn_row.addWidget(open_btn)
        btn_row.addWidget(dl_btn)
        btn_row.addStretch()
        cv.addLayout(btn_row)

        self.output_layout.insertWidget(0, card)

    def _download(self, url):
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Video",
            os.path.join(OUTPUT_DIR, f"sora_{int(time.time())}.mp4"),
            "MP4 Video (*.mp4)",
        )
        if not path:
            return

        def dl():
            try:
                urllib.request.urlretrieve(url, path)
                self.status_signal.emit(
                    f"Downloaded: {os.path.basename(path)}", "green"
                )
            except Exception as e:
                self.status_signal.emit(f"Download failed: {e}", "red")

        threading.Thread(target=dl, daemon=True).start()


# ──────────────────────────────────────────
#  DALL·E PAGE
# ──────────────────────────────────────────
class DallePage(QWidget):
    status_signal = pyqtSignal(str, str)

    def __init__(self, get_key_fn, parent=None):
        super().__init__(parent)
        self.get_key = get_key_fn
        self._worker = None
        self._img_loaders = []
        self._build()

    def _build(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Left config panel ──
        left_scroll = QScrollArea()
        left_scroll.setWidgetResizable(True)
        left_scroll.setFixedWidth(360)
        left_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        left_scroll.setStyleSheet(
            "background: #0a0a12; border-right: 1px solid rgba(255,255,255,0.04);"
        )

        left_inner = QWidget()
        left_inner.setStyleSheet("background: #0a0a12;")
        lv = QVBoxLayout(left_inner)
        lv.setContentsMargins(24, 28, 24, 28)
        lv.setSpacing(0)
        left_scroll.setWidget(left_inner)

        title = QLabel("DALL·E Image")
        title.setObjectName("pageTitle")
        lv.addWidget(title)

        sub = QLabel("Generate AI images from text prompts")
        sub.setStyleSheet("color: #555570; font-size: 12px; margin-top: 4px;")
        lv.addWidget(sub)
        lv.addSpacing(28)

        prompt_lbl = QLabel("PROMPT")
        prompt_lbl.setObjectName("sectionTitle")
        lv.addWidget(prompt_lbl)
        lv.addSpacing(8)

        self.prompt_input = QTextEdit()
        self.prompt_input.setPlaceholderText(
            "Describe your image… e.g. A futuristic city at night with neon lights, cyberpunk aesthetic, highly detailed"
        )
        self.prompt_input.setFixedHeight(130)
        self.prompt_input.setStyleSheet("""
            QTextEdit {
                background: #0e0e17;
                border: 1.5px solid #1e1e2e;
                border-radius: 12px;
                padding: 12px 14px;
                font-size: 13px;
                line-height: 1.5;
                color: #d4d4e0;
            }
            QTextEdit:focus { border-color: #059669; }
        """)
        lv.addWidget(self.prompt_input)
        lv.addSpacing(20)

        settings_lbl = QLabel("SETTINGS")
        settings_lbl.setObjectName("sectionTitle")
        lv.addWidget(settings_lbl)
        lv.addSpacing(10)

        grid_w = QWidget()
        grid_w.setStyleSheet("background: transparent;")
        grid = QVBoxLayout(grid_w)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(12)

        row1 = QHBoxLayout()
        row1.setSpacing(12)
        row1.addWidget(self._sg("Model", DALLE_MODELS, "model_combo"))
        row1.addWidget(self._sg("Size", DALLE_SIZES, "size_combo"))
        grid.addLayout(row1)

        row2 = QHBoxLayout()
        row2.setSpacing(12)
        row2.addWidget(self._sg("Quality", DALLE_QUALITY, "quality_combo"))
        row2.addWidget(self._sg("Style", DALLE_STYLE, "style_combo"))
        grid.addLayout(row2)

        row3 = QHBoxLayout()
        row3.addWidget(self._sg("# Images", ["1", "2", "3", "4"], "n_combo"))
        row3.addStretch()
        grid.addLayout(row3)

        lv.addWidget(grid_w)
        lv.addSpacing(24)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)
        self.progress_bar.setFixedHeight(4)
        self.progress_bar.setStyleSheet("""
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #059669, stop:1 #34d399);
            }
        """)
        self.progress_bar.setVisible(False)
        lv.addWidget(self.progress_bar)

        self.progress_label = QLabel("")
        self.progress_label.setStyleSheet(
            "color: #059669; font-size: 11px; margin-top: 4px;"
        )
        self.progress_label.setVisible(False)
        lv.addWidget(self.progress_label)
        lv.addSpacing(16)

        self.gen_btn = QPushButton("  Generate Image")
        self.gen_btn.setObjectName("greenBtn")
        self.gen_btn.setFixedHeight(46)
        self.gen_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.gen_btn.clicked.connect(self._generate)
        lv.addWidget(self.gen_btn)
        lv.addStretch()

        root.addWidget(left_scroll)

        # ── Right output panel ──
        right = QWidget()
        right.setStyleSheet("background: #0d0d0f;")
        rv = QVBoxLayout(right)
        rv.setContentsMargins(28, 28, 28, 28)
        rv.setSpacing(0)

        out_title = QLabel("Preview")
        out_title.setObjectName("pageTitle")
        rv.addWidget(out_title)
        rv.addSpacing(16)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("background: transparent; border: none;")
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.output_widget = QWidget()
        self.output_widget.setStyleSheet("background: transparent;")
        self.output_layout = QVBoxLayout(self.output_widget)
        self.output_layout.setContentsMargins(0, 0, 0, 0)
        self.output_layout.setSpacing(16)

        self.placeholder_lbl = QLabel("Your generated images will appear here")
        self.placeholder_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.placeholder_lbl.setStyleSheet(
            "color: #333345; font-size: 14px; margin-top: 80px;"
        )
        self.output_layout.addWidget(self.placeholder_lbl)
        self.output_layout.addStretch()

        scroll.setWidget(self.output_widget)
        rv.addWidget(scroll)
        root.addWidget(right)

    def _sg(self, label, values, attr_name, default=None):
        w = QWidget()
        w.setStyleSheet("background: transparent;")
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(6)

        lbl = QLabel(label)
        lbl.setStyleSheet(
            "color: #666680; font-size: 11px; font-weight: 600; letter-spacing: 0.5px;"
        )
        v.addWidget(lbl)

        combo = QComboBox()
        combo.addItems(values)
        if default and default in values:
            combo.setCurrentText(default)
        v.addWidget(combo)

        setattr(self, attr_name, combo)
        return w

    def _generate(self):
        key = self.get_key()
        if not key:
            QMessageBox.warning(
                self, "No API Key", "Please enter your OpenAI API key in the sidebar."
            )
            return
        prompt = self.prompt_input.toPlainText().strip()
        if not prompt:
            QMessageBox.warning(self, "Empty Prompt", "Please enter a prompt.")
            return

        self.gen_btn.setEnabled(False)
        self.gen_btn.setText("  Generating…")
        self.progress_bar.setVisible(True)
        self.progress_label.setVisible(True)
        self.progress_label.setText("Calling DALL·E API…")

        self._worker = DalleWorker(
            key,
            prompt,
            self.model_combo.currentText(),
            self.size_combo.currentText(),
            self.quality_combo.currentText(),
            self.style_combo.currentText(),
            int(self.n_combo.currentText()),
        )
        self._worker.progress.connect(self._on_progress)
        self._worker.success.connect(self._on_success)
        self._worker.error.connect(self._on_error)
        self._worker.start()

        self.status_signal.emit("Generating image…", "purple")

    def _on_progress(self, msg):
        self.progress_label.setText(msg)

    def _on_success(self, data):
        self.gen_btn.setEnabled(True)
        self.gen_btn.setText("  Generate Image")
        self.progress_bar.setVisible(False)
        self.progress_label.setVisible(False)

        urls = [item.get("url") for item in data.get("data", []) if item.get("url")]
        if not urls:
            QMessageBox.information(
                self, "Done", "Image generated but no URL returned."
            )
            return

        self.placeholder_lbl.setVisible(False)
        prompt_text = self.prompt_input.toPlainText().strip()[:80]
        ts = datetime.now().strftime("%b %d, %H:%M")

        for url in urls:
            self._add_image_card(url, prompt_text, ts)
            add_history(
                {
                    "type": "image",
                    "url": url,
                    "prompt": prompt_text,
                    "timestamp": datetime.now().isoformat(),
                    "settings": {
                        "model": self.model_combo.currentText(),
                        "size": self.size_combo.currentText(),
                        "quality": self.quality_combo.currentText(),
                        "style": self.style_combo.currentText(),
                    },
                }
            )

        self.status_signal.emit("Image generated successfully!", "green")

    def _on_error(self, msg):
        self.gen_btn.setEnabled(True)
        self.gen_btn.setText("  Generate Image")
        self.progress_bar.setVisible(False)
        self.progress_label.setVisible(False)
        self.status_signal.emit(f"Error: {msg[:80]}", "red")
        QMessageBox.critical(self, "Generation Failed", msg)

    def _add_image_card(self, url, prompt, ts):
        card = card_widget()
        card.setStyleSheet("""
            QFrame#card {
                background: #0f0f19;
                border: 1px solid rgba(5, 150, 105, 0.2);
                border-radius: 14px;
            }
        """)
        cv = QVBoxLayout(card)
        cv.setContentsMargins(18, 16, 18, 16)
        cv.setSpacing(10)

        hdr = QHBoxLayout()
        tag = QLabel("IMAGE")
        tag.setObjectName("tagGreen")
        ts_lbl = QLabel(ts)
        ts_lbl.setStyleSheet("color: #444455; font-size: 11px;")
        hdr.addWidget(tag)
        hdr.addStretch()
        hdr.addWidget(ts_lbl)
        cv.addLayout(hdr)

        p_lbl = QLabel(prompt)
        p_lbl.setWordWrap(True)
        p_lbl.setStyleSheet("color: #c4c4d4; font-size: 12px;")
        cv.addWidget(p_lbl)

        # Image preview
        img_lbl = QLabel("Loading preview…")
        img_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        img_lbl.setStyleSheet("""
            color: #333345; font-size: 12px;
            background: #0a0a14;
            border-radius: 10px;
            min-height: 80px;
        """)
        img_lbl.setMinimumHeight(80)
        cv.addWidget(img_lbl)

        loader = ImageLoader(url)
        loader.done.connect(lambda pix, lbl=img_lbl: self._set_preview(pix, lbl))
        loader.start()
        self._img_loaders.append(loader)

        cv.addWidget(make_separator())

        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        open_btn = QPushButton("Open in Browser")
        open_btn.setObjectName("greenBtn")
        open_btn.setFixedHeight(34)
        open_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        open_btn.setStyleSheet("""
            QPushButton#greenBtn { padding: 6px 16px; font-size: 12px; border-radius: 8px; }
        """)
        open_btn.clicked.connect(lambda: webbrowser.open(url))

        save_btn = QPushButton("Save Image")
        save_btn.setObjectName("ghostBtn")
        save_btn.setFixedHeight(34)
        save_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        save_btn.clicked.connect(lambda: self._save_image(url))

        btn_row.addWidget(open_btn)
        btn_row.addWidget(save_btn)
        btn_row.addStretch()
        cv.addLayout(btn_row)

        self.output_layout.insertWidget(0, card)

    def _set_preview(self, pix, label):
        label.setPixmap(pix)
        label.setStyleSheet("border-radius: 10px; background: #0a0a14;")

    def _save_image(self, url):
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Image",
            os.path.join(OUTPUT_DIR, f"dalle_{int(time.time())}.png"),
            "PNG Image (*.png);;JPEG (*.jpg)",
        )
        if not path:
            return

        def dl():
            try:
                urllib.request.urlretrieve(url, path)
                self.status_signal.emit(f"Saved: {os.path.basename(path)}", "green")
            except Exception as e:
                self.status_signal.emit(f"Save failed: {e}", "red")

        threading.Thread(target=dl, daemon=True).start()


# ──────────────────────────────────────────
#  HISTORY PAGE
# ──────────────────────────────────────────
class HistoryPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build()
        self.refresh()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(32, 28, 32, 28)
        root.setSpacing(0)

        # Header
        hdr = QHBoxLayout()
        title = QLabel("History")
        title.setObjectName("pageTitle")
        hdr.addWidget(title)
        hdr.addStretch()

        ref_btn = QPushButton("Refresh")
        ref_btn.setObjectName("ghostBtn")
        ref_btn.setFixedHeight(32)
        ref_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        ref_btn.clicked.connect(self.refresh)

        clear_btn = QPushButton("Clear All")
        clear_btn.setObjectName("dangerBtn")
        clear_btn.setFixedHeight(32)
        clear_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        clear_btn.clicked.connect(self._clear)

        hdr.addWidget(ref_btn)
        hdr.addSpacing(8)
        hdr.addWidget(clear_btn)
        root.addLayout(hdr)
        root.addSpacing(6)

        self.count_lbl = QLabel("")
        self.count_lbl.setStyleSheet("color: #444455; font-size: 12px;")
        root.addWidget(self.count_lbl)
        root.addSpacing(16)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("background: transparent; border: none;")

        self.list_widget = QWidget()
        self.list_widget.setStyleSheet("background: transparent;")
        self.list_layout = QVBoxLayout(self.list_widget)
        self.list_layout.setContentsMargins(0, 0, 0, 0)
        self.list_layout.setSpacing(8)

        scroll.setWidget(self.list_widget)
        root.addWidget(scroll)

    def refresh(self):
        # Clear existing
        while self.list_layout.count():
            item = self.list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        history = load_history()
        self.count_lbl.setText(f"{len(history)} items")

        if not history:
            empty = QLabel("No history yet. Generate something first!")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setStyleSheet("color: #333345; font-size: 14px; margin-top: 60px;")
            self.list_layout.addWidget(empty)
            self.list_layout.addStretch()
            return

        for entry in history:
            self.list_layout.addWidget(self._make_entry(entry))

        self.list_layout.addStretch()

    def _make_entry(self, entry):
        card = card_widget()
        is_video = entry.get("type") == "video"

        card.setStyleSheet(f"""
            QFrame#card {{
                background: #10101a;
                border: 1px solid {"rgba(108, 79, 214, 0.15)" if is_video else "rgba(5, 150, 105, 0.15)"};
                border-radius: 12px;
            }}
            QFrame#card:hover {{
                border-color: {"rgba(108, 79, 214, 0.35)" if is_video else "rgba(5, 150, 105, 0.35)"};
            }}
        """)

        cv = QHBoxLayout(card)
        cv.setContentsMargins(16, 12, 16, 12)
        cv.setSpacing(14)

        # Type indicator strip
        strip = QFrame()
        strip.setFixedWidth(3)
        strip.setStyleSheet(f"""
            background: {"#7c3aed" if is_video else "#059669"};
            border-radius: 2px;
        """)
        cv.addWidget(strip)

        info = QVBoxLayout()
        info.setSpacing(4)

        top_row = QHBoxLayout()
        tag_text = "VIDEO" if is_video else "IMAGE"
        tag = QLabel(f" {tag_text} ")
        tag.setObjectName("tagLabel" if is_video else "tagGreen")
        tag.setStyleSheet(f"""
            color: {"#a78bfa" if is_video else "#34d399"};
            background: {"rgba(108, 79, 214, 0.15)" if is_video else "rgba(5, 150, 105, 0.15)"};
            border-radius: 4px;
            padding: 2px 8px;
            font-size: 10px;
            font-weight: 700;
            letter-spacing: 0.5px;
        """)
        ts_raw = entry.get("timestamp", "")[:16].replace("T", " ")
        ts_lbl = QLabel(ts_raw)
        ts_lbl.setStyleSheet("color: #444455; font-size: 11px;")
        top_row.addWidget(tag)
        top_row.addSpacing(8)
        top_row.addWidget(ts_lbl)
        top_row.addStretch()
        info.addLayout(top_row)

        prompt = QLabel(entry.get("prompt", ""))
        prompt.setWordWrap(True)
        prompt.setStyleSheet("color: #c4c4d4; font-size: 12px;")
        info.addWidget(prompt)

        url = entry.get("url", "")
        if url:
            url_lbl = QLabel(url[:90] + "…" if len(url) > 90 else url)
            url_lbl.setStyleSheet(
                f"color: {'#6c4fd6' if is_video else '#059669'}; font-size: 11px; font-family: monospace;"
            )
            info.addWidget(url_lbl)

        cv.addLayout(info)
        cv.addStretch()

        open_btn = QPushButton("Open")
        open_btn.setObjectName("ghostBtn")
        open_btn.setFixedSize(60, 28)
        open_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        if url:
            open_btn.clicked.connect(lambda: webbrowser.open(url))
        cv.addWidget(open_btn)

        return card

    def _clear(self):
        reply = QMessageBox.question(
            self,
            "Clear History",
            "Are you sure you want to delete all history?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            save_history([])
            self.refresh()


# ──────────────────────────────────────────
#  STATUS BAR
# ──────────────────────────────────────────
class StatusBar(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("statusBar")
        self.setFixedHeight(30)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 0, 16, 0)

        self.dot = QLabel("●")
        self.dot.setStyleSheet("color: #444455; font-size: 10px;")
        self.msg = QLabel("Ready")
        self.msg.setStyleSheet("color: #555570; font-size: 11px;")

        layout.addWidget(self.dot)
        layout.addSpacing(6)
        layout.addWidget(self.msg)
        layout.addStretch()

        ver = QLabel("OpenAI Studio v2.0")
        ver.setStyleSheet("color: #2a2a3a; font-size: 10px;")
        layout.addWidget(ver)

    def set_status(self, msg, color="gray"):
        colors = {
            "green": ("#4ade80", "#333"),
            "red": ("#f87171", "#333"),
            "yellow": ("#fbbf24", "#333"),
            "purple": ("#a78bfa", "#333"),
            "gray": ("#555570", "#444455"),
        }
        fg, dot = colors.get(color, colors["gray"])
        self.msg.setStyleSheet(f"color: {fg}; font-size: 11px;")
        self.dot.setStyleSheet(f"color: {fg}; font-size: 10px;")
        self.msg.setText(msg)

        QTimer.singleShot(8000, lambda: self.set_status("Ready", "gray"))


# ──────────────────────────────────────────
#  MAIN WINDOW
# ──────────────────────────────────────────
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("OpenAI Studio")
        self.setMinimumSize(1100, 700)
        self.resize(1200, 780)

        cfg = load_config()

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Body (sidebar + pages)
        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)

        # Sidebar
        self.sidebar = Sidebar()
        self.sidebar.set_api_key(cfg.get("api_key", ""))
        self.sidebar.nav_changed.connect(self._switch_page)
        body.addWidget(self.sidebar)

        # Page stack
        self.stack = QStackedWidget()
        self.stack.setStyleSheet("background: #0d0d0f;")

        self.sora_page = SoraPage(self.sidebar.get_api_key)
        self.dalle_page = DallePage(self.sidebar.get_api_key)
        self.history_page = HistoryPage()

        self.sora_page.status_signal.connect(self._on_status)
        self.dalle_page.status_signal.connect(self._on_status)

        self.stack.addWidget(self.sora_page)
        self.stack.addWidget(self.dalle_page)
        self.stack.addWidget(self.history_page)

        body.addWidget(self.stack)

        body_widget = QWidget()
        body_widget.setLayout(body)
        main_layout.addWidget(body_widget)

        # Status bar
        self.status_bar = StatusBar()
        self.status_bar.set_status("Ready", "gray")
        main_layout.addWidget(self.status_bar)

        # Hook history refresh when switching to tab 2
        self.stack.currentChanged.connect(self._on_page_change)

    def _switch_page(self, idx):
        self.stack.setCurrentIndex(idx)

    def _on_page_change(self, idx):
        if idx == 2:
            self.history_page.refresh()

    def _on_status(self, msg, color):
        self.status_bar.set_status(msg, color)

    def closeEvent(self, event):
        cfg = load_config()
        cfg["api_key"] = self.sidebar.get_api_key()
        save_config(cfg)
        event.accept()


# ──────────────────────────────────────────
#  ENTRY POINT
# ──────────────────────────────────────────
def main():
    app = QApplication(sys.argv)
    app.setApplicationName("OpenAI Studio")
    app.setStyle("Fusion")
    app.setStyleSheet(APP_STYLE)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
