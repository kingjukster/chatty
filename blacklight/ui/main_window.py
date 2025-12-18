"""Main window for MC T Blacklight Oracle UI"""

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QTextBrowser, QPlainTextEdit, QPushButton, QMenu
)
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QFont, QFontDatabase, QTextCursor, QTextCharFormat
from pathlib import Path
import os

from blacklight.ui.widgets.status_core import StatusCore
from blacklight.ui.widgets.oracle_stage import OracleStage
from blacklight.ui.widgets.invocation_bar import InvocationBar
from blacklight.ui.widgets.metrics_panel import MetricsPanel
from blacklight.analytics import LyricAnalyzer
from blacklight.export import LyricExporter


class MainWindow(QMainWindow):
    """Main window for Oracle UI"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MC T BLACKLIGHT")
        self.setGeometry(100, 100, 1000, 800)
        
        # Load theme
        self._load_theme()
        
        # Load fonts
        self._load_fonts()
        
        # Setup UI
        self._setup_ui()
    
    def _load_theme(self):
        """Load QSS theme"""
        theme_path = Path(__file__).parent / "theme.qss"
        if theme_path.exists():
            with open(theme_path, 'r', encoding='utf-8') as f:
                self.setStyleSheet(f.read())
    
    def _load_fonts(self):
        """Load custom fonts"""
        font_dir = Path(__file__).parent.parent.parent / "assets" / "fonts"
        
        # Try to load JetBrains Mono
        font_files = [
            font_dir / "JetBrainsMono-Regular.ttf",
            font_dir / "JetBrainsMono-Bold.ttf",
        ]
        
        for font_file in font_files:
            if font_file.exists():
                QFontDatabase.addApplicationFont(str(font_file))
    
    def _setup_ui(self):
        """Setup the UI layout"""
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Header Bar
        self._create_header_bar(main_layout)
        
        # Oracle Stage with constrained column
        stage_container = QWidget()
        stage_container.setObjectName("stageContainer")
        stage_layout = QHBoxLayout(stage_container)
        stage_layout.setContentsMargins(0, 0, 0, 0)
        stage_layout.setSpacing(0)
        
        # Left spacer (64-96px padding)
        left_spacer = QWidget()
        left_spacer.setFixedWidth(80)
        stage_layout.addWidget(left_spacer)
        
        # Oracle column (constrained width: 760-860px)
        oracle_column = QWidget()
        oracle_column_layout = QVBoxLayout(oracle_column)
        oracle_column_layout.setContentsMargins(0, 0, 0, 0)
        oracle_column_layout.setSpacing(0)
        
        self.oracle_stage = OracleStage()
        self.oracle_stage.setMaximumWidth(820)
        self.oracle_stage.setMinimumWidth(760)
        self.oracle_stage.setObjectName("oracleStage")
        oracle_column_layout.addWidget(self.oracle_stage)
        
        # Metrics panel (appears after oracle responses)
        self.metrics_panel = MetricsPanel()
        self.metrics_panel.setMaximumWidth(820)
        oracle_column_layout.addWidget(self.metrics_panel)
        
        stage_layout.addWidget(oracle_column)
        
        # Right spacer (stretch)
        stage_layout.addStretch()
        
        main_layout.addWidget(stage_container, stretch=1)
        
        # Invocation Bar
        self.invocation_bar = InvocationBar()
        main_layout.addWidget(self.invocation_bar)
        
        # Initialize analytics and export
        self.analyzer = LyricAnalyzer()
        self.exporter = LyricExporter()
        self._last_oracle_response = None  # Store for export
        
        # Connect signals
        self.invocation_bar.invoke_requested.connect(self._on_invoke)
        
        # Connect typing complete signal for analytics
        self.oracle_stage.typing_complete.connect(self._on_typing_complete)
        
        # Wrap focus handlers for UI dimming (preserve original behavior)
        original_focus_in = self.invocation_bar.input_field.focusInEvent
        original_focus_out = self.invocation_bar.input_field.focusOutEvent
        
        def wrapped_focus_in(event):
            self._on_input_focus_in(event)
            if hasattr(original_focus_in, '__call__'):
                original_focus_in(event)
            else:
                from PySide6.QtWidgets import QPlainTextEdit
                QPlainTextEdit.focusInEvent(self.invocation_bar.input_field, event)
        
        def wrapped_focus_out(event):
            self._on_input_focus_out(event)
            if hasattr(original_focus_out, '__call__'):
                original_focus_out(event)
            else:
                from PySide6.QtWidgets import QPlainTextEdit
                QPlainTextEdit.focusOutEvent(self.invocation_bar.input_field, event)
        
        self.invocation_bar.input_field.focusInEvent = wrapped_focus_in
        self.invocation_bar.input_field.focusOutEvent = wrapped_focus_out
    
    def _create_header_bar(self, parent_layout):
        """Create upgraded header with presence"""
        # Header container
        header_widget = QWidget()
        header_widget.setObjectName("headerBar")
        header_layout = QVBoxLayout(header_widget)
        header_layout.setContentsMargins(20, 16, 20, 12)
        header_layout.setSpacing(8)
        
        # Line 1: Brand + Mode + Status
        line1 = QHBoxLayout()
        line1.setSpacing(15)
        
        # Brand title
        title_label = QLabel("MC T BLACKLIGHT")
        title_label.setObjectName("brandTitle")
        line1.addWidget(title_label)
        
        # Mode label
        mode_label = QLabel("[ORACLE MODE]")
        mode_label.setObjectName("modeLabel")
        line1.addWidget(mode_label)
        
        # Spacer
        line1.addStretch()
        
        # Status core (larger)
        self.status_core = StatusCore()
        self.status_core.setFixedSize(16, 16)  # Larger
        line1.addWidget(self.status_core)
        
        # Status pill badge
        self.status_badge = QLabel("[DORMANT]")
        self.status_badge.setObjectName("statusBadge")
        line1.addWidget(self.status_badge)
        
        header_layout.addLayout(line1)
        
        # Line 2: Resonance / Depth / Cycle (muted)
        line2 = QHBoxLayout()
        line2.setSpacing(10)
        
        self.resonance_label = QLabel("")
        self.resonance_label.setObjectName("resonanceLabel")
        line2.addWidget(self.resonance_label)
        
        line2.addStretch()
        
        # Export button (subtle, only visible when there's content)
        self.export_button = QPushButton("[EXPORT]")
        self.export_button.setObjectName("exportButton")
        self.export_button.setVisible(False)
        self.export_button.clicked.connect(self._on_export_clicked)
        line2.addWidget(self.export_button)
        
        header_layout.addLayout(line2)
        
        parent_layout.addWidget(header_widget)
        
        # Energy rail (gradient divider - structural separation, low opacity)
        rail = QWidget()
        rail.setObjectName("energyRail")
        rail.setFixedHeight(1)
        rail.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 rgba(255, 0, 64, 0.25), 
                stop:0.5 rgba(139, 0, 255, 0.2), 
                stop:1 transparent);
        """)
        parent_layout.addWidget(rail)
    
    def _on_input_focus_in(self, event):
        """Handle input focus in - dim rest of UI slightly"""
        # Dim the oracle stage slightly when input is focused (red dominant, cyan muted)
        self.oracle_stage.setStyleSheet("opacity: 0.93;")
    
    def _on_input_focus_out(self, event):
        """Handle input focus out - restore UI opacity"""
        self.oracle_stage.setStyleSheet("opacity: 1.0;")
    
    def _on_invoke(self, message: str):
        """Handle invoke request"""
        # Color discipline: red active during user input/processing
        self._apply_color_discipline("red")
        
        # Add user message
        self.oracle_stage.append_user_message(message)
        
        # Control transfer: dim input, clear cursor, switch status immediately
        self.invocation_bar.input_field.clearFocus()
        self.invocation_bar.input_field.setEnabled(False)
        
        # Update status
        self.status_core.set_state("processing")
        self.status_badge.setText("[PROCESSING]")
        
        # Re-enable input after a moment (will be handled by app logic)
        QTimer.singleShot(100, lambda: self.invocation_bar.input_field.setEnabled(True))
    
    def _apply_color_discipline(self, dominant_color: str):
        """Apply color discipline - mute non-dominant accents"""
        if dominant_color == "cyan":
            # Cyan dominant - mute red and purple slightly
            pass  # Oracle stage already uses cyan, header stays visible
        elif dominant_color == "red":
            # Red dominant - mute cyan slightly in header
            pass  # User messages use red, status can stay visible
        # Implementation can be extended if needed for more dramatic effects
    
    def set_status(self, state: str, text: str):
        """Set status state and text"""
        self.status_core.set_state(state)
        self.status_badge.setText(text)
    
    def set_resonance(self, level: str = ""):
        """Set resonance indicator"""
        if level:
            self.resonance_label.setText(f"RESONANCE: {level}")
        else:
            self.resonance_label.setText("")
    
    def append_oracle_response(self, text: str, is_prophetic: bool = False):
        """Append oracle response with typing cadence"""
        # Store for analytics and export
        self._last_oracle_response = text
        
        # Color discipline: cyan dominant during oracle speech
        self.status_core.set_state("speaking")
        self.status_badge.setText("[SPEAKING]")
        # Mute header colors slightly when oracle speaks (cyan dominant)
        self._apply_color_discipline("cyan")
        self.oracle_stage.append_oracle_message(text, is_prophetic)
    
    def _on_typing_complete(self, text: str):
        """Handle typing completion - analyze and display metrics"""
        # Update stored response
        self._last_oracle_response = text
        # Analyze and display metrics
        self._analyze_and_display_metrics(text)
    
    def append_system_message(self, text: str):
        """Append system message"""
        self.oracle_stage.append_system_message(text)
    
    def _analyze_and_display_metrics(self, text: str):
        """Analyze oracle response and display metrics"""
        try:
            metrics = self.analyzer.analyze_verse(text)
            self.metrics_panel.display_metrics(metrics)
            # Show export button when we have content
            self.export_button.setVisible(True)
        except Exception as e:
            # Silently fail - metrics are nice-to-have
            pass
    
    def _on_export_clicked(self):
        """Handle export button click"""
        menu = QMenu(self)
        
        markdown_action = menu.addAction("Export as Markdown")
        markdown_action.triggered.connect(lambda: self.export_last_response("markdown"))
        
        pdf_action = menu.addAction("Export as PDF")
        pdf_action.triggered.connect(lambda: self.export_last_response("pdf"))
        
        # Show menu at button position
        button_pos = self.export_button.mapToGlobal(self.export_button.rect().bottomLeft())
        menu.exec(button_pos)
    
    def export_last_response(self, format_type: str = "markdown"):
        """Export the last oracle response"""
        if not self._last_oracle_response:
            self.append_system_message("[INFO] No response to export.")
            return None
        
        from PySide6.QtWidgets import QFileDialog
        from pathlib import Path
        from datetime import datetime
        
        # Get save location
        if format_type == "markdown":
            file_path, _ = QFileDialog.getSaveFileName(
                self, "Export Lyrics", "", "Markdown Files (*.md);;All Files (*)"
            )
            if file_path:
                try:
                    result = self.exporter.export_markdown(
                        self._last_oracle_response,
                        Path(file_path),
                        title="MC T Blacklight Oracle Response",
                        metadata={
                            "mode": "presence",
                            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        }
                    )
                    self.append_system_message(f"[EXPORT] Saved to {result.name}")
                    return result
                except Exception as e:
                    self.append_system_message(f"[ERROR] Export failed: {str(e)}")
                    return None
        elif format_type == "pdf":
            file_path, _ = QFileDialog.getSaveFileName(
                self, "Export Lyrics", "", "PDF Files (*.pdf);;All Files (*)"
            )
            if file_path:
                try:
                    result = self.exporter.export_pdf(
                        self._last_oracle_response,
                        Path(file_path),
                        title="MC T Blacklight Oracle Response",
                    )
                    self.append_system_message(f"[EXPORT] Saved to {result.name}")
                    return result
                except Exception as e:
                    self.append_system_message(f"[ERROR] Export failed: {str(e)}")
                    return None
        
        return None

