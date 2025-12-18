"""Metrics panel widget - displays lyric analytics"""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel
from PySide6.QtCore import Qt
from blacklight.analytics import VerseMetrics


class MetricsPanel(QWidget):
    """Compact metrics panel showing lyric analytics"""
    
    def __init__(self):
        super().__init__()
        self.setObjectName("metricsPanel")
        self._setup_ui()
        self.hide()  # Hidden by default
    
    def _setup_ui(self):
        """Setup the metrics panel UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(6)
        
        # Title
        title = QLabel("METRICS")
        title.setObjectName("metricsTitle")
        title.setStyleSheet("color: #666666; font-size: 7pt; letter-spacing: 1px;")
        layout.addWidget(title)
        
        # Metrics grid
        metrics_layout = QHBoxLayout()
        metrics_layout.setSpacing(12)
        
        # Density score (primary metric)
        self.density_label = QLabel("DENSITY: —")
        self.density_label.setObjectName("densityMetric")
        metrics_layout.addWidget(self.density_label)
        
        # Internal rhymes
        self.rhyme_label = QLabel("INTERNALS: —")
        self.rhyme_label.setObjectName("rhymeMetric")
        metrics_layout.addWidget(self.rhyme_label)
        
        # Motifs
        self.motif_label = QLabel("MOTIFS: —")
        self.motif_label.setObjectName("motifMetric")
        metrics_layout.addWidget(self.motif_label)
        
        metrics_layout.addStretch()
        layout.addLayout(metrics_layout)
    
    def display_metrics(self, metrics: VerseMetrics):
        """Display metrics from VerseMetrics object"""
        # Format density score with color coding
        density_pct = int(metrics.density_score * 100)
        if density_pct >= 70:
            color = "#00ffff"
        elif density_pct >= 50:
            color = "#66ffff"
        else:
            color = "#888888"
        
        self.density_label.setText(f"DENSITY: <span style='color: {color};'>{density_pct}%</span>")
        self.rhyme_label.setText(f"INTERNALS: {metrics.internal_rhyme_count}")
        self.motif_label.setText(f"MOTIFS: {metrics.motif_count}")
        
        self.show()
    
    def clear(self):
        """Clear metrics display"""
        self.density_label.setText("DENSITY: —")
        self.rhyme_label.setText("INTERNALS: —")
        self.motif_label.setText("MOTIFS: —")
        self.hide()
