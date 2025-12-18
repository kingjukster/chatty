"""Dataset generation utilities for fine-tuning"""

import json
from pathlib import Path
from typing import List, Dict, Optional, Iterator, Tuple
from datetime import datetime

from blacklight.config import DATASETS_DIR, Mode
from blacklight.chatbot import BlacklightChatbot


class DatasetGenerator:
    """Generate fine-tuning datasets in JSONL format"""
    
    def __init__(self, chatbot: Optional[BlacklightChatbot] = None):
        """
        Initialize dataset generator.
        
        Args:
            chatbot: Optional BlacklightChatbot instance for generating examples
        """
        self.chatbot = chatbot
        self.examples: List[Dict] = []
    
    def add_example(
        self,
        user_message: str,
        assistant_message: str,
        mode: str = "chat",
        system_prompt_override: Optional[str] = None,
    ):
        """
        Add a training example.
        
        Args:
            user_message: User input
            assistant_message: Expected assistant output
            mode: Mode for this example (chat, coach, collab)
            system_prompt_override: Optional custom system prompt
        """
        system_prompt = system_prompt_override or "You are MC T Blacklight."
        
        example = {
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
                {"role": "assistant", "content": assistant_message},
            ]
        }
        
        self.examples.append(example)
    
    def add_chat_example(
        self,
        user_message: str,
        assistant_message: str,
    ):
        """Add an in-character chat example"""
        self.add_example(user_message, assistant_message, mode="chat")
    
    def add_coach_example(
        self,
        user_message: str,
        assistant_message: str,
    ):
        """Add a lyric coach example"""
        self.add_example(user_message, assistant_message, mode="coach")
    
    def add_collab_example(
        self,
        user_message: str,
        assistant_message: str,
    ):
        """Add a collaborative writing example"""
        self.add_example(user_message, assistant_message, mode="collab")
    
    def generate_from_chatbot(
        self,
        prompts: List[str],
        mode: Mode = Mode.CHAT,
        reset_between: bool = True,
    ) -> List[Dict]:
        """
        Generate examples by querying the chatbot.
        
        Args:
            prompts: List of user prompts
            mode: Mode to use
            reset_between: Reset conversation history between prompts
        
        Returns:
            List of generated examples
        """
        if not self.chatbot:
            raise ValueError("Chatbot instance required for generation")
        
        examples = []
        self.chatbot.set_mode(mode)
        
        for prompt in prompts:
            if reset_between:
                self.chatbot.reset()
            
            response = self.chatbot.chat(prompt)
            
            example = {
                "messages": [
                    {"role": "system", "content": "You are MC T Blacklight."},
                    {"role": "user", "content": prompt},
                    {"role": "assistant", "content": response},
                ]
            }
            
            examples.append(example)
            self.examples.append(example)
        
        return examples
    
    def load_from_file(self, file_path: Path):
        """Load examples from a JSONL file"""
        if not file_path.exists():
            raise FileNotFoundError(f"Dataset file not found: {file_path}")
        
        examples = []
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                example = json.loads(line)
                examples.append(example)
        
        self.examples.extend(examples)
        return examples
    
    def save_to_file(self, output_path: Path, deduplicate: bool = True):
        """
        Save examples to a JSONL file.
        
        Args:
            output_path: Output file path
            deduplicate: Remove duplicate examples
        """
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        examples = self.examples
        if deduplicate:
            # Simple deduplication by string comparison
            seen = set()
            unique_examples = []
            for ex in examples:
                ex_str = json.dumps(ex, sort_keys=True)
                if ex_str not in seen:
                    seen.add(ex_str)
                    unique_examples.append(ex)
            examples = unique_examples
        
        with open(output_path, "w", encoding="utf-8") as f:
            for example in examples:
                f.write(json.dumps(example, ensure_ascii=False) + "\n")
        
        return len(examples)
    
    def validate_example(self, example: Dict) -> Tuple[bool, List[str]]:
        """
        Validate a training example.
        
        Returns:
            (is_valid, list_of_errors)
        """
        errors = []
        
        # Check structure
        if "messages" not in example:
            errors.append("Missing 'messages' field")
            return False, errors
        
        messages = example["messages"]
        if not isinstance(messages, list) or len(messages) < 3:
            errors.append("Messages must have at least 3 entries (system, user, assistant)")
            return False, errors
        
        # Check roles
        roles = [msg.get("role") for msg in messages]
        if roles[0] != "system":
            errors.append("First message must be system role")
        if roles[-2] != "user":
            errors.append("Second-to-last message must be user role")
        if roles[-1] != "assistant":
            errors.append("Last message must be assistant role")
        
        # Check content
        for msg in messages:
            if "content" not in msg or not msg["content"].strip():
                errors.append("All messages must have non-empty content")
                break
        
        return len(errors) == 0, errors
    
    def validate_all(self) -> Tuple[int, int, List[Dict]]:
        """
        Validate all examples.
        
        Returns:
            (valid_count, invalid_count, invalid_examples_with_errors)
        """
        valid_count = 0
        invalid_count = 0
        invalid_examples = []
        
        for example in self.examples:
            is_valid, errors = self.validate_example(example)
            if is_valid:
                valid_count += 1
            else:
                invalid_count += 1
                invalid_examples.append({
                    "example": example,
                    "errors": errors,
                })
        
        return valid_count, invalid_count, invalid_examples
    
    def get_statistics(self) -> Dict:
        """Get statistics about the dataset"""
        total = len(self.examples)
        
        # Count by mode (if detectable)
        mode_counts = {"chat": 0, "coach": 0, "collab": 0, "unknown": 0}
        
        # Estimate mode from content
        for ex in self.examples:
            messages = ex.get("messages", [])
            if len(messages) >= 2:
                user_msg = messages[-2].get("content", "").lower()
                if "improve" in user_msg or "rewrite" in user_msg or "feedback" in user_msg:
                    mode_counts["coach"] += 1
                elif "write" in user_msg or "verse" in user_msg or "hook" in user_msg:
                    mode_counts["collab"] += 1
                elif "talk" in user_msg or "speak" in user_msg or "what" in user_msg:
                    mode_counts["chat"] += 1
                else:
                    mode_counts["unknown"] += 1
        
        # Average message lengths
        avg_user_length = 0
        avg_assistant_length = 0
        
        if total > 0:
            user_lengths = []
            assistant_lengths = []
            for ex in self.examples:
                messages = ex.get("messages", [])
                if len(messages) >= 2:
                    user_lengths.append(len(messages[-2].get("content", "")))
                if len(messages) >= 1:
                    assistant_lengths.append(len(messages[-1].get("content", "")))
            
            avg_user_length = sum(user_lengths) / len(user_lengths) if user_lengths else 0
            avg_assistant_length = sum(assistant_lengths) / len(assistant_lengths) if assistant_lengths else 0
        
        return {
            "total_examples": total,
            "mode_distribution": mode_counts,
            "avg_user_message_length": round(avg_user_length, 2),
            "avg_assistant_message_length": round(avg_assistant_length, 2),
        }
    
    def create_holdout_split(
        self,
        holdout_percentage: float = 0.1,
    ) -> Tuple[List[Dict], List[Dict]]:
        """
        Split dataset into training and holdout sets.
        
        Args:
            holdout_percentage: Percentage for holdout set (0.0-1.0)
        
        Returns:
            (training_examples, holdout_examples)
        """
        import random
        
        examples = self.examples.copy()
        random.shuffle(examples)
        
        holdout_size = int(len(examples) * holdout_percentage)
        holdout = examples[:holdout_size]
        training = examples[holdout_size:]
        
        return training, holdout
    
    def clear(self):
        """Clear all examples"""
        self.examples = []

