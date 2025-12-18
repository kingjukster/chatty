"""Oracle stage widget - conversation theater"""

from PySide6.QtWidgets import QTextBrowser
from PySide6.QtCore import Qt, QTimer, Signal, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QTextCursor, QTextCharFormat, QTextBlockFormat
import re


class OracleStage(QTextBrowser):
    """Oracle conversation stage with role-based message rendering"""
    
    # Signal emitted when typing completes (for analytics)
    typing_complete = Signal(str)
    
    def __init__(self):
        super().__init__()
        self.setReadOnly(True)
        self.setOpenExternalLinks(False)
        
        # Typing animation
        self.typing_timer = QTimer()
        self.typing_queue = []
        self.typing_active = False
        
        # Set padding
        self.document().setDocumentMargin(24)  # Top padding
    
    def append_system_message(self, text: str):
        """Append system message (muted, small, tight)"""
        html = f"""
        <div style="color: #444444; font-size: 8pt; line-height: 1.3; 
                     margin: 8px 0; padding: 4px 0;">
            {self._escape_html(text)}
        </div>
        """
        self.append(html)
        self._scroll_to_bottom()
    
    def append_user_message(self, text: str):
        """Append user message (minimal invocation marker - no card, just intent)"""
        html = f"""
        <div style="text-align: right; color: #cc0033; font-size: 9pt; 
                     margin: 14px 0 18px 0; padding: 0; 
                     opacity: 0.85;
                     font-style: italic;">
            › {self._escape_html(text)}
        </div>
        """
        self.append(html)
        self._scroll_to_bottom()
    
    def append_oracle_message(self, text: str, is_prophetic: bool = False):
        """Append oracle message with typing cadence"""
        lines = [line.strip() for line in text.strip().split('\n') if line.strip()]
        
        if not lines:
            return
        
        # Determine if prophetic
        if not is_prophetic:
            is_prophetic = any(word in text.lower() for word in 
                ["truth", "reveal", "glow", "blacklight", "mask", "pressure", "see"])
        
        # Store prophetic state for resonance line
        self._is_prophetic = is_prophetic
        self._oracle_text = text
        
        # Start typing animation
        self._type_oracle_response(lines, is_prophetic)
    
    def _type_oracle_response(self, lines: list, is_prophetic: bool):
        """Type oracle response with cadence in card container"""
        # Stop any active typing animation first
        if self.typing_active:
            self.typing_timer.stop()
            self.typing_active = False
        
        self.typing_active = True
        self.typing_queue = []
        self._current_text = ""
        self._accumulated_html = ""  # Store all completed lines
        self._card_opened = False
        # Track the position where we start inserting the card
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.End)
        self._card_start_position = cursor.position()
        
        # Open oracle card container (with spacing and left glow rail)
        # Use a wrapper div for the glow rail effect
        card_wrapper_style = """
            margin: 14px 0 24px 10px;
            padding-left: 2px;
            background: linear-gradient(to right, 
                rgba(0, 255, 255, 0.35) 0px, 
                rgba(0, 255, 255, 0.15) 1px, 
                transparent 2px);
        """
        card_style = """
            background-color: rgba(0, 255, 255, 0.018); 
            border-radius: 10px; 
            padding: 12px 14px 12px 22px; 
            margin: 0;
            line-height: 1.75;
        """
        self._current_card_html = f'<div style="{card_wrapper_style}"><div style="{card_style}">'
        
        # Process lines
        for i, line in enumerate(lines):
            if i == 0:
                # First line - brighter
                style = 'color: #66ffff; font-size: 13pt; margin: 0;'
                delay = 20
            elif i == len(lines) - 1:
                # Last line - heavier
                style = 'color: #00ffff; font-size: 12pt; font-weight: bold; margin: 0;'
                delay = 25
            else:
                style = 'color: #00ffff; font-size: 12pt; margin: 0;'
                delay = 18
            
            # Add line to queue
            self.typing_queue.append((line, style, delay))
        
        # Start typing (with short pause)
        self.typing_timer.singleShot(150, self._type_next_character)  # Fade-in delay
    
    def _type_next_character(self):
        """Type next character with cadence"""
        if not self.typing_queue or not self.typing_active:
            # Close card
            cursor = self.textCursor()
            cursor.setPosition(self._card_start_position)
            cursor.movePosition(QTextCursor.End, QTextCursor.KeepAnchor)
            cursor.removeSelectedText()
            # Insert final HTML with closing divs (card + wrapper)
            full_html = self._current_card_html + self._accumulated_html + '</div></div>'
            cursor.insertHtml(full_html)
            self.setTextCursor(cursor)
            self._scroll_to_bottom()
            self.typing_active = False
            
            # Store full text for analytics/export
            if hasattr(self, '_oracle_text'):
                full_text = self._oracle_text
            else:
                # Reconstruct text from accumulated HTML (strip HTML tags)
                import re
                clean_text = re.sub(r'<[^>]+>', '', self._accumulated_html)
                full_text = '\n'.join([line.strip() for line in clean_text.split('<br/>') if line.strip()])
            
            # Emit signal that typing is complete (for analytics)
            self.typing_complete.emit(full_text)
            
            # Add pause, then show resonance line with fade-in if prophetic
            if hasattr(self, '_is_prophetic') and self._is_prophetic:
                self.typing_timer.singleShot(400, self._show_resonance_line)
            return
        
        line, style, base_delay = self.typing_queue[0]
        
        if not hasattr(self, '_current_line_index'):
            self._current_line_index = 0
            self._current_line = line
            self._current_style = style
            self._current_base_delay = base_delay
            # Start new line div
            self._current_text = f'<div style="{style}">'
        
        # Type next character
        if self._current_line_index < len(self._current_line):
            char = self._current_line[self._current_line_index]
            self._current_text += self._escape_html(char)
            self._current_line_index += 1
            
            # Update display (reconstruct full card with accumulated lines + current line being typed)
            # Close current line div and card div (wrapper stays open)
            full_html = self._current_card_html + self._accumulated_html + self._current_text + '</div></div>'
            cursor = self.textCursor()
            cursor.setPosition(self._card_start_position)
            cursor.movePosition(QTextCursor.End, QTextCursor.KeepAnchor)
            cursor.removeSelectedText()
            cursor.insertHtml(full_html)
            # Move cursor to end after insertion
            cursor.movePosition(QTextCursor.End)
            self.setTextCursor(cursor)
            
            # Calculate delay based on character
            if char in ".!?":
                delay = self._current_base_delay * 3
            elif char in ",;:":
                delay = self._current_base_delay * 2
            elif char == " ":
                delay = self._current_base_delay
            else:
                delay = self._current_base_delay
            
            self.typing_timer.singleShot(delay, self._type_next_character)
        else:
            # Line complete, add to accumulated HTML
            completed_line = self._current_text + '</div><br/>'
            self._accumulated_html += completed_line
            # Reset current_text for next line
            self._current_text = ''
            
            # Update display with completed line (reconstruct with all completed lines)
            # accumulated_html already includes closing divs for lines, close card and wrapper
            full_html = self._current_card_html + self._accumulated_html + '</div></div>'
            cursor = self.textCursor()
            cursor.setPosition(self._card_start_position)
            cursor.movePosition(QTextCursor.End, QTextCursor.KeepAnchor)
            cursor.removeSelectedText()
            cursor.insertHtml(full_html)
            cursor.movePosition(QTextCursor.End)
            self.setTextCursor(cursor)
            
            # Move to next line
            self.typing_queue.pop(0)
            delattr(self, '_current_line_index')
            
            # Pause before next line
            pause = 220 if "font-weight: bold" in self._current_style else 150
            self.typing_timer.singleShot(pause, self._type_next_character)
    
    def _escape_html(self, text: str):
        """Escape HTML special characters"""
        return (text.replace("&", "&amp;")
                   .replace("<", "&lt;")
                   .replace(">", "&gt;")
                   .replace('"', "&quot;")
                   .replace("'", "&#x27;"))
    
    def _show_resonance_line(self):
        """Show resonance line with fade-in ceremony"""
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.End)
        self.setTextCursor(cursor)
        
        resonance_html = '''
        <div style="color: #666666; font-size: 7pt; 
                   margin: -16px 0 20px 0; 
                   padding: 6px 0;
                   letter-spacing: 3px;
                   text-align: center;
                   opacity: 0;
                   transition: opacity 0.8s ease-in;">
            —  RESONANCE: HIGH  —
        </div>
        '''
        self.append(resonance_html)
        
        # Note: CSS transitions don't work in QTextBrowser, so we'll use a timer-based fade
        # Store reference for fade-out
        self._resonance_fade_out_timer = QTimer()
        self._resonance_fade_out_timer.setSingleShot(True)
        self._resonance_fade_out_timer.timeout.connect(lambda: self._fade_out_resonance())
        self._resonance_fade_out_timer.start(2500)  # Start fade-out after 2.5s
        
        self._scroll_to_bottom()
    
    def _fade_out_resonance(self):
        """Fade out resonance line"""
        # Since we can't easily animate opacity in QTextBrowser,
        # we'll just remove it or leave it subtle
        # For now, it will remain but could be removed if needed
        pass
    
    def _scroll_to_bottom(self):
        """Scroll to bottom"""
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.End)
        self.setTextCursor(cursor)

