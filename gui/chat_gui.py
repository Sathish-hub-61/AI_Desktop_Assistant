# gui/chat_gui.py
import customtkinter as ctk
import customtkinter as ctk
import threading
from modules.speech_engine import SpeechEngine
from modules.nlp_engine import NLPEngine
from config.settings import log_history

# Set dark theme with black background and neon blue accent
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

class ChatBubble(ctk.CTkFrame):
    def __init__(self, master, text, is_user=True, **kwargs):
        super().__init__(master, **kwargs)
        self.is_user = is_user
        self.text = text
        self.configure(corner_radius=15, fg_color="#1a1a1a" if not is_user else "#0047ab")
        self.label = ctk.CTkLabel(self, text=text, wraplength=400, justify="left" if not is_user else "right",
                                  text_color="white", font=ctk.CTkFont(family="Segoe UI", size=11))
        self.label.pack(padx=10, pady=6)

class ScrollableFrame(ctk.CTkScrollableFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.columnconfigure(0, weight=1)

class App(ctk.CTk):
    def __init__(self, width=960, height=640):
        super().__init__()
        self.title("AI Desktop Assistant")
        self.geometry(f"{width}x{height}")
        self.minsize(600, 400)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # Fonts
        self.title_font = ctk.CTkFont(family="Segoe UI", size=16, weight="bold")
        self.button_font = ctk.CTkFont(family="Segoe UI", size=12)

        # Sidebar (left)
        self.sidebar = ctk.CTkFrame(self, width=180, fg_color="#000000")
        self.sidebar.grid(row=0, column=0, rowspan=3, sticky="ns")
        self.sidebar.grid_propagate(False)

        # Sidebar buttons
        self.btn_weather = ctk.CTkButton(self.sidebar, text="Weather", corner_radius=20, fg_color="#0047ab",
                                         hover_color="#0066ff", font=self.button_font,
                                         command=lambda: self._send_text("weather in india"))
        self.btn_weather.pack(pady=(30, 10), padx=20, fill="x")

        self.btn_news = ctk.CTkButton(self.sidebar, text="News", corner_radius=20, fg_color="#0047ab",
                                      hover_color="#0066ff", font=self.button_font,
                                      command=lambda: self._send_text("news headlines"))
        self.btn_news.pack(pady=10, padx=20, fill="x")

        self.btn_list_files = ctk.CTkButton(self.sidebar, text="List Files", corner_radius=20, fg_color="#0047ab",
                                            hover_color="#0066ff", font=self.button_font,
                                            command=lambda: self._send_text("list files desktop"))
        self.btn_list_files.pack(pady=10, padx=20, fill="x")

        self.btn_list_tasks = ctk.CTkButton(self.sidebar, text="List Tasks", corner_radius=20, fg_color="#0047ab",
                                            hover_color="#0066ff", font=self.button_font,
                                            command=lambda: self._send_text("list my tasks"))
        self.btn_list_tasks.pack(pady=10, padx=20, fill="x")

        # Top bar
        self.topbar = ctk.CTkFrame(self, height=50, fg_color="#000000")
        self.topbar.grid(row=0, column=1, sticky="ew")
        self.topbar.grid_propagate(False)
        self.lbl_title = ctk.CTkLabel(self.topbar, text="AI Desktop Assistant", font=self.title_font, text_color="#00ffff")
        self.lbl_title.pack(padx=20, pady=10, anchor="w")

        # Chat frame (scrollable)
        self.chat_frame = ScrollableFrame(self, fg_color="#121212")
        self.chat_frame.grid(row=1, column=1, sticky="nsew", padx=10, pady=10)

        # Bottom input area
        self.bottom_frame = ctk.CTkFrame(self, height=60, fg_color="#000000")
        self.bottom_frame.grid(row=2, column=1, sticky="ew", padx=10, pady=(0,10))
        self.bottom_frame.grid_propagate(False)
        self.bottom_frame.grid_columnconfigure(0, weight=1)

        self.entry = ctk.CTkEntry(self.bottom_frame, placeholder_text="Type your message here...",
                                  corner_radius=20, font=self.button_font)
        self.entry.grid(row=0, column=0, sticky="ew", padx=(10, 5), pady=10)
        self.entry.bind("<Return>", lambda e: self.on_send())

        self.send_btn = ctk.CTkButton(self.bottom_frame, text="Send", corner_radius=20, fg_color="#0047ab",
                                      hover_color="#0066ff", font=self.button_font, command=self.on_send)
        self.send_btn.grid(row=0, column=1, padx=(5, 10), pady=10)

        self.mic_btn = ctk.CTkButton(self.bottom_frame, text="🎤", width=40, height=40, corner_radius=20,
                                     fg_color="#0047ab", hover_color="#0066ff", font=self.button_font,
                                     command=self.on_mic)
        self.mic_btn.grid(row=0, column=2, padx=(0, 10), pady=10)

        # Core components
        self.speech = SpeechEngine()
        self.nlp = NLPEngine()

        # Store chat bubbles for scrolling
        self.chat_bubbles = []

    def run(self):
        self.mainloop()

    def _append_chat(self, who: str, text: str):
        bubble = ChatBubble(self.chat_frame, text, is_user=(who == "You"))
        bubble.pack(anchor="e" if who == "You" else "w", pady=5, padx=10)
        self.chat_bubbles.append(bubble)
        self.chat_frame.update_idletasks()
        # Fix scrolling to bottom for CTkScrollableFrame
        self.chat_frame._scrollbar.set(1.0, 1.0)

    def _send_text(self, text: str):
        self.entry.delete(0, "end")
        self._append_chat("You", text)
        threading.Thread(target=self._process, args=(text,), daemon=True).start()

    def on_send(self):
        text = self.entry.get().strip()
        if not text:
            return
        self._send_text(text)

    def on_mic(self):
        self._append_chat("System", "Listening... (speak now)")
        threading.Thread(target=self._listen_and_handle, daemon=True).start()

    def _listen_and_handle(self):
        try:
            text = self.speech.listen_once()
            if not text:
                self._append_chat("Assistant", "I didn't catch that.")
                return
            self._append_chat("You", text)
            self._process(text)
        except Exception as e:
            self._append_chat("Assistant", f"Error with microphone: {e}")

    def _process(self, text: str):
        reply, intent = self.nlp.handle(text)
        if not reply:
            reply = "Sorry, I didn't get a response."
        self._append_chat("Assistant", reply)
        if hasattr(self, 'voice_reply_var') and self.voice_reply_var.get():
            try:
                self.speech.say(reply)
            except Exception:
                pass
        log_history(user_text=text, assistant_text=reply, intent=intent)
