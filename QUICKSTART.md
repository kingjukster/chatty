# Quick Start Guide

## Launch the Oracle GUI

The easiest way to use MC T Blacklight is through the GUI:

```bash
python -m blacklight gui
```

Or:

```bash
python -m blacklight chat --gui
```

## What to Expect

The oracle speaks in **calculated haikus** that fit naturally in conversation. Ask questions and receive responses in haiku form.

### Example Conversation

**You:** "What is pressure?"

**Oracle:**
```
Silence compresses
Until walls begin to glow
Under blacklight's gaze
```

**You:** "Tell me about truth"

**Oracle:**
```
Masks filter the light
Only truth survives the glow
Shadows reveal all
```

## Features

- **Dark theme** - Easy on the eyes
- **Haiku formatting** - Responses are styled as haikus
- **Real-time chat** - Smooth conversation flow
- **Oracle persona** - Mysterious, calculated, precise

## Requirements

- Python 3.8+
- OpenAI API key (set in `.env` file or environment variable)
- tkinter (usually included with Python)

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set your API key in `.env`:
   ```
   OPENAI_API_KEY=your_key_here
   ```

3. Launch the GUI:
   ```bash
   python -m blacklight gui
   ```

## Troubleshooting

**GUI won't launch:**
- Make sure tkinter is installed: `python -c "import tkinter"`
- On Linux, you may need: `sudo apt-get install python3-tk`

**API errors:**
- Check that your API key is set correctly
- Verify the key is valid and has credits

**No haiku responses:**
- The oracle should respond in haiku form automatically
- If responses are too long, the model may need fine-tuning

