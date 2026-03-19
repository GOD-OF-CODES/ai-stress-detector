import json
import os

import config

_questionnaire = None


def _load_questionnaire():
    global _questionnaire
    if _questionnaire is None:
        path = os.path.join(config.BASE_DIR, 'data', 'questionnaire.json')
        with open(path, 'r') as f:
            _questionnaire = json.load(f)
    return _questionnaire


def compute_questionnaire_score(answers):
    """Score the 15-item questionnaire, handling reverse-scored items.

    Args:
        answers: list of 15 integers (1-5 scale).

    Returns:
        (total_score, sub_scores, processed_answers)
        - total_score: float, sum of processed answers (higher = more anxiety)
        - sub_scores: dict mapping sub-scale name to its average score
        - processed_answers: list of 15 ints after reverse scoring
    """
    q = _load_questionnaire()
    reverse_items = set(q['reverse_scored_items'])
    sub_score_mapping = q['sub_score_mapping']

    processed = []
    for i, val in enumerate(answers):
        val = int(val)
        question_id = i + 1
        if question_id in reverse_items:
            val = 6 - val  # reverse: 1->5, 2->4, 3->3, 4->2, 5->1
        processed.append(val)

    total_score = float(sum(processed))

    sub_scores = {}
    for name, question_ids in sub_score_mapping.items():
        indices = [qid - 1 for qid in question_ids]
        values = [processed[i] for i in indices]
        sub_scores[name] = round(sum(values) / len(values), 2)

    return total_score, sub_scores, processed


def compute_combined_score(total_score, nlp_sentiment, nlp_keywords, free_text):
    """Combine questionnaire score with NLP features into a 0-100 scale.

    Args:
        total_score: float from compute_questionnaire_score (15-75 range).
        nlp_sentiment: float polarity (-1 to 1) or None if no text.
        nlp_keywords: int count of anxiety keywords.
        free_text: the raw free-text string (used to check if text was provided).

    Returns:
        float combined score on 0-100 scale.
    """
    # Normalize questionnaire score from 15-75 to 0-100
    q_normalized = ((total_score - 15) / 60) * 100

    if not free_text or not free_text.strip() or nlp_sentiment is None:
        return round(q_normalized, 2)

    # Sentiment contribution: negative sentiment increases anxiety score
    # polarity ranges -1 (negative) to 1 (positive), invert and scale to 0-100
    sentiment_score = ((1 - nlp_sentiment) / 2) * 100

    # Keyword contribution: more keywords = higher anxiety, cap at 10
    keyword_score = min(nlp_keywords / 10, 1.0) * 100

    # Weighted combination: 70% questionnaire, 20% sentiment, 10% keywords
    combined = 0.70 * q_normalized + 0.20 * sentiment_score + 0.10 * keyword_score
    return round(min(max(combined, 0), 100), 2)


def get_recommendations(predicted_level):
    """Return a list of recommendations based on the predicted anxiety level.

    Args:
        predicted_level: str, one of 'low', 'moderate', 'high', 'severe'.

    Returns:
        list of recommendation strings.
    """
    level = (predicted_level or '').lower()

    base = [
        'Maintain a consistent study schedule to build confidence.',
        'Practice good sleep hygiene, especially before exams.',
    ]

    if level == 'low':
        return base + [
            'Continue your current coping strategies - they seem to be working well.',
            'Consider sharing your study techniques with peers who may be struggling.',
        ]

    if level == 'moderate':
        return base + [
            'Try deep breathing exercises before and during exams.',
            'Break study material into smaller, manageable chunks.',
            'Practice with past exam papers under timed conditions.',
            'Consider talking to a study group for support.',
        ]

    if level == 'high':
        return base + [
            'Practice relaxation techniques such as progressive muscle relaxation.',
            'Speak with your academic advisor about exam accommodations.',
            'Limit caffeine intake during exam preparation periods.',
            'Try mindfulness meditation for 10 minutes daily.',
            'Consider reaching out to your campus counseling center.',
        ]

    if level == 'severe':
        return base + [
            'Strongly consider seeking support from a counselor or therapist.',
            'Talk to your professors about your anxiety - many offer accommodations.',
            'Practice grounding techniques (5-4-3-2-1 sensory exercise).',
            'Establish a daily relaxation routine with guided meditation.',
            'Reach out to your campus mental health services as soon as possible.',
            'Remember: seeking help is a sign of strength, not weakness.',
        ]

    # Fallback for unknown levels
    return base + [
        'Consider speaking with a counselor if anxiety persists.',
        'Practice regular self-care and stress management techniques.',
    ]
