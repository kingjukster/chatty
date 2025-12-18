"""Status core widget - animated indicator"""

from PySide6.QtWidgets import QWidget
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QPoint
from PySide6.QtGui import QPainter, QColor, QPen, QBrush
import math
import time


class StatusCore(QWidget):
    """Animated status core indicator"""
    
    def __init__(self):
        super().__init__()
        self.setFixedSize(12, 12)
        self.setObjectName("statusCore")
        
        self.state = "dormant"
        self.pulse_phase = 0.0
        
        # Animation timer
        self.timer = QTimer()
        self.timer.timeout.connect(self._update_animation)
        self.timer.start(50)  # ~20 FPS
    
    def set_state(self, state: str):
        """Set the state (dormant, listening, processing, speaking)"""
        self.state = state
    
    def _update_animation(self):
        """Update animation phase"""
        self.pulse_phase += 0.1
        if self.pulse_phase > math.pi * 2:
            self.pulse_phase = 0.0
        self.update()
    
    def paintEvent(self, event):
        """Paint the status core"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        center_x, center_y = 6, 6
        base_radius = 4
        
        # Color based on state
        color_map = {
            "dormant": QColor(51, 51, 51),
            "listening": QColor(0, 255, 255),
            "processing": QColor(139, 0, 255),
            "speaking": QColor(255, 0, 64),
        }
        
        color = color_map.get(self.state, QColor(51, 51, 51))
        
        # Pulse effect for active states (vary speed by state)
        if self.state != "dormant":
            if self.state == "listening":
                # Slow, relaxed pulse for listening
                pulse_speed = 1.5
                pulse_amp = 0.25
            elif self.state == "processing":
                # Tighter, faster pulse for processing
                pulse_speed = 3.0
                pulse_amp = 0.35
            else:
                # Default pulse
                pulse_speed = 2.0
                pulse_amp = 0.3
            pulse = 1.0 + pulse_amp * math.sin(self.pulse_phase * pulse_speed)
            radius = int(base_radius * pulse)
        else:
            radius = base_radius
        
        # Draw outer glow
        if self.state != "dormant":
            glow_color = QColor(color)
            glow_color.setAlpha(100)
            painter.setPen(QPen(glow_color, 1))
            painter.setBrush(QBrush(glow_color))
            painter.drawEllipse(center_x - radius - 1, center_y - radius - 1,
                              (radius + 1) * 2, (radius + 1) * 2)
        
        # Draw core
        painter.setPen(QPen(color, 2))
        painter.setBrush(QBrush(color))
        painter.drawEllipse(center_x - radius, center_y - radius,
                          radius * 2, radius * 2)
        
        # Inner pulse for active states
        if self.state in ["listening", "speaking"]:
            inner_pulse = 1.0 + 0.5 * math.sin(self.pulse_phase * 3)
            inner_radius = int(2 * inner_pulse)
            inner_color = QColor(255, 255, 255)
            inner_color.setAlpha(200)
            painter.setPen(QPen(inner_color, 1))
            painter.setBrush(QBrush(inner_color))
            painter.drawEllipse(center_x - inner_radius, center_y - inner_radius,
                              inner_radius * 2, inner_radius * 2)

