"""Lyric analytics and metrics for MC T Blacklight"""

import re
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass


@dataclass
class VerseMetrics:
    """Metrics for a single verse or set of bars"""
    internal_rhyme_count: int
    multisyllabic_rhyme_chains: int
    avg_syllables_per_bar: float
    syllable_consistency_score: float  # 0-1, how consistent bar lengths are
    repetition_score: float  # 0-1, higher = more repetition (bad)
    motif_count: int
    density_score: float  # 0-1, overall density metric


class LyricAnalyzer:
    """Analyze lyrics for technical metrics aligned with Blacklight standards"""
    
    # Blacklight signature motifs
    BLACKLIGHT_MOTIFS = [
        "blacklight", "uv", "fluoresc", "glow", "residue",
        "mask", "shadow", "silhouette", "unseen",
        "lens", "mirror", "surveillance", "reflect",
        "pressure", "compress", "threshold", "gravity",
        "rebirth", "recalibrat", "emerge", "damage",
        "scalpel", "laser", "schematic", "precision",
    ]
    
    def __init__(self):
        """Initialize the analyzer"""
        pass
    
    def analyze_verse(self, text: str) -> VerseMetrics:
        """
        Analyze a verse and return comprehensive metrics.
        
        Args:
            text: Verse text (can be multiple lines/bars)
            
        Returns:
            VerseMetrics object with all calculated metrics
        """
        lines = self._split_into_bars(text)
        
        # Count internal rhymes
        internal_rhymes = self._count_internal_rhymes(lines)
        
        # Find multisyllabic rhyme chains
        multis_chains = self._find_multisyllabic_chains(lines)
        
        # Calculate syllable metrics
        syllables_per_bar = [self._count_syllables(line) for line in lines]
        avg_syllables = sum(syllables_per_bar) / len(syllables_per_bar) if syllables_per_bar else 0
        
        # Syllable consistency (lower variance = higher score)
        if len(syllables_per_bar) > 1:
            variance = sum((s - avg_syllables) ** 2 for s in syllables_per_bar) / len(syllables_per_bar)
            consistency = 1.0 / (1.0 + variance)  # Normalize to 0-1
        else:
            consistency = 1.0
        
        # Repetition score (word-level repetition)
        repetition = self._calculate_repetition_score(lines)
        
        # Motif count
        motif_count = self._count_motifs(text.lower())
        
        # Overall density score (weighted combination)
        density = self._calculate_density_score(
            internal_rhymes, multis_chains, consistency, repetition, motif_count
        )
        
        return VerseMetrics(
            internal_rhyme_count=internal_rhymes,
            multisyllabic_rhyme_chains=multis_chains,
            avg_syllables_per_bar=avg_syllables,
            syllable_consistency_score=consistency,
            repetition_score=repetition,
            motif_count=motif_count,
            density_score=density,
        )
    
    def _split_into_bars(self, text: str) -> List[str]:
        """Split text into individual bars/lines"""
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        # Also split on / which is common in rap notation
        bars = []
        for line in lines:
            bars.extend([bar.strip() for bar in line.split('/') if bar.strip()])
        return bars if bars else lines
    
    def _count_syllables(self, text: str) -> int:
        """Estimate syllable count (simple heuristic)"""
        # Remove punctuation
        text = re.sub(r'[^\w\s]', '', text.lower())
        words = text.split()
        
        # Simple syllable estimation: count vowel groups
        syllable_count = 0
        for word in words:
            # Count vowel groups (consecutive vowels)
            vowels = re.findall(r'[aeiouy]+', word)
            syllable_count += len(vowels) if vowels else 1
        
        return syllable_count
    
    def _count_internal_rhymes(self, lines: List[str]) -> int:
        """Count internal rhymes within lines"""
        total_internals = 0
        
        for line in lines:
            words = re.findall(r'\b\w+\b', line.lower())
            # Check for rhyming words within the line
            for i in range(len(words) - 1):
                for j in range(i + 1, len(words)):
                    if self._words_rhyme(words[i], words[j]):
                        total_internals += 1
                        break  # Count each word once
        
        return total_internals
    
    def _words_rhyme(self, word1: str, word2: str) -> bool:
        """Check if two words rhyme (simple heuristic)"""
        if len(word1) < 2 or len(word2) < 2:
            return False
        
        # Check last 2-3 characters
        if word1[-2:] == word2[-2:]:
            return True
        if len(word1) >= 3 and len(word2) >= 3:
            if word1[-3:] == word2[-3:]:
                return True
        
        return False
    
    def _find_multisyllabic_chains(self, lines: List[str]) -> int:
        """Find chains of multisyllabic rhymes (2+ syllables)"""
        all_words = []
        for line in lines:
            words = re.findall(r'\b\w+\b', line.lower())
            all_words.extend([(w, self._count_syllables(w)) for w in words])
        
        # Find multisyllabic words (2+ syllables) that rhyme
        multis = [w for w, syl in all_words if syl >= 2]
        chains = 0
        
        # Group by rhyme sound
        rhyme_groups = {}
        for word in multis:
            rhyme_sound = word[-3:] if len(word) >= 3 else word[-2:]
            if rhyme_sound not in rhyme_groups:
                rhyme_groups[rhyme_sound] = []
            rhyme_groups[rhyme_sound].append(word)
        
        # Count chains (groups with 2+ multisyllabic words)
        for group in rhyme_groups.values():
            if len(group) >= 2:
                chains += len(group) - 1  # Chain length - 1
        
        return chains
    
    def _calculate_repetition_score(self, lines: List[str]) -> float:
        """Calculate repetition score (0-1, higher = more repetition)"""
        all_words = []
        for line in lines:
            words = re.findall(r'\b\w+\b', line.lower())
            all_words.extend(words)
        
        if not all_words:
            return 0.0
        
        # Count word frequencies
        word_counts = {}
        for word in all_words:
            word_counts[word] = word_counts.get(word, 0) + 1
        
        # Calculate repetition ratio
        total_words = len(all_words)
        unique_words = len(word_counts)
        
        if total_words == 0:
            return 0.0
        
        # Repetition score: 1 - (unique/total)
        # Higher score = more repetition
        repetition = 1.0 - (unique_words / total_words)
        
        return min(repetition, 1.0)
    
    def _count_motifs(self, text: str) -> int:
        """Count Blacklight signature motifs present"""
        count = 0
        for motif in self.BLACKLIGHT_MOTIFS:
            if motif in text:
                count += 1
        return count
    
    def _calculate_density_score(
        self,
        internal_rhymes: int,
        multis_chains: int,
        consistency: float,
        repetition: float,
        motif_count: int,
    ) -> float:
        """
        Calculate overall density score (0-1).
        
        Higher = more dense, technical, Blacklight-aligned.
        """
        # Normalize components
        # Internal rhymes: assume 0-10 is good range
        rhyme_score = min(internal_rhymes / 10.0, 1.0)
        
        # Multisyllabic chains: 0-5 is good range
        multis_score = min(multis_chains / 5.0, 1.0)
        
        # Consistency is already 0-1
        
        # Repetition: lower is better, so invert
        repetition_score = 1.0 - repetition
        
        # Motifs: 1+ is good, 3+ is excellent
        motif_score = min(motif_count / 3.0, 1.0)
        
        # Weighted combination
        density = (
            rhyme_score * 0.3 +
            multis_score * 0.25 +
            consistency * 0.2 +
            repetition_score * 0.15 +
            motif_score * 0.1
        )
        
        return min(density, 1.0)
    
    def compare_verses(self, verse1: str, verse2: str) -> Dict[str, float]:
        """
        Compare two verses and return metric deltas.
        
        Returns:
            Dictionary with metric differences (positive = verse2 is higher)
        """
        metrics1 = self.analyze_verse(verse1)
        metrics2 = self.analyze_verse(verse2)
        
        return {
            "internal_rhyme_delta": metrics2.internal_rhyme_count - metrics1.internal_rhyme_count,
            "multis_delta": metrics2.multisyllabic_rhyme_chains - metrics1.multisyllabic_rhyme_chains,
            "syllable_avg_delta": metrics2.avg_syllables_per_bar - metrics1.avg_syllables_per_bar,
            "consistency_delta": metrics2.syllable_consistency_score - metrics1.syllable_consistency_score,
            "repetition_delta": metrics2.repetition_score - metrics1.repetition_score,
            "motif_delta": metrics2.motif_count - metrics1.motif_count,
            "density_delta": metrics2.density_score - metrics1.density_score,
        }
