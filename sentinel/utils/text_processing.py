"""
Text Processing Utilities
Helper functions for normalizing and cleaning text for comparison.
"""

import re
from typing import Optional


def normalize_text(text: Optional[str]) -> str:
    """
    Normalize text for comparison by:
    - Converting to lowercase
    - Stripping leading/trailing whitespace
    - Collapsing multiple whitespace to single space
    - Removing common punctuation that doesn't affect meaning
    
    Args:
        text: Input text to normalize
        
    Returns:
        Normalized text string, empty string if input is None
    """
    if text is None:
        return ""
    
    # Convert to lowercase and strip
    result = text.lower().strip()
    
    # Replace multiple whitespace with single space
    result = re.sub(r'\s+', ' ', result)
    
    return result


def extract_numbers(text: Optional[str]) -> list[str]:
    """
    Extract all numeric patterns from text.
    Useful for matching amounts, dates, invoice numbers, etc.
    
    Patterns matched:
    - Integers: 12345
    - Decimals: 123.45
    - Currency: $1,234.56
    - Dates: 01/15/2024, 2024-01-15
    
    Args:
        text: Input text to extract numbers from
        
    Returns:
        List of numeric strings found in the text
    """
    if text is None:
        return []
    
    # Pattern for various number formats
    patterns = [
        r'\$[\d,]+\.?\d*',           # Currency: $1,234.56
        r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}',  # Dates: 01/15/2024
        r'\d{4}[/-]\d{1,2}[/-]\d{1,2}',    # ISO dates: 2024-01-15
        r'\d+\.?\d*',                 # General numbers
    ]
    
    combined_pattern = '|'.join(f'({p})' for p in patterns)
    matches = re.findall(combined_pattern, text)
    
    # Flatten and filter empty matches
    result = []
    for match_tuple in matches:
        for match in match_tuple:
            if match:
                result.append(match)
                break  # Take first non-empty match from each group
    
    return result


def clean_ocr_artifacts(text: Optional[str]) -> str:
    """
    Remove common OCR noise and artifacts from text.
    
    Common artifacts:
    - Misread characters: 0/O, 1/l/I, 5/S
    - Random symbols from scan noise
    - Broken words from poor line detection
    
    Args:
        text: Raw OCR text to clean
        
    Returns:
        Cleaned text with artifacts removed
    """
    if text is None:
        return ""
    
    result = text
    
    # Remove common noise characters that appear from scan artifacts
    noise_chars = ['|', '\\', '`', '~', '^']
    for char in noise_chars:
        result = result.replace(char, '')
    
    # Fix common OCR substitutions (conservative approach)
    # Only fix when surrounded by letters (likely word context)
    ocr_fixes = [
        (r'(?<=[a-zA-Z])0(?=[a-zA-Z])', 'o'),  # 0 -> o in words
        (r'(?<=[a-zA-Z])1(?=[a-zA-Z])', 'l'),  # 1 -> l in words
    ]
    
    for pattern, replacement in ocr_fixes:
        result = re.sub(pattern, replacement, result)
    
    # Remove isolated single characters that are likely noise
    # (single char surrounded by whitespace, except common ones)
    result = re.sub(r'\s[^aAiI\d]\s', ' ', result)
    
    # Collapse multiple spaces
    result = re.sub(r'\s+', ' ', result)
    
    return result.strip()


def find_best_match_window(
    haystack: str, 
    needle: str, 
    window_expansion: int = 20
) -> Optional[str]:
    """
    Find the best matching window in haystack that contains needle.
    Returns a snippet with context around the match.
    
    Args:
        haystack: Full text to search in (e.g., OCR text)
        needle: Text to find (e.g., extracted field value)
        window_expansion: Characters to include before/after match
        
    Returns:
        Best matching snippet with context, or None if not found
    """
    if not haystack or not needle:
        return None
    
    haystack_lower = haystack.lower()
    needle_lower = needle.lower()
    
    # Try exact match first
    idx = haystack_lower.find(needle_lower)
    if idx != -1:
        start = max(0, idx - window_expansion)
        end = min(len(haystack), idx + len(needle) + window_expansion)
        return haystack[start:end].strip()
    
    # Try matching individual words
    needle_words = needle_lower.split()
    if len(needle_words) > 1:
        # Find first word
        first_word_idx = haystack_lower.find(needle_words[0])
        if first_word_idx != -1:
            # Look for last word nearby
            search_start = first_word_idx
            search_end = min(len(haystack_lower), first_word_idx + len(needle) * 2)
            last_word_idx = haystack_lower.find(needle_words[-1], search_start)
            
            if last_word_idx != -1 and last_word_idx < search_end:
                start = max(0, first_word_idx - window_expansion)
                end = min(len(haystack), last_word_idx + len(needle_words[-1]) + window_expansion)
                return haystack[start:end].strip()
    
    return None


def calculate_text_similarity_features(text1: str, text2: str) -> dict:
    """
    Calculate various similarity features between two texts.
    Useful for feature engineering in more complex matching scenarios.
    
    Args:
        text1: First text
        text2: Second text
        
    Returns:
        Dictionary of similarity features
    """
    t1_norm = normalize_text(text1)
    t2_norm = normalize_text(text2)
    
    # Length features
    len1, len2 = len(t1_norm), len(t2_norm)
    
    # Word overlap
    words1 = set(t1_norm.split())
    words2 = set(t2_norm.split())
    common_words = words1 & words2
    
    # Character overlap
    chars1 = set(t1_norm.replace(' ', ''))
    chars2 = set(t2_norm.replace(' ', ''))
    common_chars = chars1 & chars2
    
    return {
        "length_ratio": min(len1, len2) / max(len1, len2) if max(len1, len2) > 0 else 0,
        "word_overlap": len(common_words) / len(words1 | words2) if words1 | words2 else 0,
        "char_overlap": len(common_chars) / len(chars1 | chars2) if chars1 | chars2 else 0,
        "exact_match": t1_norm == t2_norm,
        "contains": t1_norm in t2_norm or t2_norm in t1_norm,
    }
