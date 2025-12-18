# MC T Blacklight - PySide6/Qt UI

## Installation

Install PySide6:

```bash
pip install PySide6
```

Or install all requirements:

```bash
pip install -r requirements.txt
```

## Usage

Launch the Qt GUI:

```bash
python -m blacklight gui --qt
```

Or directly:

```bash
python -m blacklight.app_qt
```

## Features

- **Professional Qt UI** with QSS theming
- **Custom fonts** (JetBrains Mono preferred)
- **Smooth typing animations** with cadence
- **Animated status core** indicator
- **Role-based message rendering** (System/User/Oracle)
- **Constrained reading column** (780-840px)
- **State-based color system**
- **Resonance lines** for prophetic responses

## Fonts

Place custom fonts in `assets/fonts/`:
- `JetBrainsMono-Regular.ttf`
- `JetBrainsMono-Bold.ttf`
- `SpaceGrotesk-Regular.ttf` (optional)

The app will automatically load available fonts.

## Theme

The theme is defined in `blacklight/ui/theme.qss`. Edit this file to customize colors, spacing, and styling.

## Packaging

Package the app with PyInstaller:

```bash
pyinstaller --name "MC T Blacklight" --windowed --add-data "blacklight/ui/theme.qss;blacklight/ui" --add-data "assets;assets" blacklight/app_qt.py
```

