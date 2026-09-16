import re
import math
from collections import Counter


# =========================================================
# TEXT CLEANING
# =========================================================

def clean_text(text):
    if not text:
        return ""

    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    text = text.strip()

    return text


# =========================================================
# SENTENCE SPLITTER
# =========================================================

def split_sentences(text):

    text = clean_text(text)

    if not text:
        return []

    sentences = re.split(r"(?<=[.!?])\s+", text)

    sentences = [
        sentence.strip()
        for sentence in sentences
        if len(sentence.strip()) > 20
    ]

    return sentences


# =========================================================
# WORD TOKENIZER
# =========================================================

def tokenize(text):

    words = re.findall(
        r"\b[a-zA-Z][a-zA-Z0-9'-]*\b",
        text.lower()
    )

    return words


# =========================================================
# STOP WORDS
# =========================================================

STOP_WORDS = {
    "the", "is", "are", "was", "were",
    "a", "an", "and", "or", "but",
    "of", "to", "in", "on", "for",
    "with", "from", "at", "by",
    "as", "it", "this", "that",
    "these", "those", "be", "been",
    "has", "have", "had",
    "he", "she", "they", "them",
    "his", "her", "their",
    "we", "you", "your",
    "will", "would", "could",
    "should", "can", "may",
    "not", "than", "then",
    "into", "about", "after",
    "before", "over", "under"
}


# =========================================================
# WORD FREQUENCY
# =========================================================

def calculate_word_frequency(text):

    words = tokenize(text)

    useful_words = [
        word
        for word in words
        if word not in STOP_WORDS
        and len(word) > 2
    ]

    frequency = Counter(useful_words)

    if not frequency:
        return {}

    maximum = max(frequency.values())

    normalized_frequency = {
        word: count / maximum
        for word, count in frequency.items()
    }

    return normalized_frequency


# =========================================================
# SENTENCE SCORE
# =========================================================

def score_sentence(sentence, word_frequency):

    words = tokenize(sentence)

    if not words:
        return 0

    score = 0

    for word in words:

        if word in word_frequency:
            score += word_frequency[word]

    return score / math.sqrt(len(words))


# =========================================================
# EXTRACTIVE SUMMARIZER
# =========================================================

def generate_summary(text, max_sentences=3):

    text = clean_text(text)

    if not text:
        return "No content available for summarization."

    sentences = split_sentences(text)

    if not sentences:
        return text[:500]

    # Short content
    if len(sentences) <= max_sentences:
        return " ".join(sentences)

    word_frequency = calculate_word_frequency(text)

    scored_sentences = []

    for index, sentence in enumerate(sentences):

        score = score_sentence(
            sentence,
            word_frequency
        )

        scored_sentences.append(
            (index, sentence, score)
        )

    # Highest scoring sentences
    ranked = sorted(
        scored_sentences,
        key=lambda item: item[2],
        reverse=True
    )

    selected = ranked[:max_sentences]

    # Restore original order
    selected = sorted(
        selected,
        key=lambda item: item[0]
    )

    summary = " ".join(
        item[1]
        for item in selected
    )

    return summary


# =========================================================
# KEY POINTS
# =========================================================

def generate_key_points(text, max_points=5):

    text = clean_text(text)

    sentences = split_sentences(text)

    if not sentences:
        return []

    word_frequency = calculate_word_frequency(text)

    scored_sentences = []

    for index, sentence in enumerate(sentences):

        score = score_sentence(
            sentence,
            word_frequency
        )

        scored_sentences.append(
            (index, sentence, score)
        )

    ranked = sorted(
        scored_sentences,
        key=lambda item: item[2],
        reverse=True
    )

    selected = ranked[:max_points]

    selected = sorted(
        selected,
        key=lambda item: item[0]
    )

    return [
        item[1]
        for item in selected
    ]


# =========================================================
# MAIN FUNCTION
# =========================================================

def summarize_news(title, description="", content=""):

    parts = []

    if title:
        parts.append(clean_text(title))

    if description:
        parts.append(clean_text(description))

    if content:
        parts.append(clean_text(content))

    combined_text = " ".join(parts)

    summary = generate_summary(
        combined_text,
        max_sentences=3
    )

    key_points = generate_key_points(
        combined_text,
        max_points=5
    )

    return {
        "summary": summary,
        "key_points": key_points
    }