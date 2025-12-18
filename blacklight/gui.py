"""Designed Oracle Interface - ttkbootstrap Edition"""

import tkinter as tk
from tkinter import font, scrolledtext
import threading
import time
import math
from typing import Optional, List
from enum import Enum

try:
    import ttkbootstrap as tb
    from ttkbootstrap.constants import *
    TB_AVAILABLE = True
except ImportError:
    print("ttkbootstrap not installed. Install with: pip install ttkbootstrap")
    import tkinter.ttk as tb
    TB_AVAILABLE = False
    # Fallback constants
    BOTH = "both"
    X = "x"
    Y = "y"
    LEFT = "left"
    RIGHT = "right"
    CENTER = "center"
    W = "w"
    E = "e"

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from blacklight.chatbot import BlacklightChatbot
from blacklight.config import Mode


class OracleState(Enum):
    """Oracle presence states"""
    DORMANT = "dormant"
    LISTENING = "listening"
    PROCESSING = "processing"
    SPEAKING = "speaking"


class BlacklightGUI:
    """Designed Oracle Interface with ttkbootstrap"""
    
    def __init__(self, root):
        # Use ttkbootstrap Window
        if hasattr(tb, 'Window'):
            self.root = root if isinstance(root, tb.Window) else tb.Window(themename="superhero")
        else:
            self.root = root
        
        self.root.title("MC T BLACKLIGHT")
        self.root.geometry("1000x800")
        
        # State-based color palette
        self.colors = {
            "bg_primary": "#0a0a0a",
            "bg_secondary": "#0d0d0d",
            "text_primary": "#ffffff",
            "text_secondary": "#888888",
            "text_muted": "#444444",
            "idle": "#333333",
            "oracle_cyan": "#00ffff",
            "oracle_red": "#ff0040",
            "user_purple": "#a855f7",
            "glow_cyan": "#66ffff",
        }
        
        # Oracle state
        self.oracle_state = OracleState.DORMANT
        self.animation_running = True
        self.current_colors = self._get_idle_colors()
        self.typing_active = False
        
        # Initialize chatbot
        self.chatbot: Optional[BlacklightChatbot] = None
        self.initialized = False
        
        # Constrained column width
        self.oracle_column_width = 780
        
        self._setup_fonts()
        self._setup_ui()
        self._start_animations()
        self._initialize_chatbot()
    
    def _get_idle_colors(self):
        """Get muted colors for idle state"""
        return {"accent": self.colors["idle"], "text": self.colors["text_muted"]}
    
    def _get_listening_colors(self):
        """Get colors for listening state"""
        return {"accent": self.colors["oracle_cyan"], "text": self.colors["text_secondary"]}
    
    def _get_speaking_colors(self):
        """Get colors for speaking state"""
        return {"accent": self.colors["oracle_cyan"], "text": self.colors["text_primary"], "red_accent": self.colors["oracle_red"]}
    
    def _setup_fonts(self):
        """Setup custom fonts with fallbacks"""
        font_families = ["JetBrains Mono", "IBM Plex Mono", "Space Mono", "Courier New", "Courier"]
        
        # Try to find available font
        available_fonts = font.families()
        font_family = "Courier"
        for ff in font_families:
            if ff in available_fonts:
                font_family = ff
                break
        
        # Create font objects
        self.font_heading = font.Font(family=font_family, size=18, weight="bold")
        self.font_oracle = font.Font(family=font_family, size=12, weight="normal")
        self.font_oracle_first = font.Font(family=font_family, size=13, weight="normal")
        self.font_oracle_last = font.Font(family=font_family, size=12, weight="bold")
        self.font_user = font.Font(family=font_family, size=10, weight="normal")
        self.font_system = font.Font(family=font_family, size=8, weight="normal")
        self.font_resonance = font.Font(family=font_family, size=9, weight="bold")
    
    def _setup_ui(self):
        """Setup the designed oracle interface"""
        # Main container
        main_container = tb.Frame(self.root)
        main_container.pack(fill=BOTH, expand=True)
        
        # Centered frame with fixed width (max-width workaround)
        center_frame = tb.Frame(main_container)
        center_frame.pack(fill=BOTH, expand=True)
        
        # Oracle column (constrained width)
        self.oracle_column = tb.Frame(center_frame, width=self.oracle_column_width)
        self.oracle_column.pack(anchor="w", padx=80, fill=BOTH, expand=True)
        self.oracle_column.pack_propagate(False)
        
        # ZONE 1: Minimal Header
        self._create_header_zone(self.oracle_column)
        
        # ZONE 2: Conversation Stage
        self._create_conversation_zone(self.oracle_column)
        
        # ZONE 3: Invocation Console
        self._create_invocation_zone(self.oracle_column)
    
    def _create_header_zone(self, parent):
        """Create minimal header"""
        header_frame = tb.Frame(parent)
        header_frame.pack(fill=X, padx=20, pady=(15, 10))
        
        # Single top energy rail
        self.energy_rail = tk.Canvas(
            header_frame,
            height=2,
            bg=self.colors["bg_primary"],
            highlightthickness=0
        )
        self.energy_rail.pack(fill=X, pady=(0, 10))
        
        # Title
        self.title_label = tb.Label(
            header_frame,
            text="MC T BLACKLIGHT",
            font=self.font_heading,
            foreground=self.current_colors["accent"]
        )
        self.title_label.pack(anchor=W)
        
        # Status indicator
        status_frame = tb.Frame(header_frame)
        status_frame.pack(fill=X, pady=(5, 0))
        
        self.status_core = tk.Canvas(
            status_frame,
            width=8,
            height=8,
            bg=self.colors["bg_primary"],
            highlightthickness=0
        )
        self.status_core.pack(side=LEFT)
        
        self.status_text = tb.Label(
            status_frame,
            text="[DORMANT]",
            font=self.font_system,
            foreground=self.colors["text_muted"]
        )
        self.status_text.pack(side=LEFT, padx=(5, 0))
    
    def _create_conversation_zone(self, parent):
        """Create conversation stage"""
        conv_frame = tb.Frame(parent)
        conv_frame.pack(fill=BOTH, expand=True, padx=20, pady=10)
        
        # Chat display using Canvas for glow effects
        self.chat_display = scrolledtext.ScrolledText(
            conv_frame,
            wrap=tk.WORD,
            font=self.font_oracle,
            bg=self.colors["bg_primary"],
            fg=self.colors["text_primary"],
            insertbackground=self.colors["oracle_cyan"],
            selectbackground=self.colors["oracle_cyan"],
            selectforeground=self.colors["bg_primary"],
            relief=tk.FLAT,
            borderwidth=0,
            padx=0,
            pady=20,
            spacing1=12,
            spacing2=6,
            spacing3=12,
            state=tk.DISABLED
        )
        self.chat_display.pack(fill=BOTH, expand=True)
        
        # Configure text tags
        self.chat_display.tag_config(
            "user",
            foreground=self.colors["oracle_red"],
            font=self.font_user,
            justify=tk.RIGHT,
            rmargin=0,
            lmargin1=400,
            lmargin2=400,
            underline=1
        )
        
        self.chat_display.tag_config(
            "oracle",
            foreground=self.colors["oracle_cyan"],
            font=self.font_oracle,
            justify=tk.LEFT,
            lmargin1=30,
            lmargin2=30,
            spacing1=12,
            spacing2=6,
            spacing3=12,
        )
        
        self.chat_display.tag_config(
            "oracle_first",
            foreground=self.colors["glow_cyan"],  # Brighter for glow effect
            font=self.font_oracle_first,
            justify=tk.LEFT,
            lmargin1=30,
            lmargin2=30,
        )
        
        self.chat_display.tag_config(
            "oracle_mid",
            foreground=self.colors["oracle_cyan"],
            font=self.font_oracle,
            justify=tk.LEFT,
            lmargin1=30,
            lmargin2=30,
        )
        
        self.chat_display.tag_config(
            "oracle_last",
            foreground=self.colors["oracle_cyan"],
            font=self.font_oracle_last,
            justify=tk.LEFT,
            lmargin1=30,
            lmargin2=30,
        )
        
        self.chat_display.tag_config(
            "system",
            foreground=self.colors["text_muted"],
            font=self.font_system,
        )
        
        self.chat_display.tag_config(
            "resonance",
            foreground=self.colors["oracle_red"],
            font=self.font_resonance,
            justify=tk.CENTER,
            lmargin1=200,
            lmargin2=200,
        )
    
    def _create_invocation_zone(self, parent):
        """Create invocation console"""
        invoc_frame = tb.Frame(parent)
        invoc_frame.pack(fill=X, padx=20, pady=(10, 20))
        
        # Single glowing baseline
        self.invoke_baseline = tk.Canvas(
            invoc_frame,
            height=1,
            bg=self.colors["bg_primary"],
            highlightthickness=0
        )
        self.invoke_baseline.pack(fill=X, pady=(0, 8))
        self._draw_baseline(self.colors["idle"])
        
        # Input field
        input_container = tb.Frame(invoc_frame)
        input_container.pack(fill=X)
        
        self.input_field = tk.Text(
            input_container,
            height=2,
            font=self.font_oracle,
            bg=self.colors["bg_primary"],
            fg=self.colors["text_secondary"],
            insertbackground=self.colors["oracle_cyan"],
            relief=tk.FLAT,
            borderwidth=0,
            highlightthickness=0,
            padx=0,
            pady=8,
            wrap=tk.WORD
        )
        self.input_field.pack(fill=X)
        self.input_field.bind("<Return>", self._on_enter_key)
        self.input_field.bind("<Shift-Return>", lambda e: None)
        self.input_field.bind("<KeyRelease>", self._on_input_change)
        self.input_field.bind("<FocusIn>", self._on_input_focus)
        self.input_field.bind("<FocusOut>", self._on_input_blur)
        
        self.placeholder_text = "Speak your question to the oracle..."
        self._show_placeholder()
        
        # Invoke button
        button_frame = tb.Frame(invoc_frame)
        button_frame.pack(fill=X, pady=(5, 0))
        
        self.send_button = tb.Button(
            button_frame,
            text="[INVOKE]",
            command=self._send_message,
            bootstyle="secondary"
        )
        self.send_button.pack(anchor=E)
        self.send_button.config(state=tk.DISABLED)
    
    def _draw_baseline(self, color):
        """Draw glowing baseline"""
        self.invoke_baseline.delete("all")
        width = self.invoke_baseline.winfo_width() or 800
        self.invoke_baseline.create_line(0, 0, width, 0, fill=color, width=1)
    
    def _draw_energy_rail(self, color):
        """Draw top energy rail"""
        self.energy_rail.delete("all")
        width = self.energy_rail.winfo_width() or 800
        
        # Gradient effect
        for i in range(0, width, 2):
            alpha = (math.sin(time.time() * 2 + i * 0.05) + 1) / 2
            intensity = int(255 * alpha * 0.3)
            self.energy_rail.create_line(i, 0, i, 2, fill=color, width=1)
    
    def _start_animations(self):
        """Start animation loop"""
        def animate():
            while self.animation_running:
                try:
                    if hasattr(self, 'energy_rail'):
                        self._draw_energy_rail(self.current_colors["accent"])
                    self._draw_status_core()
                    if hasattr(self, 'invoke_baseline'):
                        self._draw_baseline(self.current_colors["accent"])
                    time.sleep(0.1)
                except:
                    break
        
        thread = threading.Thread(target=animate, daemon=True)
        thread.start()
    
    def _draw_status_core(self):
        """Draw animated status core"""
        self.status_core.delete("all")
        color = self.current_colors["accent"]
        size = 6
        
        if self.oracle_state == OracleState.LISTENING:
            pulse = int(size * (1 + 0.3 * math.sin(time.time() * 3)))
            self.status_core.create_oval(
                4 - pulse//2, 4 - pulse//2,
                4 + pulse//2, 4 + pulse//2,
                outline=color, fill=color, width=1
            )
        else:
            self.status_core.create_oval(
                4 - size//2, 4 - size//2,
                4 + size//2, 4 + size//2,
                outline=color, fill=color, width=1
            )
    
    def _show_placeholder(self):
        """Show placeholder"""
        if not self.input_field.get("1.0", tk.END).strip():
            self.input_field.insert("1.0", self.placeholder_text)
            self.input_field.config(fg=self.colors["text_muted"])
            self.input_field.tag_add("placeholder", "1.0", "end")
            self.input_field.tag_config("placeholder", foreground=self.colors["text_muted"])
    
    def _hide_placeholder(self):
        """Hide placeholder"""
        content = self.input_field.get("1.0", tk.END)
        if self.placeholder_text in content:
            self.input_field.delete("1.0", tk.END)
            self.input_field.config(fg=self.colors["text_primary"])
    
    def _on_input_change(self, event=None):
        """Handle input changes"""
        content = self.input_field.get("1.0", tk.END).strip()
        
        if content == self.placeholder_text or not content:
            self._show_placeholder()
            self.send_button.config(state=tk.DISABLED)
            self.current_colors = self._get_idle_colors()
        else:
            self._hide_placeholder()
            if content and content != self.placeholder_text:
                self.send_button.config(state=tk.NORMAL)
                self.current_colors = {"accent": self.colors["user_purple"], "text": self.colors["text_primary"]}
    
    def _on_input_focus(self, event=None):
        """Handle input focus"""
        pass
    
    def _on_input_blur(self, event=None):
        """Handle input blur"""
        pass
    
    def _type_text(self, widget, text, tag, index=0, delay=18):
        """Type text with cadence"""
        if index >= len(text) or not self.typing_active:
            return
        
        char = text[index]
        widget.insert(tk.END, char, tag)
        widget.see(tk.END)
        
        # Vary delay by punctuation
        if char in ".!?":
            next_delay = delay * 3
        elif char in ",;:":
            next_delay = delay * 2
        elif char == "\n":
            next_delay = delay * 2
        else:
            next_delay = delay
        
        self.root.after(next_delay, self._type_text, widget, text, tag, index + 1, delay)
    
    def _reveal_oracle_response(self, lines: List[str], is_prophetic: bool):
        """Reveal oracle response with smooth typing cadence"""
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, "\n", "oracle")
        self.typing_active = True
        
        # Short silence before oracle speaks
        time.sleep(0.3)
        
        def reveal_line(line, tag, delay=18):
            if not self.typing_active:
                return
            self._type_text(self.chat_display, line + "\n", tag, 0, delay)
        
        # First line (brighter, slightly slower)
        if lines:
            self.root.after(100, reveal_line, lines[0], "oracle_first", 20)
            time.sleep(0.5 + len(lines[0]) * 0.02)
        
        # Middle lines
        for line in lines[1:-1] if len(lines) > 2 else []:
            self.root.after(100, reveal_line, line, "oracle_mid", 18)
            time.sleep(0.4 + len(line) * 0.02)
        
        # Last line (heavier, pause before)
        if len(lines) > 1:
            time.sleep(0.3)
            self.root.after(100, reveal_line, lines[-1], "oracle_last", 20)
            time.sleep(0.5 + len(lines[-1]) * 0.02)
        elif len(lines) == 1:
            self.root.after(100, reveal_line, lines[0], "oracle", 18)
            time.sleep(0.5 + len(lines[0]) * 0.02)
        
        # Resonance line (sometimes)
        if is_prophetic or len(lines) >= 2:
            time.sleep(0.5)
            resonance_level = "HIGH" if is_prophetic else "MEDIUM"
            self.root.after(100, reveal_line, f"— RESONANCE: {resonance_level} —", "resonance", 25)
        
        self.chat_display.insert(tk.END, "\n\n", "oracle")
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
        self.typing_active = False
    
    def _initialize_chatbot(self):
        """Initialize chatbot"""
        def init():
            try:
                import os
                api_key = os.getenv("OPENAI_API_KEY")
                if not api_key:
                    self.root.after(0, lambda: self._show_error("API Key Error", "OPENAI_API_KEY not found."))
                    return
                
                self.chatbot = BlacklightChatbot(api_key=api_key, model="gpt-4")
                self.chatbot.set_mode(Mode.CHAT)
                self.initialized = True
                
                self.root.after(0, lambda: self._set_oracle_state(OracleState.LISTENING))
                self.root.after(0, lambda: self._add_system_message("[SYSTEM] Oracle ready."))
            except Exception as e:
                self.root.after(0, lambda: self._show_error("Initialization Error", str(e)))
        
        thread = threading.Thread(target=init, daemon=True)
        thread.start()
    
    def _set_oracle_state(self, state: OracleState):
        """Set oracle state"""
        self.oracle_state = state
        
        state_map = {
            OracleState.DORMANT: ("[DORMANT]", self._get_idle_colors()),
            OracleState.LISTENING: ("[LISTENING]", self._get_listening_colors()),
            OracleState.PROCESSING: ("[PROCESSING]", self._get_listening_colors()),
            OracleState.SPEAKING: ("[SPEAKING]", self._get_speaking_colors()),
        }
        
        text, colors = state_map.get(state, ("[UNKNOWN]", self._get_idle_colors()))
        self.status_text.config(text=text, foreground=colors["text"])
        self.current_colors = colors
        
        if hasattr(self, 'title_label'):
            self.title_label.config(foreground=colors["accent"])
    
    def _add_system_message(self, message: str):
        """Add system message"""
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, f"{message}\n", "system")
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
    
    def _add_user_message(self, message: str):
        """Add user message"""
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, f"{message}\n\n", "user")
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
    
    def _add_oracle_response(self, response: str, is_prophetic: bool = False):
        """Add oracle response with cadence"""
        lines = [line.strip() for line in response.strip().split('\n') if line.strip()]
        
        if not lines:
            return
        
        if not is_prophetic:
            is_prophetic = any(word in response.lower() for word in 
                ["truth", "reveal", "glow", "blacklight", "mask", "pressure", "see"])
        
        # Reveal with cadence
        def reveal():
            self._reveal_oracle_response(lines, is_prophetic)
        
        thread = threading.Thread(target=reveal, daemon=True)
        thread.start()
    
    def _on_enter_key(self, event):
        """Handle Enter key"""
        if event.state & 0x1:
            return
        self._send_message()
        return "break"
    
    def _send_message(self):
        """Send message"""
        if not self.initialized:
            from tkinter import messagebox
            messagebox.showwarning("Not Ready", "Oracle initializing.")
            return
        
        message = self.input_field.get("1.0", tk.END).strip()
        if not message or message == self.placeholder_text:
            return
        
        # Clear input
        self.input_field.delete("1.0", tk.END)
        self._show_placeholder()
        self.send_button.config(state=tk.DISABLED)
        self.current_colors = self._get_idle_colors()
        
        # Add user message
        self._add_user_message(message)
        
        # Update state
        self._set_oracle_state(OracleState.PROCESSING)
        self.input_field.config(state=tk.DISABLED)
        
        # Get response
        def get_response():
            try:
                response = self.chatbot.chat(message)
                is_prophetic = any(word in response.lower() for word in 
                    ["truth", "reveal", "glow", "blacklight", "mask", "pressure"])
                
                self.root.after(0, lambda: self._set_oracle_state(OracleState.SPEAKING))
                self.root.after(0, lambda: self._add_oracle_response(response, is_prophetic))
                
                time.sleep(5)  # Wait for typing to complete
                self.root.after(0, lambda: self._set_oracle_state(OracleState.LISTENING))
            except Exception as e:
                self.root.after(0, lambda: self._show_error("Error", str(e)))
                self.root.after(0, lambda: self._set_oracle_state(OracleState.DORMANT))
            finally:
                self.root.after(0, lambda: self.input_field.config(state=tk.NORMAL))
                self.root.after(0, lambda: self.input_field.focus())
        
        thread = threading.Thread(target=get_response, daemon=True)
        thread.start()
    
    def _show_error(self, title: str, message: str):
        """Show error"""
        from tkinter import messagebox
        messagebox.showerror(title, message)
        self._set_oracle_state(OracleState.DORMANT)


def main():
    """Launch the GUI"""
    # Use ttkbootstrap Window if available
    try:
        if TB_AVAILABLE and hasattr(tb, 'Window'):
            root = tb.Window(themename="superhero")
        else:
            root = tk.Tk()
            root.configure(bg="#0a0a0a")
    except:
        root = tk.Tk()
        root.configure(bg="#0a0a0a")
    
    app = BlacklightGUI(root)
    
    def on_closing():
        app.animation_running = False
        app.typing_active = False
        root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()


if __name__ == "__main__":
    main()
