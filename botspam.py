import sys
import os
import threading
import time
import cv2
import pyautogui
import keyboard
import configparser
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel, QPushButton, QFileDialog, QHBoxLayout, QMessageBox,
    QSystemTrayIcon, QMenu, QAction, QListWidget, QDoubleSpinBox, QSpinBox
)
from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtCore import Qt, pyqtSignal, QRect, QPoint, QSize
from PyQt5.QtWidgets import QRubberBand
from PyQt5.QtMultimedia import QSound

class ImageClickerBot(QMainWindow):
    spam_signal = pyqtSignal(int)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("بوت اسبام لوردس موبيل")
        self.setMinimumSize(500, 400)
        self.setMaximumSize(900, 700)
        self.setWindowIcon(QIcon("favicon.ico"))
        self.central = QWidget()
        self.setCentralWidget(self.central)
        self.layout = QVBoxLayout(self.central)
        self.layout.setContentsMargins(40, 30, 40, 30)
        self.layout.setSpacing(22)

        # عنوان كبير مع أيقونة
        title_row = QHBoxLayout()
        icon_label = QLabel()
        icon_label.setPixmap(QIcon("favicon.ico").pixmap(48, 48))
        title_row.addWidget(icon_label)
        self.title = QLabel("بوت اسبام لوردس موبيل")
        self.title.setFont(QFont("Cairo Play", 28, QFont.Bold))
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setStyleSheet("color: #1565c0; font-family: 'Cairo Play', 'Cairo', 'Tajawal', 'Arial', sans-serif;")
        title_row.addWidget(self.title)
        title_row.addStretch()
        # زر تغيير اللغة
        self.lang_btn = QPushButton('EN')
        self.lang_btn.setStyleSheet(self.button_style("#fff", "#1976d2"))
        self.lang_btn.setFont(QFont("Cairo Play", 11, QFont.Bold))
        self.lang_btn.setFixedWidth(50)
        self.lang_btn.clicked.connect(self.toggle_language)
        title_row.addWidget(self.lang_btn)
        self.layout.addLayout(title_row)

        # شريط الحالة
        self.status = QLabel("اضغط ابدأ وسيتم البحث عن الصور تلقائياً من مجلد images")
        self.status.setFont(QFont("Cairo Play", 14))
        self.status.setAlignment(Qt.AlignCenter)
        self.status.setWordWrap(True)
        self.status.setStyleSheet("background: #e3f0ff; border-radius: 10px; padding: 10px 0; color: #1565c0; font-family: 'Cairo Play', 'Cairo', 'Tajawal', 'Arial', sans-serif;")
        self.layout.addWidget(self.status)

        # صف الإعدادات
        settings_row = QHBoxLayout()
        # سرعة الضغط
        self.speed_label = QLabel("السرعة:")
        self.speed_label.setFont(QFont("Cairo Play", 13))
        self.speed_label.setStyleSheet("color: #1565c0; font-family: 'Cairo Play', 'Cairo', 'Tajawal', 'Arial', sans-serif;")
        self.speed_input = QDoubleSpinBox()
        self.speed_input.setRange(0.001, 5)
        self.speed_input.setSingleStep(0.01)
        self.speed_input.setValue(0.05)
        self.speed_input.setFixedWidth(90)
        self.speed_input.setFont(QFont("Cairo Play", 13))
        settings_row.addWidget(self.speed_label)
        settings_row.addWidget(self.speed_input)
        # عدد التكرارات
        self.repeat_label = QLabel("عدد التكرارات:")
        self.repeat_label.setFont(QFont("Cairo Play", 13))
        self.repeat_label.setStyleSheet("color: #1565c0; font-family: 'Cairo Play', 'Cairo', 'Tajawal', 'Arial', sans-serif;")
        self.repeat_input = QSpinBox()
        self.repeat_input.setRange(0, 1000000)
        self.repeat_input.setValue(0)
        self.repeat_input.setFixedWidth(90)
        self.repeat_input.setFont(QFont("Cairo Play", 13))
        settings_row.addWidget(self.repeat_label)
        settings_row.addWidget(self.repeat_input)
        # زر تحديد المنطقة
        self.select_area_btn = QPushButton("تحديد منطقة البحث")
        self.select_area_btn.setStyleSheet(self.button_style("#1976d2"))
        self.select_area_btn.setFont(QFont("Cairo Play", 13, QFont.Bold))
        self.select_area_btn.setMinimumHeight(36)
        self.select_area_btn.clicked.connect(self.select_ocr_area)
        settings_row.addWidget(self.select_area_btn)
        settings_row.addStretch()
        self.layout.addLayout(settings_row)

        # أزرار التشغيل والإيقاف
        btn_row = QHBoxLayout()
        self.start_btn = QPushButton("ابدأ")
        self.start_btn.setStyleSheet(self.button_style("#2196f3"))
        self.start_btn.setFont(QFont("Cairo Play", 15, QFont.Bold))
        self.start_btn.setMinimumHeight(44)
        self.start_btn.clicked.connect(self.start_bot)
        btn_row.addWidget(self.start_btn)
        self.stop_btn = QPushButton("إيقاف")
        self.stop_btn.setStyleSheet(self.button_style("#e53935"))
        self.stop_btn.setFont(QFont("Cairo Play", 15, QFont.Bold))
        self.stop_btn.setMinimumHeight(44)
        self.stop_btn.clicked.connect(self.stop_bot)
        self.stop_btn.setEnabled(False)
        btn_row.addWidget(self.stop_btn)
        self.layout.addLayout(btn_row)

        # قائمة السجلات
        self.spam_list = QListWidget()
        self.spam_list.setMaximumHeight(150)
        self.spam_list.setStyleSheet('''
            font-size: 15px;
            background: #fff;
            border-radius: 10px;
            border: 1px solid #b3d1f7;
            padding: 6px;
            font-family: "Cairo Play", "Cairo", "Tajawal", Arial, sans-serif;
            color: #0d2346;
        ''')
        self.layout.addWidget(self.spam_list)

        # فوتر حديث
        self.footer = QLabel("<b>RedTeam</b> | <span style='color:#1976d2'>2025</span>")
        self.footer.setAlignment(Qt.AlignCenter)
        self.footer.setStyleSheet("color: #1565c0; font-size: 13px; padding: 8px; font-family: 'Cairo Play', 'Cairo', 'Tajawal', 'Arial', sans-serif;")
        self.layout.addWidget(self.footer)

        self.folder_path = os.path.join(os.getcwd(), "images")
        self.running = False
        self.bot_thread = None
        self.ocr_region = None
        self.language = 'ar'  # 'ar' or 'en'
        self.translations = {
            'ar': {
                'title': 'بوت اسبام لوردس موبيل',
                'status': 'اضغط ابدأ وسيتم البحث عن الصور تلقائياً من مجلد images',
                'speed': 'السرعة:',
                'repeat': 'عدد التكرارات:',
                'select_area': 'تحديد منطقة البحث',
                'start': 'ابدأ',
                'stop': 'إيقاف',
                'not_found': 'لم يتم العثور على',
                'warning': '[تحذير] لم يتم العثور على ملف الصورة:',
                'error': '[خطأ] أثناء محاولة الضغط على',
                'success': 'تم الضغط على',
                'searching': 'يبحث عن:',
                'finished': 'انتهى التنفيذ.',
                'stopped': 'تم الإيقاف.',
                'detected_start': "تم رصد كلمة '{word}' على الشاشة. بدء البوت...",
                'detected_stop': "تم رصد كلمة '{word}' على الشاشة. إيقاف البوت...",
                'area_set': 'تم تحديد منطقة البحث:',
                'spam_count': 'عدد الاسبام:',
                'tray_show': 'إظهار النافذة',
                'tray_quit': 'خروج',
                'footer': "<b>RedTeam</b> | <span style='color:#1976d2'>2025</span>"
            },
            'en': {
                'title': 'Lords Mobile Spam Bot',
                'status': 'Press Start and images will be searched automatically from the images folder',
                'speed': 'Speed:',
                'repeat': 'Repeat Count:',
                'select_area': 'Select OCR Area',
                'start': 'Start',
                'stop': 'Stop',
                'not_found': 'Not found',
                'warning': '[Warning] Image file not found:',
                'error': '[Error] While clicking',
                'success': 'Clicked',
                'searching': 'Searching for:',
                'finished': 'Finished.',
                'stopped': 'Stopped.',
                'detected_start': "Detected '{word}' on screen. Starting bot...",
                'detected_stop': "Detected '{word}' on screen. Stopping bot...",
                'area_set': 'OCR area set:',
                'spam_count': 'Spam count:',
                'tray_show': 'Show Window',
                'tray_quit': 'Quit',
                'footer': "<b>RedTeam</b> | <span style='color:#1976d2'>2025</span>"
            }
        }
        self.set_language(self.language)
        self.setup_tray()
        self.spam_signal.connect(self.show_spam_notification)

    def button_style(self, color1, color2=None):
        # color2 is ignored, only color1 is used for solid color
        return f"""
            QPushButton {{
                background: {color1};
                color: #fff;
                font-size: 16px;
                font-weight: 600;
                padding: 14px;
                border-radius: 10px;
                border: none;
            }}
            QPushButton:hover {{
                background: #1565c0;
                color: #fff;
            }}
        """

    def start_bot(self):
        if not os.path.isdir(self.folder_path):
            QMessageBox.warning(self, "خطأ", "يرجى اختيار مجلد الصور الصحيح!")
            return
        self.running = True
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.status.setText("جاري البحث والضغط على الصور...")
        # إضافة مستمع اختصار Ctrl+Q
        keyboard.add_hotkey('ctrl+q', self.stop_bot)
        self.bot_thread = threading.Thread(target=self.run_bot)
        self.bot_thread.start()

    def stop_bot(self):
        self.running = False
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.status.setText("تم الإيقاف.")
        try:
            keyboard.remove_hotkey('ctrl+q')
        except Exception:
            pass

    def set_language(self, lang):
        self.language = lang
        t = self.translations[lang]
        self.setLayoutDirection(Qt.RightToLeft if lang == 'ar' else Qt.LeftToRight)
        self.title.setText(t['title'])
        self.status.setText(t['status'])
        self.speed_label.setText(t['speed'])
        self.repeat_label.setText(t['repeat'])
        self.select_area_btn.setText(t['select_area'])
        self.start_btn.setText(t['start'])
        self.stop_btn.setText(t['stop'])
        self.footer.setText(t['footer'])
        self.lang_btn.setText('EN' if lang == 'ar' else 'AR')

    def toggle_language(self):
        self.set_language('en' if self.language == 'ar' else 'ar')

    def show_spam_notification(self, count):
        from PyQt5.QtCore import QTimer
        t = self.translations[self.language]
        if not hasattr(self, 'notif_label'):
            self.notif_label = QLabel('', self)
            self.notif_label.setStyleSheet('''
                background: #fff;
                color: #1976d2;
                font-size: 22px;
                font-weight: bold;
                border-radius: 16px;
                padding: 18px 36px;
                border: 2px solid #1976d2;
                box-shadow: 0 4px 24px #1976d233;
            ''')
            self.notif_icon = QLabel(self)
            self.notif_icon.setPixmap(QIcon("favicon.ico").pixmap(32, 32))
            self.notif_icon.setStyleSheet('background: transparent;')
            self.notif_icon.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint | Qt.Tool)
            self.notif_icon.setAttribute(Qt.WA_TranslucentBackground)
        self.notif_label.setText(f"<img src='favicon.ico' width='28' style='vertical-align:middle;margin-left:8px;'/> {t['spam_count']} {count}")
        self.notif_label.adjustSize()
        geo = self.frameGeometry()
        x = geo.x() + (geo.width() - self.notif_label.width()) // 2
        y = geo.y() + 10
        self.notif_label.move(x, y)
        self.notif_label.show()
        QSound.play(os.path.join(os.path.dirname(__file__), 'success.wav')) if os.path.exists(os.path.join(os.path.dirname(__file__), 'success.wav')) else None
        QTimer.singleShot(1800, self.notif_label.hide)

    def run_bot(self):
        t = self.translations[self.language]
        images = [f"spam_button{i}.png" for i in range(1, 5)]
        repeat = self.repeat_input.value()
        speed = self.speed_input.value()
        count = 0
        fail_counts = {img: 0 for img in images}
        max_fail = 3
        while self.running and (repeat == 0 or count < repeat):
            all_success = True
            for img_name in images:
                if not self.running:
                    all_success = False
                    break
                img_path = os.path.join(self.folder_path, img_name)
                if not os.path.isfile(img_path):
                    self.status.setText(f"{t['not_found']} {img_name}")
                    self.spam_list.addItem(f"{t['warning']} {img_name}")
                    all_success = False
                    continue
                self.status.setText(f"{t['searching']} {img_name} ({count+1 if repeat!=0 else '∞'})")
                try:
                    found = self.find_and_click(img_path, wait_time=speed)
                except Exception as e:
                    found = False
                    self.spam_list.addItem(f"{t['error']} {img_name}: {str(e)}")
                if found:
                    self.status.setText(f"{t['success']} {img_name}")
                    fail_counts[img_name] = 0
                    time.sleep(speed)
                else:
                    self.status.setText(f"{t['not_found']} {img_name}")
                    fail_counts[img_name] += 1
                    if fail_counts[img_name] >= max_fail:
                        self.spam_list.addItem(f"[تنبيه] {t['not_found']} {img_name} {max_fail} مرات متتالية!")
                        fail_counts[img_name] = 0
                        QSound.play(os.path.join(os.path.dirname(__file__), 'fail.wav')) if os.path.exists(os.path.join(os.path.dirname(__file__), 'fail.wav')) else None
                    time.sleep(speed)
                    all_success = False
            if all_success:
                count += 1
                self.spam_signal.emit(count)
        self.status.setText(t['finished'])
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)

    def find_and_click(self, img_path, confidence=0.7, timeout=7, wait_time=0.01):
        import numpy as np
        from PIL import ImageGrab
        start_time = time.time()
        template = cv2.imread(img_path, cv2.IMREAD_UNCHANGED)
        if template is None:
            return False
        if template.shape[2] == 4:
            template = cv2.cvtColor(template, cv2.COLOR_BGRA2BGR)
        tH, tW = template.shape[:2]
        while time.time() - start_time < timeout and self.running:
            try:
                screenshot = ImageGrab.grab()
                screenshot_np = np.array(screenshot)
                if screenshot_np.shape[2] == 4:
                    screenshot_np = cv2.cvtColor(screenshot_np, cv2.COLOR_RGBA2BGR)
                else:
                    screenshot_np = cv2.cvtColor(screenshot_np, cv2.COLOR_RGB2BGR)
                result = cv2.matchTemplate(screenshot_np, template, cv2.TM_CCOEFF_NORMED)
                min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
                if max_val >= confidence:
                    center_x = max_loc[0] + tW // 2
                    center_y = max_loc[1] + tH // 2
                    pyautogui.moveTo(center_x, center_y, duration=0)
                    pyautogui.click()
                    return True
            except Exception as e:
                # تجاهل الخطأ واستمر
                pass
            time.sleep(wait_time)
        return False

    def eventFilter(self, obj, event):
        from PyQt5.QtCore import QEvent
        if event.type() == QEvent.KeyPress:
            if event.modifiers() & Qt.ControlModifier and event.key() == Qt.Key_Q:
                self.stop_bot()
                return True
        return super().eventFilter(obj, event)

    def showEvent(self, event):
        self.activateWindow()
        self.setFocus()
        self.installEventFilter(self)
        super().showEvent(event)

    def setup_tray(self):
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(QIcon("favicon.ico"))
        show_action = QAction("إظهار النافذة", self)
        quit_action = QAction("خروج", self)
        show_action.triggered.connect(self.showNormal)
        quit_action.triggered.connect(self.close)
        tray_menu = QMenu()
        tray_menu.addAction(show_action)
        tray_menu.addAction(quit_action)
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self.on_tray_activated)
        self.tray_icon.show()

    def on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.Trigger:
            self.showNormal()
            self.activateWindow()

    def closeEvent(self, event):
        self.tray_icon.hide()
        event.accept()

    def changeEvent(self, event):
        from PyQt5.QtCore import QEvent
        if event.type() == QEvent.WindowStateChange:
            if self.isMinimized():
                self.hide()
        super().changeEvent(event)

    def select_ocr_area(self):
        self.hide()
        self.area_selector = AreaSelector(self)
        self.area_selector.showFullScreen()

    def set_ocr_region(self, region):
        self.ocr_region = region
        self.status.setText(f"تم تحديد منطقة البحث: {region}")
        self.show()

    def watch_for_keywords(self, start_word="spam on", stop_word="spam off", interval=1.0):
        import numpy as np
        from PIL import ImageGrab
        import pytesseract
        while True:
            if not self.isVisible():
                time.sleep(interval)
                continue
            bbox = self.ocr_region if self.ocr_region else None
            screenshot = ImageGrab.grab(bbox=bbox)
            img_np = np.array(screenshot)
            text = pytesseract.image_to_string(img_np)
            if start_word.lower() in text.lower() and not self.running:
                self.status.setText(f"تم رصد كلمة '{start_word}' على الشاشة. بدء البوت...")
                self.start_bot()
            if stop_word.lower() in text.lower() and self.running:
                self.status.setText(f"تم رصد كلمة '{stop_word}' على الشاشة. إيقاف البوت...")
                self.stop_bot()
            time.sleep(interval)

class AreaSelector(QWidget):
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        self.setWindowOpacity(0.3)
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint)
        self.rubberBand = QRubberBand(QRubberBand.Rectangle, self)
        self.origin = QPoint()
        self.setCursor(Qt.CrossCursor)
        self.setStyleSheet("background: #000; opacity: 0.2;")

    def mousePressEvent(self, event):
        self.origin = event.pos()
        self.rubberBand.setGeometry(QRect(self.origin, QSize()))
        self.rubberBand.show()

    def mouseMoveEvent(self, event):
        if self.rubberBand.isVisible():
            rect = QRect(self.origin, event.pos()).normalized()
            self.rubberBand.setGeometry(rect)

    def mouseReleaseEvent(self, event):
        rect = self.rubberBand.geometry()
        left, top, width, height = rect.x(), rect.y(), rect.width(), rect.height()
        right, bottom = left + width, top + height
        self.rubberBand.hide()
        self.close()
        self.parent.set_ocr_region((left, top, right, bottom))

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.close()
            self.parent.show()

    def paintEvent(self, event):
        # رسم مستطيل شفاف
        pass

def main():
    app = QApplication(sys.argv)
    window = ImageClickerBot()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
