# MC T Blacklight — Implementation Summary

## Overview

This implementation provides a complete chatbot system for the MC T Blacklight AI persona, including RAG support, dataset generation, and evaluation capabilities.

## Project Structure

```
chatty/
├── blacklight/              # Main package
│   ├── __init__.py         # Package exports
│   ├── __main__.py         # CLI entry point
│   ├── chatbot.py          # Core BlacklightChatbot class
│   ├── cli.py              # Command-line interface
│   ├── config.py           # Configuration and constants
│   ├── dataset.py          # Dataset generation utilities
│   ├── evaluation.py        # Evaluation framework
│   ├── prompts.py          # Prompt loading and management
│   └── rag.py              # RAG system implementation
├── examples/
│   └── basic_usage.py      # Usage examples
├── data/                   # Data directories (auto-created)
│   ├── rag_content/        # RAG content files
│   ├── datasets/           # Generated datasets
│   └── embeddings/         # Embedding storage
├── docs/                   # Documentation (markdown files)
└── requirements.txt        # Python dependencies
```

## Core Components

### 1. BlacklightChatbot (`blacklight/chatbot.py`)

Main chatbot class with:
- **Three operational modes**: Chat, Coach, Collab
- **Style controls**: Intensity, rhyme density, scheme, cleanliness
- **RAG integration**: Optional retrieval-augmented generation
- **Conversation history**: Maintains context across messages
- **OpenAI API integration**: Uses GPT-4 by default

**Key Methods:**
- `chat(message, reset_history=False)` - Send message and get response
- `set_mode(mode)` - Change operational mode
- `set_style_controls(...)` - Update style parameters
- `reset()` - Clear conversation history

### 2. RAG System (`blacklight/rag.py`)

Retrieval-augmented generation with:
- **Embedding support**: Uses sentence-transformers
- **Vector storage**: Qdrant (optional) or in-memory
- **Metadata filtering**: Filter by mode, motifs, intensity
- **Content chunking**: Automatic sentence-based chunking
- **Metadata schema**: Source, mood, intensity, motifs, etc.

**Key Methods:**
- `add_content(...)` - Add content with metadata
- `retrieve(query, mode, max_chunks)` - Retrieve relevant chunks
- `load_from_directory(path)` - Load content from files

### 3. Dataset Generator (`blacklight/dataset.py`)

Fine-tuning dataset utilities:
- **JSONL format**: Standard OpenAI fine-tuning format
- **Mode-specific examples**: Chat, Coach, Collab templates
- **Validation**: Check dataset structure and quality
- **Statistics**: Analyze dataset composition
- **Holdout splitting**: Create train/test splits

**Key Methods:**
- `add_example(...)` - Add training example
- `validate_all()` - Validate all examples
- `save_to_file(path)` - Export to JSONL
- `get_statistics()` - Get dataset stats

### 4. Evaluation Suite (`blacklight/evaluation.py`)

Comprehensive evaluation framework:
- **Canon prompts**: Frozen test set from documentation
- **Scoring rubric**: 0-2 scale for 4 categories
- **Drift detection**: Persona consistency checks
- **Multiple configs**: System-prompt-only, RAG, Fine-tuned

**Scoring Categories:**
- Persona Consistency (0-2)
- Imagery & Motifs (0-2)
- Lyric Craft (0-2)
- Constraint Handling (0-2)

**Passing Threshold:** Average ≥ 1.6, no category scored 0 more than once

### 5. CLI Interface (`blacklight/cli.py`)

Command-line interface with three modes:

**Chat Mode:**
```bash
python -m blacklight chat [--rag] [--model gpt-4]
```

**Dataset Mode:**
```bash
python -m blacklight dataset [--load FILE] [--validate] [--stats] [--output FILE]
```

**Evaluate Mode:**
```bash
python -m blacklight evaluate [--rag] [--finetune] [--output FILE]
```

## Features Implemented

✅ **Core Chatbot**
- System prompt loading from markdown
- Three operational modes (Chat, Coach, Collab)
- Style controls (intensity, rhyme density, scheme, cleanliness)
- Conversation history management
- OpenAI API integration

✅ **RAG System**
- Sentence transformer embeddings
- Qdrant vector storage (optional)
- In-memory fallback
- Metadata-based filtering
- Content chunking

✅ **Dataset Generation**
- JSONL format support
- Example validation
- Statistics and analysis
- Holdout splitting
- Deduplication

✅ **Evaluation Framework**
- Canon test suite
- Automated scoring
- Drift detection
- Multiple configuration testing
- Results export

✅ **CLI Interface**
- Interactive chat
- Dataset management
- Evaluation runner
- Rich terminal output (optional)

## Usage Examples

### Basic Chat

```python
from blacklight import BlacklightChatbot
from blacklight.config import Mode

chatbot = BlacklightChatbot(api_key="your-key")
chatbot.set_mode(Mode.CHAT)
response = chatbot.chat("Talk about pressure.")
```

### With RAG

```python
from blacklight import BlacklightChatbot, RAGSystem

rag = RAGSystem()
rag.add_content("Your content here", source="lyrics", motifs=["blacklight"])

chatbot = BlacklightChatbot(api_key="your-key", enable_rag=True, rag_system=rag)
response = chatbot.chat("What does the blacklight reveal?")
```

### Generate Dataset

```python
from blacklight import DatasetGenerator

generator = DatasetGenerator()
generator.add_chat_example("Talk about pressure.", "Response here...")
generator.save_to_file(Path("dataset.jsonl"))
```

### Run Evaluation

```python
from blacklight import BlacklightChatbot, EvaluationSuite, ConfigType

chatbot = BlacklightChatbot(api_key="your-key")
suite = EvaluationSuite(chatbot)
results = suite.run_canon_suite(ConfigType.SYSTEM_PROMPT_ONLY)
summary = suite.calculate_summary()
```

## Configuration

Set environment variables:

```bash
OPENAI_API_KEY=your_key_here
QDRANT_URL=http://localhost:6333  # Optional
QDRANT_API_KEY=                    # Optional
```

Or create a `.env` file (see `.env.example`).

## Dependencies

Core:
- `openai` - OpenAI API client
- `sentence-transformers` - Embeddings
- `numpy` - Numerical operations
- `rich` - Terminal formatting (optional)
- `pydantic` - Data validation

Optional:
- `qdrant-client` - Vector database (for RAG)

## Next Steps

1. **Add RAG Content**: Populate `data/rag_content/` with Blacklight lyrics and lore
2. **Generate Dataset**: Create training examples using the dataset generator
3. **Run Evaluation**: Test persona consistency with the evaluation suite
4. **Fine-Tune**: Use generated dataset for fine-tuning (external process)
5. **Deploy**: Integrate into your application

## Notes

- The system prompt is loaded from `mc_t_blacklight_system_prompt.md`
- RAG is optional and can be disabled
- Evaluation uses automated scoring; manual review recommended
- Dataset generation requires manual curation for quality

## Testing

Basic import test:
```bash
python -c "from blacklight import BlacklightChatbot; print('OK')"
```

Run examples:
```bash
python examples/basic_usage.py
```

