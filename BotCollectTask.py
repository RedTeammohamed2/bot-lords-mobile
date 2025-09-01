import customtkinter as ctk
import pyautogui
import time
import keyboard
import threading
from datetime import datetime
import winsound
import json
import os

class AllianceBot:
    def __init__(self, log_callback=None):
        self.running = False
        self.main_image = "button.png"
        self.secondary_images = ["button1.png", "button2.png"]
        self.attempts = 0
        self.max_attempts = 11
        self.speed_main = 1
        self.speed_secondary = 1
        self.sound_enabled = True
        self.log_callback = log_callback
        self.operation_repeats = 1  # عدد مرات التكرار الافتراضي
        self.current_repeat = 0  # العد الحالي
        self.stop_requested = False  # لإيقاف يدوي عبر Ctrl+Q

    def log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        full_msg = f"[{timestamp}] {message}"
        print(full_msg)
        if self.log_callback:
            self.log_callback(full_msg + "\n")

    def play_sound(self):
        if not self.sound_enabled:
            return
        winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)

    def find_and_click(self):
        self.current_repeat = 0
        self.stop_requested = False
        while self.running and not self.stop_requested and self.current_repeat < self.operation_repeats:
            try:
                if self.attempts < self.max_attempts:
                    self.search_main_image()
                else:
                    self.log("انتظار 1 ثانية قبل البحث عن البدائل...")
                    self.update_status("انتظار 1 ثانية قبل البحث عن البدائل...")
                    time.sleep(1)
                    self.search_secondary_images()
                    self.attempts = 0
                    self.current_repeat += 1
                    self.log(f"تم إكمال تكرار العملية رقم {self.current_repeat}/{self.operation_repeats}")
                    self.update_status(f"تكرار {self.current_repeat}/{self.operation_repeats}")
            except Exception as e:
                self.log(f"خطأ: {str(e)}")
                self.play_sound()
                time.sleep(self.speed_main)
        self.log("انتهى تشغيل البوت أو تم طلب الإيقاف.")
        self.running = False
        self.update_status("الحالة: متوقف")
        if hasattr(self, 'on_stop_callback'):
            self.on_stop_callback()

    def search_main_image(self):
        try:
            self.log(f"البحث عن الصورة الرئيسية... المحاولة {self.attempts + 1}/{self.max_attempts}")
            template = pyautogui.locateOnScreen(
                self.main_image,
                confidence=0.8,
                grayscale=True
            )
            if template:
                self.log("تم العثور على الصورة الرئيسية!")
                self.click_image(template, "الصورة الرئيسية")
                self.attempts = 0
            else:
                self.attempts += 1
                self.log(f"لم يتم العثور على الصورة الرئيسية. المحاولة {self.attempts}/{self.max_attempts}")
                self.update_status(f"جاري البحث... {self.attempts}/{self.max_attempts}")
            self.update_progress()
            time.sleep(self.speed_main)
        except Exception as e:
            self.log(f"خطأ في البحث عن الصورة الرئيسية: {str(e)}")
            self.play_sound()
            self.attempts += 1

    def search_secondary_images(self):
        try:
            self.log("بدء البحث عن الصور الثانوية...")
            self.update_status("جاري البحث عن البدائل...")
            clicked_any = False
            for image in self.secondary_images:
                if not self.running or self.stop_requested:
                    break
                self.log(f"البحث عن الصورة الثانوية: {image}")
                template = pyautogui.locateOnScreen(
                    image,
                    confidence=0.9,
                    grayscale=True
                )
                if template:
                    self.log(f"تم العثور على الصورة الثانوية: {image}")
                    self.click_image(template, f"الصورة الثانوية {image}")
                    clicked_any = True
                    time.sleep(self.speed_secondary)
            if not clicked_any:
                self.log("لم يتم العثور على أي صور ثانوية")
                self.update_status("لم يتم العثور على بدائل")
            self.update_progress()
        except Exception as e:
            self.log(f"خطأ في البحث الثانوي: {str(e)}")
            self.play_sound()

    def click_image(self, template, image_name):
        try:
            center_x = template.left + template.width // 2
            center_y = template.top + template.height // 2
            pyautogui.click(center_x, center_y)
            self.log(f"تم النقر بنجاح على {image_name}")
            self.update_status(f"تم الضغط على {image_name}")
            self.play_sound()
            time.sleep(self.speed_main)
        except Exception as e:
            self.log(f"فشل النقر على {image_name}: {str(e)}")
            self.play_sound()

    def start(self, on_stop_callback=None):
        if not self.running:
            self.running = True
            self.on_stop_callback = on_stop_callback
            threading.Thread(target=self.find_and_click, daemon=True).start()
            self.log("تم تشغيل البوت")
            self.update_status("الحالة: نشط")

    def stop(self):
        self.running = False
        self.stop_requested = True
        self.log("تم إيقاف البوت")
        self.update_status("الحالة: متوقف")
        self.attempts = 0
        self.update_progress()

    def set_speed_main(self, speed):
        self.speed_main = speed
        self.log(f"تم تغيير سرعة المهمة الرئيسية إلى {speed} ثانية")

    def set_speed_secondary(self, speed):
        self.speed_secondary = speed
        self.log(f"تم تغيير سرعة المهام الثانوية إلى {speed} ثانية")

    def set_max_attempts(self, value):
        self.max_attempts = value
        self.log(f"تم تغيير عدد المحاولات إلى {value}")

    def set_sound_enabled(self, enabled):
        self.sound_enabled = enabled
        self.log(f"تم {'تفعيل' if enabled else 'تعطيل'} الصوت")

    def set_operation_repeats(self, repeats):
        self.operation_repeats = repeats
        self.log(f"تم ضبط عدد مرات تكرار العملية إلى {repeats}")

    def update_status(self, message):
        if hasattr(self, 'status_label'):
            self.status_label.configure(text=message)

    def update_progress(self):
        if hasattr(self, 'progress_bar'):
            progress = min((self.attempts / self.max_attempts) * 100, 100)
            self.progress_bar.set(progress / 100)


class ModernGUI:
    def __init__(self):
        self.settings_file = "bot_settings.json"
        self.bot = AllianceBot(log_callback=self.append_log)
        self.setup_gui()
        self.load_settings()
        keyboard.add_hotkey('ctrl+q', self.hotkey_stop_bot)  # تسجيل الاختصار Ctrl+Q

    def setup_gui(self):
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.root = ctk.CTk()
        self.root.title("بوت مهام التحالف 2025")
        self.root.geometry("700x850")

        self.main_frame = ctk.CTkFrame(self.root)
        self.main_frame.pack(padx=20, pady=20, fill="both", expand=True)

        self.title_label = ctk.CTkLabel(
            self.main_frame,
            text="بوت مهام التحالف 2025",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        self.title_label.pack(pady=20)

        self.status_frame = ctk.CTkFrame(self.main_frame)
        self.status_frame.pack(padx=20, pady=10, fill="x")

        self.bot.status_label = ctk.CTkLabel(
            self.status_frame,
            text="الحالة: متوقف",
            font=ctk.CTkFont(size=16)
        )
        self.bot.status_label.pack(pady=10)

        self.bot.progress_bar = ctk.CTkProgressBar(self.main_frame)
        self.bot.progress_bar.pack(padx=20, pady=10, fill="x")
        self.bot.progress_bar.set(0)

        self.button_frame = ctk.CTkFrame(self.main_frame)
        self.button_frame.pack(padx=20, pady=20, fill="x")

        self.start_button = ctk.CTkButton(
            self.button_frame,
            text="تشغيل البوت",
            command=self.start_bot,
            font=ctk.CTkFont(size=16),
            height=50
        )
        self.start_button.pack(pady=10, fill="x")

        self.stop_button = ctk.CTkButton(
            self.button_frame,
            text="إيقاف البوت",
            command=self.stop_bot,
            font=ctk.CTkFont(size=16),
            height=50,
            fg_color="#FF5252",
            hover_color="#FF1744"
        )
        self.stop_button.pack(pady=10, fill="x")
        self.stop_button.configure(state="disabled")

        # إطار السرعة لكل مهمة
        self.speed_frame = ctk.CTkFrame(self.main_frame)
        self.speed_frame.pack(padx=20, pady=10, fill="x")

        self.speed_main_label = ctk.CTkLabel(
            self.speed_frame,
            text="سرعة المهمة الرئيسية:",
            font=ctk.CTkFont(size=14)
        )
        self.speed_main_label.pack(side="left", padx=10)

        self.speed_main_menu = ctk.CTkOptionMenu(
            self.speed_frame,
            values=["0.001 ثانية", "1 ثانية", "5 ثواني", "10 ثواني"],
            command=self.change_speed_main
        )
        self.speed_main_menu.pack(side="left", padx=10)
        self.speed_main_menu.set("1 ثانية")

        self.speed_secondary_label = ctk.CTkLabel(
            self.speed_frame,
            text="سرعة المهام الثانوية:",
            font=ctk.CTkFont(size=14)
        )
        self.speed_secondary_label.pack(side="left", padx=10)

        self.speed_secondary_menu = ctk.CTkOptionMenu(
            self.speed_frame,
            values=["0.001 ثانية", "1 ثانية", "5 ثواني", "10 ثواني"],
            command=self.change_speed_secondary
        )
        self.speed_secondary_menu.pack(side="left", padx=10)
        self.speed_secondary_menu.set("1 ثانية")

        # إطار ضبط عدد المحاولات
        self.attempts_frame = ctk.CTkFrame(self.main_frame)
        self.attempts_frame.pack(padx=20, pady=10, fill="x")

        self.attempts_label = ctk.CTkLabel(
            self.attempts_frame,
            text="عدد المحاولات قبل البحث عن الصور الثانوية:",
            font=ctk.CTkFont(size=14)
        )
        self.attempts_label.pack(side="left", padx=10)

        self.attempts_slider = ctk.CTkSlider(
            self.attempts_frame,
            from_=1,
            to=20,
            number_of_steps=19,
            command=self.change_max_attempts,
            orientation="horizontal",
            width=200
        )
        self.attempts_slider.pack(side="left", padx=10)
        self.attempts_slider.set(self.bot.max_attempts)

        self.attempts_value_label = ctk.CTkLabel(
            self.attempts_frame,
            text=str(self.bot.max_attempts),
            font=ctk.CTkFont(size=14)
        )
        self.attempts_value_label.pack(side="left", padx=10)

        # زر تحديد عدد مرات التكرار
        self.repeat_frame = ctk.CTkFrame(self.main_frame)
        self.repeat_frame.pack(padx=20, pady=10, fill="x")

        self.repeat_label = ctk.CTkLabel(
            self.repeat_frame,
            text="عدد مرات تكرار العملية:",
            font=ctk.CTkFont(size=14)
        )
        self.repeat_label.pack(side="left", padx=10)

        self.repeat_slider = ctk.CTkSlider(
            self.repeat_frame,
            from_=1,
            to=100,
            number_of_steps=99,
            command=self.change_operation_repeats,
            orientation="horizontal",
            width=200
        )
        self.repeat_slider.pack(side="left", padx=10)
        self.repeat_slider.set(self.bot.operation_repeats)

        self.repeat_value_label = ctk.CTkLabel(
            self.repeat_frame,
            text=str(self.bot.operation_repeats),
            font=ctk.CTkFont(size=14)
        )
        self.repeat_value_label.pack(side="left", padx=10)

        # زر تفعيل / تعطيل الصوت
        self.sound_button = ctk.CTkButton(
            self.main_frame,
            text="تعطيل الصوت" if self.bot.sound_enabled else "تفعيل الصوت",
            command=self.toggle_sound,
            font=ctk.CTkFont(size=14),
            width=150
        )
        self.sound_button.pack(pady=10)

        # زر حفظ الإعدادات
        self.save_settings_button = ctk.CTkButton(
            self.main_frame,
            text="حفظ الإعدادات",
            command=self.save_settings,
            font=ctk.CTkFont(size=14),
            width=150
        )
        self.save_settings_button.pack(pady=10)

        # سجل اللوج
        self.log_textbox = ctk.CTkTextbox(
            self.main_frame,
            width=650,
            height=200,
            font=ctk.CTkFont(size=14)
        )
        self.log_textbox.pack(padx=20, pady=20)

    def append_log(self, message):
        self.log_textbox.configure(state="normal")
        self.log_textbox.insert("end", message)
        self.log_textbox.see("end")
        self.log_textbox.configure(state="disabled")

    def change_speed_main(self, choice):
        speed_map = {
            "0.001 ثانية": 0.001,
            "1 ثانية": 1,
            "5 ثواني": 5,
            "10 ثواني": 10
        }
        speed = speed_map.get(choice, 1)
        self.bot.set_speed_main(speed)

    def change_speed_secondary(self, choice):
        speed_map = {
            "0.001 ثانية": 0.001,
            "1 ثانية": 1,
            "5 ثواني": 5,
            "10 ثواني": 10
        }
        speed = speed_map.get(choice, 1)
        self.bot.set_speed_secondary(speed)

    def change_max_attempts(self, value):
        val = int(value)
        self.bot.set_max_attempts(val)
        self.attempts_value_label.configure(text=str(val))

    def change_operation_repeats(self, value):
        val = int(value)
        self.bot.set_operation_repeats(val)
        self.repeat_value_label.configure(text=str(val))

    def toggle_sound(self):
        new_state = not self.bot.sound_enabled
        self.bot.set_sound_enabled(new_state)
        self.sound_button.configure(
            text="تعطيل الصوت" if self.bot.sound_enabled else "تفعيل الصوت"
        )

    def save_settings(self):
        settings = {
            "speed_main": self.bot.speed_main,
            "speed_secondary": self.bot.speed_secondary,
            "max_attempts": self.bot.max_attempts,
            "sound_enabled": self.bot.sound_enabled,
            "appearance": ctk.get_appearance_mode(),
            "operation_repeats": self.bot.operation_repeats
        }
        try:
            with open(self.settings_file, "w", encoding="utf-8") as f:
                json.dump(settings, f, ensure_ascii=False, indent=4)
            self.append_log("[INFO] تم حفظ الإعدادات بنجاح.\n")
        except Exception as e:
            self.append_log(f"[ERROR] فشل حفظ الإعدادات: {e}\n")

    def load_settings(self):
        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, "r", encoding="utf-8") as f:
                    settings = json.load(f)
                self.bot.set_speed_main(settings.get("speed_main", 1))
                self.bot.set_speed_secondary(settings.get("speed_secondary", 1))
                self.bot.set_max_attempts(settings.get("max_attempts", 11))
                self.bot.set_sound_enabled(settings.get("sound_enabled", True))
                self.bot.set_operation_repeats(settings.get("operation_repeats", 1))
                appearance = settings.get("appearance", "dark").capitalize()
                ctk.set_appearance_mode(appearance)

                self.speed_main_menu.set(self.map_speed_to_text(self.bot.speed_main))
                self.speed_secondary_menu.set(self.map_speed_to_text(self.bot.speed_secondary))
                self.attempts_slider.set(self.bot.max_attempts)
                self.attempts_value_label.configure(text=str(self.bot.max_attempts))
                self.sound_button.configure(
                    text="تعطيل الصوت" if self.bot.sound_enabled else "تفعيل الصوت"
                )
                self.repeat_slider.set(self.bot.operation_repeats)
                self.repeat_value_label.configure(text=str(self.bot.operation_repeats))
                self.append_log("[INFO] تم تحميل الإعدادات بنجاح.\n")
            except Exception as e:
                self.append_log(f"[ERROR] فشل تحميل الإعدادات: {e}\n")

    def map_speed_to_text(self, speed):
        mapping = {
            0.001: "0.001 ثانية",
            1: "1 ثانية",
            5: "5 ثواني",
            10: "10 ثواني"
        }
        return mapping.get(speed, "1 ثانية")

    def start_bot(self):
        self.bot.start(on_stop_callback=self.on_bot_stop)
        self.start_button.configure(state="disabled")
        self.stop_button.configure(state="normal")

    def stop_bot(self):
        self.bot.stop()
        self.start_button.configure(state="normal")
        self.stop_button.configure(state="disabled")

    def on_bot_stop(self):
        # تفعيل زر التشغيل وإيقاف زر الإيقاف عند توقف البوت
        self.start_button.configure(state="normal")
        self.stop_button.configure(state="disabled")
        self.append_log("[INFO] البوت توقف.\n")

    def hotkey_stop_bot(self):
        self.append_log("[INFO] تم الضغط على Ctrl+Q لإيقاف البوت.\n")
        self.stop_bot()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    gui = ModernGUI()
    gui.run()
