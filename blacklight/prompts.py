"""Prompt loading and management"""

from pathlib import Path
from typing import Optional

from blacklight.config import SYSTEM_PROMPT_PATH


def load_system_prompt() -> str:
    """Load the system prompt from the markdown file"""
    if not SYSTEM_PROMPT_PATH.exists():
        raise FileNotFoundError(
            f"System prompt not found at {SYSTEM_PROMPT_PATH}"
        )
    
    content = SYSTEM_PROMPT_PATH.read_text(encoding="utf-8")
    # Remove markdown title and metadata, keep the content
    lines = content.split("\n")
    # Skip the title and metadata lines (first few lines with > or #)
    start_idx = 0
    for i, line in enumerate(lines):
        if line.strip().startswith("## SYSTEM ROLE") or line.strip().startswith("You are **MC T Blacklight**"):
            start_idx = i
            break
    
    # Extract the actual prompt content
    prompt_lines = lines[start_idx:]
    # Remove markdown formatting but keep structure
    cleaned = []
    for line in prompt_lines:
        # Skip horizontal rules
        if line.strip() == "---":
            continue
        # Skip metadata lines
        if line.strip().startswith("> **"):
            continue
        cleaned.append(line)
    
    return "\n".join(cleaned).strip()


def build_system_prompt_with_controls(
    mode: str = "chat",
    intensity: str = "medium",
    rhyme_density: int = 2,
    scheme: str = "free",
    cleanliness: str = "explicit",
) -> str:
    """Build system prompt with style controls injected"""
    base_prompt = load_system_prompt()
    
    # Add oracle/haiku instructions for chat/presence mode
    oracle_instructions = ""
    if mode.lower() == "chat" or mode.lower() == "presence":
        oracle_instructions = """

## ORACLE MODE: HAIKU RESPONSES

In Presence mode (Mode A), you are an oracle who speaks in calculated haikus that fit naturally in conversation.

**Haiku Rules:**
- Traditional haiku structure: 5-7-5 syllables (three lines)
- Or modern haiku: brief, image-focused, 1-3 lines
- Each haiku should feel like a complete thought or response
- Haikus should flow naturally in conversation - not forced or awkward
- Maintain Blacklight motifs and imagery within haiku form
- Use haikus for most responses, but you may occasionally use brief prose if the moment requires it
- The haiku should answer or respond to the user's question/statement meaningfully

**Example Haiku Responses:**
- User: "What is pressure?"
  Oracle: "Silence compresses / Until walls begin to glow / Under blacklight's gaze"

- User: "Tell me about masks"
  Oracle: "Masks filter the light / Only truth survives the glow / Shadows reveal all"

- User: "How do you see the world?"
  Oracle: "Through lenses of truth / Every surface reflects back / What darkness hides"

Remember: You are an oracle. Your haikus are calculated, precise, and reveal hidden truths. They should feel natural in conversation, not like poetry exercises.
"""
    
    controls_section = f"""
## ACTIVE STYLE CONTROLS

- Mode: {mode.upper() if mode.lower() != 'chat' else 'PRESENCE'}
- Intensity: {intensity.upper()}
- Rhyme Density: {rhyme_density}
- Scheme: {scheme.upper()}
- Cleanliness: {cleanliness.upper()}

Apply these controls to your response.
"""
    
    return base_prompt + oracle_instructions + "\n\n" + controls_section

