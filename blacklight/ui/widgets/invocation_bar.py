"""Invocation bar widget - ritual input"""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPlainTextEdit, QPushButton, QLabel
from PySide6.QtCore import Qt, Signal, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QTextCharFormat, QTextCursor


class InvocationBar(QWidget):
    """Invocation bar with input and invoke button"""
    
    invoke_requested = Signal(str)
    
    def __init__(self):
        super().__init__()
        self._setup_ui()
        self._setup_animations()
    
    def _setup_ui(self):
        """Setup UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 10, 20, 20)
        layout.setSpacing(8)
        
        # Hint row
        hint_label = QLabel("SHIFT+ENTER = newline")
        hint_label.setStyleSheet("color: #444444; font-size: 7pt;")
        layout.addWidget(hint_label)
        
        # Input field container (no visible border)
        input_container = QWidget()
        input_layout = QVBoxLayout(input_container)
        input_layout.setContentsMargins(0, 0, 0, 0)
        input_layout.setSpacing(0)
        
        self.input_field = QPlainTextEdit()
        self.input_field.setObjectName("invocationInput")
        self.input_field.setPlaceholderText("Speak your question to the oracle...")
        self.input_field.setMaximumBlockCount(3)
        self.input_field.textChanged.connect(self._on_text_changed)
        self.input_field.keyPressEvent = self._on_key_press
        self.input_field.focusInEvent = self._on_focus_in
        self.input_field.focusOutEvent = self._on_focus_out
        input_layout.addWidget(self.input_field)
        
        # Underline (bottom glow - dynamic)
        self.underline = QWidget()
        self.underline.setFixedHeight(2)
        self.underline.setStyleSheet("background-color: #333333;")
        input_layout.addWidget(self.underline)
        
        layout.addWidget(input_container)
        
        # Button container
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.invoke_button = QPushButton("[INVOKE]")
        self.invoke_button.setObjectName("invokeButton")
        self.invoke_button.setEnabled(False)
        self.invoke_button.clicked.connect(self._on_invoke_clicked)
        button_layout.addWidget(self.invoke_button)
        
        layout.addLayout(button_layout)
    
    def _setup_animations(self):
        """Setup animations"""
        # Button color animation on hover
        self.button_animation = QPropertyAnimation(self.invoke_button, b"styleSheet")
        self.button_animation.setDuration(200)
        self.button_animation.setEasingCurve(QEasingCurve.OutCubic)
    
    def _on_text_changed(self):
        """Handle text changes"""
        text = self.input_field.toPlainText().strip()
        self.invoke_button.setEnabled(bool(text))
        
        # Update underline color (brighter when text exists)
        if text:
            self.underline.setStyleSheet("""
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00ffff, stop:0.7 #00aacc, stop:1 #333333);
                height: 2px;
            """)
            self.underline.setFixedHeight(2)
        else:
            self.underline.setStyleSheet("background-color: #333333; height: 1px;")
            self.underline.setFixedHeight(1)
    
    def _on_key_press(self, event):
        """Handle key press"""
        if event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter:
            if event.modifiers() & Qt.ShiftModifier:
                # Shift+Enter: newline
                QPlainTextEdit.keyPressEvent(self.input_field, event)
            else:
                # Enter: invoke
                if self.invoke_button.isEnabled():
                    self._on_invoke_clicked()
        else:
            QPlainTextEdit.keyPressEvent(self.input_field, event)
    
    def _on_invoke_clicked(self):
        """Handle invoke button click"""
        text = self.input_field.toPlainText().strip()
        if text:
            # Energy transfer animation (brief pulse)
            self._animate_energy_transfer()
            
            # Control transfer: dim input area
            self.input_field.setStyleSheet("opacity: 0.6;")
            
            self.invoke_requested.emit(text)
            self.input_field.clear()
            self.input_field.clearFocus()
            self.invoke_button.setEnabled(False)
            self.underline.setStyleSheet("background-color: #333333; height: 1px;")
            self.underline.setFixedHeight(1)
            
            # Restore input opacity after brief moment
            from PySide6.QtCore import QTimer
            QTimer.singleShot(300, lambda: self.input_field.setStyleSheet(""))
    
    def _on_focus_in(self, event):
        """Handle focus in - brighten underline"""
        text = self.input_field.toPlainText().strip()
        if text:
            self.underline.setStyleSheet("""
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00ffff, stop:0.7 #00aacc, stop:1 #333333);
                height: 2px;
            """)
            self.underline.setFixedHeight(2)
        else:
            self.underline.setStyleSheet("background-color: #555555; height: 2px;")
            self.underline.setFixedHeight(2)
        QPlainTextEdit.focusInEvent(self.input_field, event)
    
    def _on_focus_out(self, event):
        """Handle focus out - dim underline"""
        text = self.input_field.toPlainText().strip()
        if text:
            self.underline.setStyleSheet("""
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00aaaa, stop:1 #333333);
                height: 1px;
            """)
            self.underline.setFixedHeight(1)
        else:
            self.underline.setStyleSheet("background-color: #333333; height: 1px;")
            self.underline.setFixedHeight(1)
        QPlainTextEdit.focusOutEvent(self.input_field, event)
    
    def _animate_energy_transfer(self):
        """Brief pulse animation when invoking"""
        # Flash the underline
        self.underline.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #ff0040, stop:0.5 #00ffff, stop:1 #ff0040);
        """)
        # Reset after brief moment
        from PySide6.QtCore import QTimer
        QTimer.singleShot(200, lambda: self.underline.setStyleSheet("background-color: #333333;"))

