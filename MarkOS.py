import customtkinter as ctk
import time
import os
import subprocess
import threading
import urllib.request
import requests
import ssl
import json
import warnings
import webbrowser

# --- GLOBAL SILENCER ---
warnings.filterwarnings("ignore")

# --- MAC SSL FIX ---
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError: pass
else: ssl._create_default_https_context = _create_unverified_https_context

# --- HEAVY SYSTEM IMPORTS ---
try:
    import cv2
    import numpy as np
    HAS_FACE_ID = True
except ImportError: HAS_FACE_ID = False

try:
    from PIL import Image
    from tkinter import filedialog
except ImportError: Image = None

try:
    import psutil
except ImportError: psutil = None

try:
    import pyttsx3
    HAS_TTS = True
except ImportError: HAS_TTS = False

try:
    import speech_recognition as sr
    import wikipedia
    HAS_SMART_AI = True
except ImportError: HAS_SMART_AI = False

try:
    from bs4 import BeautifulSoup
    HAS_SCRAPER = True
except ImportError: HAS_SCRAPER = False


class MarkOS(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("MarkOS v16.1 - The WWW Scraper Edition")
        self.geometry("1280x800") 
        self.current_app = None
        self.app_is_open = False 
        self.system_pin = "1234"
        self.term_cwd = os.getcwd()
        
        # Sleek Premium Google Palette
        self.theme_bg = "#0B0F19" 
        self.theme_panel = "#1A233A" 
        self.theme_accent = "#4285F4" 
        self.theme_red = "#EA4335" 
        self.theme_green = "#34A853" 
        self.theme_yellow = "#FBBC04" 
        self.theme_text = "#FFFFFF" 
        
        self.configure(fg_color=self.theme_bg)
        self.icon_cache = {}

        if HAS_TTS:
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty('rate', 175)
            
        if HAS_SMART_AI:
            self.recognizer = sr.Recognizer()

        self.owner_hist = None
        if HAS_FACE_ID and os.path.exists("owner_face.jpg"):
            self.prep_biometrics()

        self.init_boot_splash()

    def speak(self, text):
        if HAS_TTS:
            def run_speech():
                try:
                    self.tts_engine.say(text)
                    self.tts_engine.runAndWait()
                except: pass
            threading.Thread(target=run_speech).start()

    def load_icon(self, filename, size=(30, 30)):
        if filename in self.icon_cache: return self.icon_cache[filename]
        try:
            if os.path.exists(filename) and Image:
                img = ctk.CTkImage(light_image=Image.open(filename), size=size)
                self.icon_cache[filename] = img
                return img
        except: pass
        return None

    def prep_biometrics(self):
        try:
            self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            img = cv2.imread("owner_face.jpg")
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.1, 4)
            if len(faces) > 0:
                x, y, w, h = faces[0]
                owner_hsv = cv2.cvtColor(img[y:y+h, x:x+w], cv2.COLOR_BGR2HSV)
                self.owner_hist = cv2.calcHist([owner_hsv], [0, 1], None, [50, 60], [0, 180, 0, 256])
                cv2.normalize(self.owner_hist, self.owner_hist, 0, 1, cv2.NORM_MINMAX)
        except: pass

    # ==========================================
    # BOOT & SECURITY
    # ==========================================
    def init_boot_splash(self):
        self.splash_frame = ctk.CTkFrame(self, fg_color=self.theme_bg, corner_radius=0)
        self.splash_frame.pack(fill="both", expand=True)
        
        logo_frame = ctk.CTkFrame(self.splash_frame, fg_color="transparent")
        logo_frame.pack(expand=True, pady=(150, 0))
        ctk.CTkLabel(logo_frame, text="M", font=("Helvetica", 90, "bold"), text_color="#4285F4").pack(side="left")
        ctk.CTkLabel(logo_frame, text="a", font=("Helvetica", 90, "bold"), text_color="#EA4335").pack(side="left")
        ctk.CTkLabel(logo_frame, text="r", font=("Helvetica", 90, "bold"), text_color="#FBBC04").pack(side="left")
        ctk.CTkLabel(logo_frame, text="k", font=("Helvetica", 90, "bold"), text_color="#4285F4").pack(side="left")
        ctk.CTkLabel(logo_frame, text="OS", font=("Helvetica", 90, "bold"), text_color="#34A853").pack(side="left")
        
        self.loading_bar = ctk.CTkProgressBar(self.splash_frame, width=400, progress_color=self.theme_accent, fg_color=self.theme_panel)
        self.loading_bar.pack(pady=40)
        self.loading_bar.set(0)
        self.after(500, self.boot_sequence)

    def boot_sequence(self):
        if os.path.exists("startup.mp3"):
            try: subprocess.Popen(["afplay", "startup.mp3"])
            except: pass
        for i in range(1, 101):
            self.loading_bar.set(i / 100)
            self.update()
            time.sleep(0.01)
        self.splash_frame.destroy()
        self.init_lock_screen()

    def init_lock_screen(self):
        self.lock_frame = ctk.CTkFrame(self, fg_color=self.theme_bg, corner_radius=0)
        self.lock_frame.pack(fill="both", expand=True)
        ctk.CTkLabel(self.lock_frame, text="Welcome Back", font=("Helvetica", 36, "bold"), text_color=self.theme_text).pack(pady=(150, 10))
        self.pin_entry = ctk.CTkEntry(self.lock_frame, font=("Arial", 24), show="*", width=250, height=50, justify="center", fg_color=self.theme_panel)
        self.pin_entry.pack(pady=20)
        self.pin_entry.bind("<Return>", self.verify_pin)
        self.auth_msg = ctk.CTkLabel(self.lock_frame, text="", font=("Arial", 14))
        self.auth_msg.pack(pady=5)

        btn_frame = ctk.CTkFrame(self.lock_frame, fg_color="transparent")
        btn_frame.pack(pady=20)
        ctk.CTkButton(btn_frame, text="Unlock PIN", width=120, height=40, fg_color=self.theme_accent, hover_color="#2563EB", command=lambda: self.verify_pin(None)).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Mac Auth", width=120, height=40, fg_color=self.theme_panel, command=self.trigger_mac_auth).pack(side="left", padx=10)
        if self.owner_hist is not None:
            ctk.CTkButton(btn_frame, text="Face ID", width=120, height=40, fg_color=self.theme_panel, hover_color="#34A853", command=lambda: threading.Thread(target=self.verify_face).start()).pack(side="left", padx=10)

    def verify_pin(self, event):
        if self.pin_entry.get() == self.system_pin: self.unlock_system()
        else:
            self.auth_msg.configure(text="Incorrect PIN", text_color=self.theme_red)
            self.pin_entry.delete(0, 'end')

    def trigger_mac_auth(self):
        self.auth_msg.configure(text="Awaiting Mac Security...", text_color=self.theme_accent)
        self.update()
        try:
            script = 'do shell script "echo Authenticated" with prompt "Unlock MarkOS" with administrator privileges'
            result = subprocess.run(['osascript', '-e', script], capture_output=True, text=True)
            if "Authenticated" in result.stdout: self.unlock_system()
            else: self.auth_msg.configure(text="Mac Auth Failed", text_color=self.theme_red)
        except: self.auth_msg.configure(text="Authentication Cancelled", text_color=self.theme_red)

    def verify_face(self):
        self.auth_msg.configure(text="Scanning... Look at the camera.", text_color=self.theme_accent)
        try:
            video_capture = cv2.VideoCapture(0)
            time.sleep(1) 
            ret, frame = video_capture.read()
            video_capture.release()
            if not ret: return self.auth_msg.configure(text="Camera Error.", text_color=self.theme_red)

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.1, 4)
            if len(faces) == 0: return self.auth_msg.configure(text="No face detected.", text_color=self.theme_red)

            x, y, w, h = faces[0]
            login_hsv = cv2.cvtColor(frame[y:y+h, x:x+w], cv2.COLOR_BGR2HSV)
            login_hist = cv2.calcHist([login_hsv], [0, 1], None, [50, 60], [0, 180, 0, 256])
            cv2.normalize(login_hist, login_hist, 0, 1, cv2.NORM_MINMAX)

            if cv2.compareHist(self.owner_hist, login_hist, cv2.HISTCMP_CORREL) > 0.5:
                self.auth_msg.configure(text="Verified.", text_color=self.theme_green)
                self.after(500, self.unlock_system)
            else: self.auth_msg.configure(text="Access Denied.", text_color=self.theme_red)
        except Exception as e: self.auth_msg.configure(text=f"Face ID Error: {e}", text_color=self.theme_red)

    def unlock_system(self):
        self.lock_frame.destroy()
        self.init_os_layout()

    # ==========================================
    # DESKTOP & WIDGETS
    # ==========================================
    def init_os_layout(self):
        self.main_view = ctk.CTkFrame(self, corner_radius=0, fg_color=self.theme_bg)
        self.main_view.pack(fill="both", expand=True)
        
        self.desktop = ctk.CTkFrame(self.main_view, corner_radius=0, fg_color="transparent")
        self.desktop.pack(fill="both", expand=True)
        self.bg_label = ctk.CTkLabel(self.desktop, text="")
        self.bg_label.place(relx=0.5, rely=0.5, anchor="center")

        self.widget_frame = ctk.CTkFrame(self.desktop, fg_color="transparent")
        self.widget_frame.place(relx=0.5, rely=0.3, anchor="center")
        self.desk_time = ctk.CTkLabel(self.widget_frame, text="", font=("Helvetica", 100, "bold"), text_color=self.theme_text)
        self.desk_time.pack()
        self.desk_date = ctk.CTkLabel(self.widget_frame, text=time.strftime('%A, %B %d'), font=("Helvetica", 24), text_color=self.theme_accent)
        self.desk_date.pack()
        self.desk_batt = ctk.CTkLabel(self.widget_frame, text="Battery: --%", font=("Helvetica", 18), text_color="gray")
        self.desk_batt.pack(pady=10)

        self.dock_container = ctk.CTkFrame(self, height=100, corner_radius=0, fg_color=self.theme_bg)
        self.dock_container.pack(fill="x", side="bottom")
        self.taskbar = ctk.CTkFrame(self.dock_container, height=75, corner_radius=25, fg_color=self.theme_panel)
        self.taskbar.pack(pady=15, padx=20, expand=False)

        self.create_tb_btn("MarkAI", "ic_ai.png", self.open_ai, hover=self.theme_accent)
        self.create_tb_btn("Search", "ic_browser.png", self.open_browser, hover=self.theme_red)
        self.create_tb_btn("Files", "ic_folder.png", self.open_file_explorer, hover=self.theme_yellow)
        self.create_tb_btn("Terminal", "ic_term.png", self.open_terminal, hover=self.theme_green)
        self.create_tb_btn("Notes", "ic_notes.png", self.open_notes, hover=self.theme_accent)
        self.create_tb_btn("Calc", "ic_calc.png", self.open_calc, hover=self.theme_red)
        self.create_tb_btn("Weather", "ic_weather.png", self.open_weather, hover=self.theme_yellow)
        self.create_tb_btn("Music", "ic_music.png", self.open_music, hover=self.theme_green)
        self.create_tb_btn("Tasks", "ic_task.png", self.open_tasks, hover=self.theme_accent)
        self.create_tb_btn("Settings", "ic_settings.png", self.open_settings, hover=self.theme_panel)

        self.update_widgets()

    def create_tb_btn(self, text, icon_name, command, hover):
        icon = self.load_icon(icon_name, size=(32, 32))
        btn_text = "" if icon else text
        btn = ctk.CTkButton(self.taskbar, text=btn_text, image=icon, width=65, height=65, corner_radius=20, fg_color="transparent", hover_color=hover, command=command)
        btn.pack(side="left", padx=8, pady=5)

    def update_widgets(self):
        try:
            if hasattr(self, 'desk_time') and self.desk_time.winfo_exists():
                self.desk_time.configure(text=time.strftime('%I:%M %p'))
                if psutil and psutil.sensors_battery():
                    batt = psutil.sensors_battery()
                    plugged = "⚡" if batt.power_plugged else "🔋"
                    color = "#10B981" if batt.power_plugged or batt.percent > 20 else "#EA4335"
                    self.desk_batt.configure(text=f"{plugged} {int(batt.percent)}%", text_color=color)
        except: pass
        self.after(1000, self.update_widgets)

    # ==========================================
    # WINDOW MANAGER ENGINE
    # ==========================================
    def launch_app_frame(self, app_title):
        self.desktop.pack_forget()
        if self.current_app: 
            self.app_is_open = False
            self.current_app.destroy()
            
        self.app_is_open = True
        self.current_app = ctk.CTkFrame(self.main_view, corner_radius=20, fg_color=self.theme_bg)
        self.current_app.place(relx=0.02, rely=1.5, relwidth=0.96, relheight=0.96)
        
        top_nav = ctk.CTkFrame(self.current_app, height=50, corner_radius=20, fg_color=self.theme_panel)
        top_nav.pack(fill="x", side="top", padx=10, pady=10)
        
        back_icon = self.load_icon("ic_back.png", (24,24))
        ctk.CTkButton(top_nav, text=" Desktop", image=back_icon, width=120, height=40, corner_radius=15, fg_color="transparent", hover_color="#28354D", font=("Arial", 14, "bold"), command=self.close_app).pack(side="left", padx=10, pady=5)
        ctk.CTkLabel(top_nav, text=app_title, font=("Helvetica", 18, "bold"), text_color=self.theme_accent).pack(side="left", padx=20)
        
        app_content = ctk.CTkFrame(self.current_app, corner_radius=20, fg_color=self.theme_panel)
        app_content.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        self.animate_ease_out(self.current_app, 1.5, 0.02)
        return app_content

    def animate_ease_out(self, frame, current_y, target_y):
        if not self.app_is_open: return 
        diff = current_y - target_y
        if diff > 0.005:
            current_y -= diff * 0.2
            try: frame.place(relx=0.02, rely=current_y, relwidth=0.96, relheight=0.96)
            except: return
            self.after(16, self.animate_ease_out, frame, current_y, target_y) 
        else:
            try: frame.place(relx=0.02, rely=target_y, relwidth=0.96, relheight=0.96)
            except: pass

    def close_app(self):
        self.app_is_open = False
        if self.current_app:
            self.current_app.destroy()
            self.current_app = None
        self.desktop.pack(fill="both", expand=True)

    # ==========================================
    # WWW SCRAPER SEARCH HUB
    # ==========================================

    def open_browser(self):
        """Live Web Scraper - Pulls real internet links and formats them into a native UI."""
        app = self.launch_app_frame("World Wide Web Hub")
        if not HAS_SCRAPER: 
            return ctk.CTkLabel(app, text="Missing Scraper Engine.\nRun: python3 -m pip install beautifulsoup4", text_color="#EA4335", font=("Arial", 18)).pack(pady=50)
        
        hub_frame = ctk.CTkFrame(app, fg_color="transparent")
        hub_frame.pack(fill="both", expand=True, pady=20, padx=50)
        
        logo = ctk.CTkFrame(hub_frame, fg_color="transparent")
        logo.pack(pady=(0,20))
        ctk.CTkLabel(logo, text="G", font=("Helvetica", 60, "bold"), text_color=self.theme_accent).pack(side="left")
        ctk.CTkLabel(logo, text="o", font=("Helvetica", 60, "bold"), text_color=self.theme_red).pack(side="left")
        ctk.CTkLabel(logo, text="o", font=("Helvetica", 60, "bold"), text_color=self.theme_yellow).pack(side="left")
        ctk.CTkLabel(logo, text="g", font=("Helvetica", 60, "bold"), text_color=self.theme_accent).pack(side="left")
        ctk.CTkLabel(logo, text="l", font=("Helvetica", 60, "bold"), text_color=self.theme_green).pack(side="left")
        ctk.CTkLabel(logo, text="e", font=("Helvetica", 60, "bold"), text_color=self.theme_red).pack(side="left")
        
        search_bar = ctk.CTkFrame(hub_frame, height=70, corner_radius=35, fg_color=self.theme_bg, border_width=2, border_color=self.theme_panel)
        search_bar.pack(fill="x", padx=80)
        
        url_entry = ctk.CTkEntry(search_bar, font=("Arial", 20), height=60, fg_color="transparent", border_width=0, placeholder_text="Search the World Wide Web...")
        url_entry.pack(side="left", fill="x", expand=True, padx=20)

        results_frame = ctk.CTkScrollableFrame(hub_frame, fg_color="transparent")
        results_frame.pack(fill="both", expand=True, pady=20, padx=20)

        def execute_search(event=None):
            query = url_entry.get()
            if not query: return
            
            for widget in results_frame.winfo_children(): widget.destroy()

            status_lbl = ctk.CTkLabel(results_frame, text=f"Scraping the web for '{query}'...", font=("Courier", 16), text_color=self.theme_accent)
            status_lbl.pack(pady=20)
            self.update()

            def fetch_web_data():
                try:
                    # We spoof a standard browser and ping the raw HTML search index
                    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
                    url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}"
                    res = requests.get(url, headers=headers, timeout=10)
                    soup = BeautifulSoup(res.text, 'html.parser')
                    
                    if status_lbl.winfo_exists(): status_lbl.destroy()
                    
                    results_found = False
                    
                    # Parse the Search Engine Results Page (SERP)
                    for result in soup.find_all('div', class_='result'):
                        title_tag = result.find('h2', class_='result__title')
                        snippet_tag = result.find('a', class_='result__snippet')
                        
                        if title_tag and snippet_tag:
                            results_found = True
                            a_tag = title_tag.find('a')
                            title = a_tag.text if a_tag else "Unknown Title"
                            link = a_tag['href'] if a_tag else ""
                            snippet = snippet_tag.text
                            
                            # Clean up redirect URLs
                            if link.startswith("//duckduckgo"): link = "https:" + link
                            
                            # Build the Native UI Card for this website
                            card = ctk.CTkFrame(results_frame, fg_color=self.theme_bg, corner_radius=15, border_width=1, border_color=self.theme_panel)
                            card.pack(fill="x", pady=10, padx=10, ipadx=15, ipady=15)
                            
                            ctk.CTkLabel(card, text=title, font=("Helvetica", 20, "bold"), text_color=self.theme_accent, anchor="w", cursor="hand2").pack(fill="x")
                            ctk.CTkLabel(card, text=link, font=("Courier", 12), text_color=self.theme_green, anchor="w").pack(fill="x", pady=(2, 10))
                            
                            snip_box = ctk.CTkTextbox(card, font=("Arial", 14), fg_color="transparent", text_color=self.theme_text, wrap="word", height=60)
                            snip_box.pack(fill="x")
                            snip_box.insert("0.0", snippet)
                            snip_box.configure(state="disabled")
                            
                            # Make the card click-able to route to native Safari/Chrome safely
                            def open_link(event, url=link): webbrowser.open(url)
                            card.bind("<Button-1>", open_link)

                    if not results_found:
                        ctk.CTkLabel(results_frame, text="No web results found. Check your connection.", text_color=self.theme_red, font=("Arial", 18)).pack(pady=20)

                except Exception as e:
                    if status_lbl.winfo_exists(): status_lbl.destroy()
                    ctk.CTkLabel(results_frame, text=f"Network Scraper Error: {e}", text_color=self.theme_red, font=("Arial", 18)).pack(pady=20)

            # Threaded to prevent OS freeze while web scraping
            threading.Thread(target=fetch_web_data).start()

        url_entry.bind("<Return>", execute_search)
        ctk.CTkButton(search_bar, text="Search WWW", height=50, corner_radius=25, font=("Arial", 16, "bold"), fg_color=self.theme_accent, hover_color="#2563EB", command=execute_search).pack(side="right", padx=8, pady=8)

    # ==========================================
    # OTHER APPLICATIONS
    # ==========================================
    def open_ai(self):
        app = self.launch_app_frame("MarkAI - System Core")
        header = ctk.CTkLabel(app, text="MarkAI Online", font=("Helvetica", 32, "bold"), text_color=self.theme_accent)
        header.pack(pady=(40, 10))
        chat_box = ctk.CTkTextbox(app, font=("Arial", 16), fg_color=self.theme_bg, text_color=self.theme_text, corner_radius=15)
        chat_box.pack(fill="both", expand=True, padx=40, pady=10)
        chat_box.insert("end", "Awaiting commands...\n\n")
        
        def process_ai_logic(query):
            chat_box.insert("end", f"You: {query}\n")
            q = query.lower()
            resp = ""
            if "browser" in q or "google" in q or "search" in q:
                resp = "Opening Web Search Hub."
                self.after(1000, self.open_browser)
            elif "weather" in q:
                resp = "Checking atmospheric data."
                self.after(1000, self.open_weather)
            elif "who is" in q or "what is" in q:
                if HAS_SMART_AI:
                    try:
                        search_term = q.replace("who is", "").replace("what is", "").strip()
                        chat_box.insert("end", f"MarkAI: Scanning Wikipedia...\n")
                        self.update()
                        resp = wikipedia.summary(search_term, sentences=2)
                    except: resp = "I couldn't find a match for that."
                else: resp = "Knowledge engine offline."
            elif "hello" in q or "hi" in q: resp = "Hello! I am MarkAI."
            else: resp = "I heard you, but I don't have a protocol for that yet."

            chat_box.insert("end", f"MarkAI: {resp}\n\n")
            chat_box.see("end")
            self.speak(resp)

        def text_submit(event=None):
            q = query_entry.get()
            if not q: return
            query_entry.delete(0, 'end')
            threading.Thread(target=process_ai_logic, args=(q,)).start()

        def voice_submit():
            if not HAS_SMART_AI: return chat_box.insert("end", "Voice Engine missing.\n")
            header.configure(text="Listening...", text_color="#EA4335")
            self.update()
            def listen_thread():
                with sr.Microphone() as source:
                    self.recognizer.adjust_for_ambient_noise(source)
                    try:
                        audio = self.recognizer.listen(source, timeout=5)
                        text = self.recognizer.recognize_google(audio)
                        if header.winfo_exists(): header.configure(text="Processing...", text_color=self.theme_accent)
                        process_ai_logic(text)
                    except:
                        if header.winfo_exists(): header.configure(text="MarkAI Online", text_color=self.theme_accent)
                        chat_box.insert("end", "MarkAI: Voice recognition timed out.\n\n")
            threading.Thread(target=listen_thread).start()

        input_frame = ctk.CTkFrame(app, fg_color="transparent")
        input_frame.pack(fill="x", padx=40, pady=(0, 40))
        query_entry = ctk.CTkEntry(input_frame, font=("Arial", 16), height=55, corner_radius=20, placeholder_text="Type a command...")
        query_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        query_entry.bind("<Return>", text_submit)
        
        mic_icon = self.load_icon("ic_mic.png", size=(28, 28))
        ctk.CTkButton(input_frame, text="" if mic_icon else "Speak", image=mic_icon, width=55, height=55, corner_radius=25, fg_color=self.theme_accent, hover_color="#2563EB", command=voice_submit).pack(side="right")

    def open_calc(self):
        app = self.launch_app_frame("Calculator")
        display = ctk.CTkEntry(app, font=("Arial", 40), justify="right", height=70, corner_radius=15)
        display.pack(fill="x", padx=100, pady=30)
        grid = ctk.CTkFrame(app, fg_color="transparent")
        grid.pack(expand=True)
        buttons = ['7', '8', '9', '/', '4', '5', '6', '*', '1', '2', '3', '-', 'C', '0', '=', '+']
        r, c = 0, 0
        for b in buttons:
            def on_click(char=b):
                if char == 'C': display.delete(0, 'end')
                elif char == '=':
                    try: 
                        ans = str(eval(display.get()))
                        display.delete(0, 'end')
                        display.insert(0, ans)
                    except: 
                        display.delete(0, 'end')
                        display.insert(0, "Error")
                else: display.insert('end', char)
            color = self.theme_bg
            if b in ['/', '*', '-', '+', '=']: color = self.theme_accent
            if b == 'C': color = "#EA4335"
            ctk.CTkButton(grid, text=b, width=90, height=90, corner_radius=20, font=("Arial", 28, "bold"), fg_color=color, hover_color="#28354D", command=on_click).grid(row=r, column=c, padx=8, pady=8)
            c += 1
            if c > 3: c, r = 0, r + 1

    def open_weather(self):
        app = self.launch_app_frame("Atmospheric Conditions")
        card = ctk.CTkFrame(app, fg_color=self.theme_bg, corner_radius=20)
        card.pack(pady=50, padx=50, fill="both", expand=True)
        ctk.CTkLabel(card, text="Lagos, Nigeria", font=("Helvetica", 36, "bold"), text_color=self.theme_accent).pack(pady=(40, 10))
        temp_lbl = ctk.CTkLabel(card, text="--°C", font=("Helvetica", 80, "bold"), text_color=self.theme_text)
        temp_lbl.pack()
        desc_lbl = ctk.CTkLabel(card, text="Fetching data...", font=("Arial", 24), text_color="gray")
        desc_lbl.pack(pady=10)
        details = ctk.CTkFrame(card, fg_color="transparent")
        details.pack(pady=30)
        hum_lbl = ctk.CTkLabel(details, text="Humidity: --%", font=("Arial", 18), text_color=self.theme_accent)
        hum_lbl.pack(side="left", padx=20)
        wind_lbl = ctk.CTkLabel(details, text="Wind: -- km/h", font=("Arial", 18), text_color="#34A853")
        wind_lbl.pack(side="left", padx=20)

        def fetch_json_weather():
            try:
                response = requests.get("https://wttr.in/Lagos?format=j1", timeout=5).json()
                curr = response['current_condition'][0]
                if temp_lbl.winfo_exists():
                    temp_lbl.configure(text=f"{curr['temp_C']}°C")
                    desc_lbl.configure(text=curr['weatherDesc'][0]['value'])
                    hum_lbl.configure(text=f"Humidity: {curr['humidity']}%")
                    wind_lbl.configure(text=f"Wind: {curr['windspeedKmph']} km/h")
            except: 
                if desc_lbl.winfo_exists(): desc_lbl.configure(text="Satellite Uplink Failed.", text_color="#EA4335")
        threading.Thread(target=fetch_json_weather).start()

    def open_file_explorer(self):
        app = self.launch_app_frame("File System")
        path_label = ctk.CTkLabel(app, text="", font=("Courier", 14, "bold"), text_color=self.theme_accent)
        path_label.pack(pady=10)
        split = ctk.CTkFrame(app, fg_color="transparent")
        split.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        file_frame = ctk.CTkScrollableFrame(split, fg_color=self.theme_bg, corner_radius=15, width=500)
        file_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        preview = ctk.CTkFrame(split, fg_color=self.theme_bg, corner_radius=15, width=300)
        preview.pack(side="right", fill="both", expand=False)
        p_label = ctk.CTkLabel(preview, text="Image Preview", text_color="gray")
        p_label.pack(expand=True)

        ic_folder = self.load_icon("ic_folder.png", (24,24))
        ic_file = self.load_icon("ic_file.png", (24,24))

        def load_directory(t_path):
            if not file_frame.winfo_exists(): return
            path_label.configure(text=f"Location: {t_path}")
            for w in file_frame.winfo_children(): w.destroy()
            try: p_label.configure(image=None, text="Image Preview") 
            except: pass
            
            if t_path != "/":
                ctk.CTkButton(file_frame, text="  .. Go Up", image=self.load_icon("ic_back.png", (16,16)), fg_color="transparent", hover_color="#28354D", anchor="w", command=lambda: load_directory(os.path.dirname(t_path))).pack(fill="x", pady=2, padx=5)
            try:
                for item in sorted(os.listdir(t_path)):
                    if item.startswith('.'): continue
                    item_path = os.path.join(t_path, item)
                    is_file = os.path.isfile(item_path)
                    def on_click(p=item_path, f=is_file): 
                        if f:
                            if p.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')) and Image:
                                try:
                                    img = ctk.CTkImage(light_image=Image.open(p), size=(250, 250))
                                    p_label.configure(image=img, text="")
                                except: subprocess.call(['open', p])
                            else: subprocess.call(['open', p])
                        else: load_directory(p)
                    ctk.CTkButton(file_frame, text=f"  {item}", image=ic_file if is_file else ic_folder, fg_color="transparent", hover_color="#28354D", anchor="w", height=35, command=on_click).pack(fill="x", pady=2, padx=5)
            except: pass
        load_directory(os.getcwd())

    def open_terminal(self):
        app = self.launch_app_frame("Root Terminal")
        output = ctk.CTkTextbox(app, font=("Courier", 16), fg_color="#000", text_color="#34A853", corner_radius=15)
        output.pack(fill="both", expand=True, padx=20, pady=20)
        output.insert("end", f"Shell Connected.\nCWD: {self.term_cwd}\n> ")
        output.configure(state="disabled")
        def run_cmd(event=None):
            cmd = entry.get()
            entry.delete(0, 'end')
            output.configure(state="normal")
            output.insert("end", f"{cmd}\n")
            if cmd.startswith("cd "):
                try: os.chdir(cmd[3:].strip()); self.term_cwd = os.getcwd()
                except Exception as e: output.insert("end", f"Error: {e}\n")
            else:
                try:
                    res = subprocess.run(cmd, shell=True, text=True, capture_output=True, cwd=self.term_cwd)
                    if res.stdout: output.insert("end", res.stdout)
                    if res.stderr: output.insert("end", res.stderr)
                except Exception as e: output.insert("end", f"Error: {e}\n")
            output.insert("end", f"\n{self.term_cwd} > ")
            output.see("end")
            output.configure(state="disabled")
        entry = ctk.CTkEntry(app, font=("Courier", 16), height=55, corner_radius=15)
        entry.pack(fill="x", padx=20, pady=(0, 20))
        entry.bind("<Return>", run_cmd)

    def open_tasks(self):
        app = self.launch_app_frame("Task Manager")
        if not psutil: return
        card = ctk.CTkFrame(app, fg_color=self.theme_bg, corner_radius=20)
        card.pack(pady=40, padx=40, fill="both", expand=True)
        c_lbl = ctk.CTkLabel(card, text="CPU: 0%", font=("Courier", 48, "bold"), text_color=self.theme_accent)
        c_lbl.pack(pady=(50, 10))
        c_bar = ctk.CTkProgressBar(card, width=500, height=25, progress_color=self.theme_accent, fg_color=self.theme_panel)
        c_bar.pack(pady=10)
        r_lbl = ctk.CTkLabel(card, text="RAM: 0%", font=("Courier", 48, "bold"), text_color="#34A853")
        r_lbl.pack(pady=(40, 10))
        r_bar = ctk.CTkProgressBar(card, width=500, height=25, progress_color="#34A853", fg_color=self.theme_panel)
        r_bar.pack(pady=10)
        def update_stats():
            if self.current_app and c_lbl.winfo_exists():
                c_perc, r_perc = psutil.cpu_percent(), psutil.virtual_memory().percent
                c_lbl.configure(text=f"CPU: {c_perc}%"); c_bar.set(c_perc / 100)
                r_lbl.configure(text=f"RAM: {r_perc}%"); r_bar.set(r_perc / 100)
                self.after(1000, update_stats)
        update_stats()

    def open_notes(self):
        app = self.launch_app_frame("Notes")
        textbox = ctk.CTkTextbox(app, font=("Arial", 16), fg_color=self.theme_bg, text_color=self.theme_text, corner_radius=15)
        textbox.pack(fill="both", expand=True, padx=20, pady=20)
        if os.path.exists("MarkOS_Notes.txt"):
            with open("MarkOS_Notes.txt", "r") as f: textbox.insert("0.0", f.read())
        def save():
            with open("MarkOS_Notes.txt", "w") as f: f.write(textbox.get("0.0", "end"))
        ctk.CTkButton(app, text="Save Document", width=200, height=45, font=("Arial", 14, "bold"), fg_color=self.theme_accent, corner_radius=15, command=save).pack(pady=(0, 20))

    def open_music(self):
        app = self.launch_app_frame("Media Engine")
        st = ctk.CTkLabel(app, text="Awaiting Audio", font=("Helvetica", 28, "bold"), text_color=self.theme_text)
        st.pack(pady=(100, 30))
        def load():
            p = filedialog.askopenfilename(filetypes=[("Audio", "*.mp3 *.wav")])
            if p: subprocess.Popen(["afplay", p]); st.configure(text=f"Playing:\n{os.path.basename(p)}")
        def stop(): subprocess.run(["killall", "afplay"]); st.configure(text="Terminated")
        f = ctk.CTkFrame(app, fg_color="transparent")
        f.pack(pady=20)
        ctk.CTkButton(f, text="Load Media", width=150, height=50, corner_radius=15, fg_color=self.theme_accent, command=load).pack(side="left", padx=10)
        ctk.CTkButton(f, text="Halt Engine", width=150, height=50, corner_radius=15, fg_color="#EA4335", command=stop).pack(side="left", padx=10)

    def open_settings(self):
        app = self.launch_app_frame("Settings")
        ctk.CTkLabel(app, text="Personalization", font=("Arial", 28, "bold"), text_color=self.theme_accent).pack(pady=30)
        def set_wp():
            p = filedialog.askopenfilename(filetypes=[("Image", "*.png *.jpg *.jpeg")])
            if p and Image: self.bg_label.configure(image=ctk.CTkImage(light_image=Image.open(p), size=(1920, 1080)))
        ctk.CTkButton(app, text="Update Wallpaper", height=50, corner_radius=15, command=set_wp).pack(pady=20)

if __name__ == "__main__":
    ctk.set_appearance_mode("dark")  
    os_app = MarkOS()
    os_app.mainloop()