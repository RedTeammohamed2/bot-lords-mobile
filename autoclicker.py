import sys
import time
import threading
from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout,
                             QWidget, QLabel, QSpinBox, QDoubleSpinBox, QPushButton,
                             QCheckBox, QComboBox, QGroupBox, QMessageBox, QSystemTrayIcon, QMenu)
from PyQt5.QtCore import Qt, QTimer, QPoint
from PyQt5.QtGui import QIcon, QCursor
from pynput import keyboard, mouse
import pyautogui


class AutoClicker(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("أوتوكليكر متقدم - Advanced Auto Clicker")
        self.setFixedSize(450, 400)
        self.setWindowIcon(QIcon("icon.png"))  # يمكنك إضافة أيقونة خاصة بك
        
        # متغيرات البرنامج
        self.is_running = False
        self.click_count = 0
        self.hotkey = "F8"
        self.hotkey_listener = None
        self.click_thread = None
        self.mouse_listener = None
        self.custom_position = None
        self.last_position = None
        
        # إعدادات التطبيق
        self.setStyleSheet("""
            QWidget {
                font-family: 'Segoe UI', Arial;
                font-size: 12px;
            }
            QGroupBox {
                border: 1px solid #ccc;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
            }
            QPushButton {
                padding: 5px 10px;
                border-radius: 3px;
                min-width: 80px;
            }
            QPushButton:hover {
                background: #e0e0e0;
            }
            #startButton {
                background-color: #4CAF50;
                color: white;
            }
            #stopButton {
                background-color: #f44336;
                color: white;
            }
            #recordButton {
                background-color: #2196F3;
                color: white;
            }
            QSpinBox, QDoubleSpinBox, QComboBox {
                padding: 3px;
                border: 1px solid #ccc;
                border-radius: 3px;
            }
        """)
        
        # إنشاء واجهة المستخدم
        self.init_ui()
        
        # بدء الاستماع لاختصار التشغيل/الإيقاف
        self.start_hotkey_listener()
        
        # إعداد نظام التراى أيقونة
        self.setup_tray_icon()
    
    def init_ui(self):
        """تهيئة واجهة المستخدم"""
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout()
        main_widget.setLayout(layout)
        
        # مجموعة إعدادات النقر
        settings_group = QGroupBox("إعدادات النقر")
        settings_layout = QVBoxLayout()
        
        # نوع النقر
        click_type_layout = QHBoxLayout()
        click_type_layout.addWidget(QLabel("نوع النقر:"))
        self.click_type_combo = QComboBox()
        self.click_type_combo.addItems(["النقر الأيسر", "النقر الأيمن", "النقر الأوسط", "نقر مزدوج"])
        click_type_layout.addWidget(self.click_type_combo)
        settings_layout.addLayout(click_type_layout)
        
        # تأخير بين النقرات
        delay_layout = QHBoxLayout()
        delay_layout.addWidget(QLabel("تأخير بين النقرات:"))
        self.delay_input = QDoubleSpinBox()
        self.delay_input.setRange(0.01, 3600)
        self.delay_input.setValue(1.0)
        self.delay_input.setSingleStep(0.1)
        delay_layout.addWidget(self.delay_input)
        
        self.delay_unit = QComboBox()
        self.delay_unit.addItems(["ثانية", "مللي ثانية"])
        delay_layout.addWidget(self.delay_unit)
        settings_layout.addLayout(delay_layout)
        
        # عدد التكرارات
        repeat_layout = QHBoxLayout()
        repeat_layout.addWidget(QLabel("عدد التكرارات:"))
        self.repeat_input = QSpinBox()
        self.repeat_input.setRange(1, 999999)
        self.repeat_input.setValue(10)
        repeat_layout.addWidget(self.repeat_input)
        
        self.infinite_check = QCheckBox("غير محدود")
        repeat_layout.addWidget(self.infinite_check)
        settings_layout.addLayout(repeat_layout)
        
        # اختيار زر التشغيل السريع
        hotkey_layout = QHBoxLayout()
        hotkey_layout.addWidget(QLabel("زر التشغيل/الإيقاف:"))
        self.hotkey_combo = QComboBox()
        self.hotkey_combo.addItems(["F8", "F9", "F10", "F11", "F12", "Ctrl"])
        hotkey_layout.addWidget(self.hotkey_combo)
        settings_layout.addLayout(hotkey_layout)
        
        # تحديد موقع النقر
        position_layout = QHBoxLayout()
        self.position_check = QCheckBox("النقر في موقع محدد")
        position_layout.addWidget(self.position_check)
        
        self.record_button = QPushButton("تسجيل الموقع", objectName="recordButton")
        self.record_button.clicked.connect(self.record_position)
        position_layout.addWidget(self.record_button)
        
        self.position_label = QLabel("(لم يتم تحديد موقع)")
        position_layout.addWidget(self.position_label)
        settings_layout.addLayout(position_layout)
        
        settings_group.setLayout(settings_layout)
        layout.addWidget(settings_group)
        
        # مجموعة الحالة
        status_group = QGroupBox("حالة البرنامج")
        status_layout = QVBoxLayout()
        
        self.status_label = QLabel("حالة: متوقف")
        self.status_label.setStyleSheet("font-weight: bold; color: red;")
        status_layout.addWidget(self.status_label)
        
        self.count_label = QLabel("عدد النقرات: 0")
        status_layout.addWidget(self.count_label)
        
        self.position_info_label = QLabel("موقع النقر: الموقع الحالي للماوس")
        status_layout.addWidget(self.position_info_label)
        
        status_group.setLayout(status_layout)
        layout.addWidget(status_group)
        
        # أزرار التحكم
        button_layout = QHBoxLayout()
        
        self.start_button = QPushButton("تشغيل (F8)", objectName="startButton")
        self.start_button.clicked.connect(self.toggle_clicker)
        button_layout.addWidget(self.start_button)
        
        self.stop_button = QPushButton("إيقاف", objectName="stopButton")
        self.stop_button.clicked.connect(self.stop_clicker)
        self.stop_button.setEnabled(False)
        button_layout.addWidget(self.stop_button)
        
        layout.addLayout(button_layout)
        
        # ربط الإشارات
        self.hotkey_combo.currentTextChanged.connect(self.update_hotkey)
        self.infinite_check.stateChanged.connect(self.toggle_infinite_mode)
        self.position_check.stateChanged.connect(self.toggle_position_mode)
    
    def setup_tray_icon(self):
        """إعداد أيقونة النظام"""
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(QIcon("icon.png"))  # يمكنك إضافة أيقونة خاصة بك
        
        tray_menu = QMenu()
        show_action = tray_menu.addAction("إظهار النافذة")
        show_action.triggered.connect(self.show_normal)
        exit_action = tray_menu.addAction("خروج")
        exit_action.triggered.connect(self.close)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()
        self.tray_icon.activated.connect(self.tray_icon_clicked)
    
    def tray_icon_clicked(self, reason):
        """معالجة النقر على أيقونة النظام"""
        if reason == QSystemTrayIcon.DoubleClick:
            self.show_normal()
    
    def show_normal(self):
        """إظهار النافذة بشكل طبيعي"""
        self.show()
        self.setWindowState(Qt.WindowActive)
    
    def closeEvent(self, event):
        """إخفاء النافذة بدلاً من الإغلاق عند النقر على X"""
        if self.tray_icon.isVisible():
            self.hide()
            event.ignore()
    
    def toggle_infinite_mode(self, state):
        """تفعيل/تعطيل وضع التكرار غير المحدود"""
        self.repeat_input.setEnabled(not bool(state))
    
    def toggle_position_mode(self, state):
        """تفعيل/تعطيل وضع النقر في موقع محدد"""
        self.record_button.setEnabled(bool(state))
        if not bool(state):
            self.custom_position = None
            self.position_label.setText("(لم يتم تحديد موقع)")
            self.position_info_label.setText("موقع النقر: الموقع الحالي للماوس")
    
    def update_hotkey(self, new_hotkey):
        """تحديث الاختصار المحدد"""
        self.hotkey = new_hotkey
        self.start_button.setText(f"تشغيل ({new_hotkey})")
        self.start_hotkey_listener()
    
    def start_hotkey_listener(self):
        """بدء الاستماع لاختصار التشغيل/الإيقاف"""
        if self.hotkey_listener:
            self.hotkey_listener.stop()
        
        if self.hotkey == "Ctrl":
            self.hotkey_listener = keyboard.Listener(on_press=self.on_ctrl_press)
        else:
            self.hotkey_listener = keyboard.GlobalHotKeys({
                f'<{self.hotkey.lower()}>': self.toggle_clicker
            })
        
        self.hotkey_listener.start()
    
    def on_ctrl_press(self, key):
        """معالجة ضغط زر Ctrl"""
        try:
            if key == keyboard.Key.ctrl:
                self.toggle_clicker()
        except AttributeError:
            pass
    
    def record_position(self):
        """تسجيل موقع النقر المخصص"""
        self.position_label.setText("انقر على الموقع المطلوب...")
        self.position_label.repaint()
        
        self.mouse_listener = mouse.Listener(on_click=self.on_mouse_click)
        self.mouse_listener.start()
    
    def on_mouse_click(self, x, y, button, pressed):
        """معالجة النقر لتسجيل الموقع"""
        if pressed:
            self.custom_position = (x, y)
            self.position_label.setText(f"X: {x}, Y: {y}")
            self.position_info_label.setText(f"موقع النقر: X: {x}, Y: {y}")
            if self.mouse_listener:
                self.mouse_listener.stop()
    
    def toggle_clicker(self):
        """تبديل حالة النقر التلقائي"""
        if self.is_running:
            self.stop_clicker()
        else:
            self.start_clicker()
    
    def start_clicker(self):
        """بدء النقر التلقائي"""
        if self.is_running:
            return
        
        # حفظ موقع المؤشر الحالي
        self.last_position = pyautogui.position()
        
        self.is_running = True
        self.status_label.setText("حالة: قيد التشغيل")
        self.status_label.setStyleSheet("font-weight: bold; color: green;")
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        
        # حساب التأخير بالمللي ثانية
        delay = self.delay_input.value()
        if self.delay_unit.currentText() == "ثانية":
            delay *= 1000
        
        # الحصول على عدد التكرارات
        repeat = 0 if self.infinite_check.isChecked() else self.repeat_input.value()
        
        # الحصول على نوع النقر
        click_type = self.click_type_combo.currentIndex()
        
        # بدء النقر في thread منفصل
        self.click_thread = threading.Thread(
            target=self.run_auto_clicker,
            args=(delay, repeat, click_type),
            daemon=True
        )
        self.click_thread.start()
    
    def stop_clicker(self):
        """إيقاف النقر التلقائي"""
        if not self.is_running:
            return
        
        self.is_running = False
        self.status_label.setText("حالة: متوقف")
        self.status_label.setStyleSheet("font-weight: bold; color: red;")
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        
        # إعادة المؤشر إلى موقعه الأصلي إذا كان النقر في موقع مخصص
        if self.custom_position and self.last_position:
            pyautogui.moveTo(*self.last_position)
    
    def run_auto_clicker(self, delay_ms, repeat_count, click_type):
        """تنفيذ النقر التلقائي"""
        count = 0
        try:
            while self.is_running and (repeat_count == 0 or count < repeat_count):
                # النقر في الموقع المخصص أو الموقع الحالي
                if self.custom_position:
                    x, y = self.custom_position
                    pyautogui.moveTo(x, y)
                
                # تنفيذ النقر حسب النوع المحدد
                if click_type == 0:  # النقر الأيسر
                    pyautogui.click()
                elif click_type == 1:  # النقر الأيمن
                    pyautogui.click(button='right')
                elif click_type == 2:  # النقر الأوسط
                    pyautogui.click(button='middle')
                elif click_type == 3:  # النقر المزدوج
                    pyautogui.doubleClick()
                
                count += 1
                self.click_count += 1
                
                # تحديث واجهة المستخدم من خلال QTimer
                QTimer.singleShot(0, self.update_ui)
                
                # التأخير بين النقرات
                time.sleep(delay_ms / 1000)
        except Exception as e:
            QTimer.singleShot(0, lambda: self.show_error(f"حدث خطأ: {str(e)}"))
        
        # عند الانتهاء من التكرارات المحددة
        QTimer.singleShot(0, self.stop_clicker)
    
    def update_ui(self):
        """تحديث واجهة المستخدم"""
        self.count_label.setText(f"عدد النقرات: {self.click_count}")
    
    def show_error(self, message):
        """عرض رسالة خطأ"""
        QMessageBox.critical(self, "خطأ", message)
    
    def close_all(self):
        """إيقاف كل شيء عند الخروج"""
        self.stop_clicker()
        if self.hotkey_listener:
            self.hotkey_listener.stop()
        if self.mouse_listener:
            self.mouse_listener.stop()
        self.tray_icon.hide()
        QApplication.quit()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # تطبيق ستايل متقدم
    app.setStyle("Fusion")
    
    window = AutoClicker()
    window.show()
    
    sys.exit(app.exec_())