# MC T Blacklight — AI Persona Chatbot

A technical lyricist AI persona chatbot with RAG support, fine-tuning capabilities, and comprehensive evaluation framework.

## Features

- **Three Operational Modes:**
  - In-Character Chat: Pure persona responses
  - Lyric Coach: Analytical feedback and rewrites
  - Collaborative Writing: Verse and hook generation

- **RAG Support:** Retrieval-augmented generation with metadata filtering
- **Fine-Tuning Ready:** Dataset generation utilities
- **Evaluation Framework:** Drift detection and persona consistency testing

## Installation

```bash
pip install -r requirements.txt
```

## Configuration

Create a `.env` file:

```env
OPENAI_API_KEY=your_key_here
QDRANT_URL=http://localhost:6333  # Optional, for RAG
QDRANT_API_KEY=  # Optional
```

## Usage

### GUI Chat Interface (Recommended)

Launch the graphical interface:

```bash
python -m blacklight chat --gui
```

Or use the GUI directly:

```bash
python -m blacklight gui
```

### CLI Chat Interface

Start an interactive chat session:

```bash
python -m blacklight chat
```

With RAG enabled:

```bash
python -m blacklight chat --rag
```

### Dataset Management

Validate a dataset:

```bash
python -m blacklight dataset --validate --load dataset.jsonl
```

Show dataset statistics:

```bash
python -m blacklight dataset --stats --load dataset.jsonl
```

Save a dataset:

```bash
python -m blacklight dataset --output dataset.jsonl
```

### Run Evaluation Suite

Run the full evaluation suite:

```bash
python -m blacklight evaluate --output results.json
```

With RAG:

```bash
python -m blacklight evaluate --rag --output results.json
```

### Python API

```python
from blacklight import BlacklightChatbot
from blacklight.config import Mode

chatbot = BlacklightChatbot(api_key="your-key")
chatbot.set_mode(Mode.CHAT)
response = chatbot.chat("Talk about pressure.")
print(response)
```

See `examples/basic_usage.py` for more examples.

## Project Structure

- `blacklight/` - Main package
  - `chatbot.py` - Core chatbot class
  - `rag.py` - RAG system
  - `dataset.py` - Dataset generation utilities
  - `evaluation.py` - Evaluation framework
  - `cli.py` - Command-line interface
- `docs/` - Documentation (markdown files)
- `data/` - RAG content and datasets

## Documentation

See the markdown files in the root directory for detailed specifications:
- `mc_t_blacklight_blacklight_bible.md` - Core persona definition
- `mc_t_blacklight_system_prompt.md` - System prompt
- `mc_t_blacklight_rag_context_schema.md` - RAG schema
- `mc_t_blacklight_fine_tuning_dataset_template.md` - Dataset format
- `mc_t_blacklight_evaluation_drift_test_suite.md` - Evaluation framework

