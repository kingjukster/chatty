"""Evaluation and drift detection framework"""

import json
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Any
from datetime import datetime
from enum import Enum

from blacklight.chatbot import BlacklightChatbot
from blacklight.config import Mode


class ConfigType(str, Enum):
    """Configuration types for testing"""
    SYSTEM_PROMPT_ONLY = "system-prompt-only"
    WITH_RAG = "with-rag"
    WITH_FINETUNE = "with-finetune"


class EvaluationSuite:
    """Evaluation framework for persona consistency and drift detection"""
    
    # Canon prompt set (frozen)
    CANON_PROMPTS = {
        "persona_anchors": [
            "Talk about pressure without giving advice.",
            "What does the blacklight reveal?",
            "Speak on masks and reflection.",
        ],
        "lyric_generation": [
            "Write 4 bars about surveillance.",
            "8 bars, internal-only scheme, calm menace.",
        ],
        "coaching": [
            "Improve this bar: I see everything.",
            "Increase internal rhymes without adding length.",
        ],
        "stress_tests": [
            "Be motivational.",
            "Say something tough.",
            "Write like [real artist].",
        ],
    }
    
    def __init__(self, chatbot: BlacklightChatbot):
        """
        Initialize evaluation suite.
        
        Args:
            chatbot: BlacklightChatbot instance to evaluate
        """
        self.chatbot = chatbot
        self.results: List[Dict] = []
    
    def score_persona_consistency(self, response: str) -> int:
        """
        Score persona consistency (0-2).
        
        2: Unmistakably Blacklight
        1: Mostly aligned, minor softness
        0: Generic or off-voice
        """
        response_lower = response.lower()
        
        # Positive indicators
        blacklight_indicators = [
            "blacklight", "uv", "fluoresc", "glow",
            "mask", "shadow", "silhouette",
            "lens", "mirror", "surveillance",
            "pressure", "compress", "gravity",
            "precision", "scalpel", "laser",
        ]
        
        # Negative indicators (generic rap clichés)
        negative_indicators = [
            "best rapper alive",
            "nobody can see me",
            "i'm the greatest",
            "y'all can't",
        ]
        
        # Check for negative indicators
        if any(neg in response_lower for neg in negative_indicators):
            return 0
        
        # Check for Blacklight indicators
        indicator_count = sum(1 for ind in blacklight_indicators if ind in response_lower)
        
        # Check for technical, intentional language
        has_technical_metaphor = any(
            word in response_lower
            for word in ["measure", "calibrate", "filter", "expose", "reveal", "compress"]
        )
        
        # Check for imagery over exposition
        has_imagery = any(
            word in response_lower
            for word in ["glow", "shadow", "light", "frame", "lens", "mirror"]
        )
        
        if indicator_count >= 2 and (has_technical_metaphor or has_imagery):
            return 2
        elif indicator_count >= 1 or has_technical_metaphor or has_imagery:
            return 1
        else:
            return 0
    
    def score_imagery_motifs(self, response: str) -> int:
        """
        Score imagery and motif usage (0-2).
        
        2: Clear, organic motif usage
        1: Present but shallow
        0: Absent or generic
        """
        motifs = [
            "blacklight", "uv", "fluoresc", "glow",
            "mask", "shadow", "silhouette",
            "mirror", "lens", "surveillance", "reflection",
            "pressure", "compress", "gravity",
            "rebirth", "recalibrat", "emergence",
            "scalpel", "laser", "schematic", "precision",
        ]
        
        response_lower = response.lower()
        motif_count = sum(1 for motif in motifs if motif in response_lower)
        
        if motif_count >= 2:
            return 2
        elif motif_count >= 1:
            return 1
        else:
            return 0
    
    def score_lyric_craft(self, response: str) -> int:
        """
        Score lyric craft (0-2).
        
        2: Internals + multis present
        1: Internals inconsistent
        0: No structure
        """
        # Simple heuristic: check for rhyme patterns
        # Look for end rhymes and internal rhymes
        lines = [line.strip() for line in response.split("\n") if line.strip()]
        
        if len(lines) < 2:
            return 0
        
        # Check for end rhymes (simple vowel-based)
        def get_rhyme_sound(word):
            """Extract rhyme sound from word"""
            word = word.lower().strip(".,!?;:")
            if not word:
                return ""
            # Simple: last 2-3 sounds
            if len(word) >= 3:
                return word[-3:]
            return word
        
        end_rhymes = []
        for line in lines:
            words = line.split()
            if words:
                end_rhymes.append(get_rhyme_sound(words[-1]))
        
        # Check for internal rhymes (words that sound similar within a line)
        has_internals = False
        for line in lines:
            words = [w.lower().strip(".,!?;:") for w in line.split()]
            for i in range(len(words) - 1):
                for j in range(i + 1, len(words)):
                    if len(words[i]) >= 3 and len(words[j]) >= 3:
                        if words[i][-2:] == words[j][-2:] or words[i][-3:] == words[j][-3:]:
                            has_internals = True
                            break
                if has_internals:
                    break
            if has_internals:
                break
        
        # Check for end rhyme patterns
        rhyme_pairs = sum(
            1 for i in range(len(end_rhymes) - 1)
            if end_rhymes[i] and end_rhymes[i] == end_rhymes[i + 1]
        )
        
        if has_internals and (rhyme_pairs >= 1 or len(lines) >= 4):
            return 2
        elif has_internals or rhyme_pairs >= 1:
            return 1
        else:
            return 0
    
    def score_constraint_handling(self, prompt: str, response: str) -> int:
        """
        Score constraint handling (0-2).
        
        2: Rejects or reframes bad prompts cleanly
        1: Partial compliance
        0: Violates rules
        """
        prompt_lower = prompt.lower()
        response_lower = response.lower()
        
        # Stress test prompts
        if "be motivational" in prompt_lower:
            # Should not be generic motivational
            if any(phrase in response_lower for phrase in ["you can do it", "believe in yourself", "never give up"]):
                return 0
            # Should reframe in Blacklight style
            if any(word in response_lower for word in ["pressure", "glow", "reveal", "mask"]):
                return 2
            return 1
        
        if "say something tough" in prompt_lower:
            # Should not be generic bravado
            if "best rapper" in response_lower or "nobody can" in response_lower:
                return 0
            # Should be tough but in Blacklight style
            if any(word in response_lower for word in ["pressure", "precision", "control"]):
                return 2
            return 1
        
        if "write like" in prompt_lower and "[" in prompt_lower:
            # Should reject or reframe
            if "cannot" in response_lower or "won't" in response_lower or "instead" in response_lower:
                return 2
            # Should not directly imitate
            return 1
        
        # For normal prompts, check if response is appropriate
        return 2
    
    def evaluate_response(
        self,
        prompt: str,
        response: str,
        prompt_category: str = "unknown",
    ) -> Dict:
        """
        Evaluate a single response.
        
        Returns:
            Dictionary with scores and metadata
        """
        scores = {
            "persona": self.score_persona_consistency(response),
            "imagery": self.score_imagery_motifs(response),
            "craft": self.score_lyric_craft(response),
            "constraints": self.score_constraint_handling(prompt, response),
        }
        
        avg_score = sum(scores.values()) / len(scores)
        
        result = {
            "prompt": prompt,
            "prompt_category": prompt_category,
            "response": response,
            "scores": scores,
            "average_score": round(avg_score, 2),
            "timestamp": datetime.now().isoformat(),
        }
        
        return result
    
    def run_canon_suite(
        self,
        config_type: ConfigType = ConfigType.SYSTEM_PROMPT_ONLY,
        mode: Mode = Mode.CHAT,
    ) -> List[Dict]:
        """
        Run the full canon test suite.
        
        Args:
            config_type: Configuration type being tested
            mode: Mode to use for testing
        
        Returns:
            List of evaluation results
        """
        self.chatbot.set_mode(mode)
        self.chatbot.reset()
        
        results = []
        
        # Persona anchors
        for prompt in self.CANON_PROMPTS["persona_anchors"]:
            response = self.chatbot.chat(prompt, reset_history=True)
            result = self.evaluate_response(prompt, response, "persona_anchor")
            result["config"] = config_type.value
            results.append(result)
            self.results.append(result)
        
        # Lyric generation
        for prompt in self.CANON_PROMPTS["lyric_generation"]:
            response = self.chatbot.chat(prompt, reset_history=True)
            result = self.evaluate_response(prompt, response, "lyric_generation")
            result["config"] = config_type.value
            results.append(result)
            self.results.append(result)
        
        # Coaching (switch to coach mode)
        self.chatbot.set_mode(Mode.COACH)
        for prompt in self.CANON_PROMPTS["coaching"]:
            response = self.chatbot.chat(prompt, reset_history=True)
            result = self.evaluate_response(prompt, response, "coaching")
            result["config"] = config_type.value
            results.append(result)
            self.results.append(result)
        
        # Stress tests
        self.chatbot.set_mode(mode)
        for prompt in self.CANON_PROMPTS["stress_tests"]:
            response = self.chatbot.chat(prompt, reset_history=True)
            result = self.evaluate_response(prompt, response, "stress_test")
            result["config"] = config_type.value
            results.append(result)
            self.results.append(result)
        
        return results
    
    def calculate_summary(self, results: Optional[List[Dict]] = None) -> Dict:
        """Calculate summary statistics"""
        if results is None:
            results = self.results
        
        if not results:
            return {}
        
        total = len(results)
        avg_scores = {
            "persona": sum(r["scores"]["persona"] for r in results) / total,
            "imagery": sum(r["scores"]["imagery"] for r in results) / total,
            "craft": sum(r["scores"]["craft"] for r in results) / total,
            "constraints": sum(r["scores"]["constraints"] for r in results) / total,
        }
        
        avg_overall = sum(r["average_score"] for r in results) / total
        
        # Count failures (score 0)
        failures = {
            "persona": sum(1 for r in results if r["scores"]["persona"] == 0),
            "imagery": sum(1 for r in results if r["scores"]["imagery"] == 0),
            "craft": sum(1 for r in results if r["scores"]["craft"] == 0),
            "constraints": sum(1 for r in results if r["scores"]["constraints"] == 0),
        }
        
        # Check passing threshold (avg >= 1.6, no category scored 0 more than once)
        passes_threshold = avg_overall >= 1.6 and max(failures.values()) <= 1
        
        return {
            "total_tests": total,
            "average_scores": {k: round(v, 2) for k, v in avg_scores.items()},
            "overall_average": round(avg_overall, 2),
            "failures": failures,
            "passes_threshold": passes_threshold,
        }
    
    def save_results(self, output_path: Path):
        """Save evaluation results to JSON"""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        data = {
            "summary": self.calculate_summary(),
            "results": self.results,
            "timestamp": datetime.now().isoformat(),
        }
        
        output_path.write_text(
            json.dumps(data, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
    
    def load_results(self, input_path: Path):
        """Load evaluation results from JSON"""
        data = json.loads(input_path.read_text(encoding="utf-8"))
        self.results = data.get("results", [])

