import re
from textblob import TextBlob

ANXIETY_KEYWORDS = [
    'anxious', 'anxiety', 'nervous', 'worried', 'worry', 'scared', 'fear',
    'panic', 'dread', 'terrified', 'stress', 'stressed', 'tense', 'uneasy',
    'overwhelmed', 'helpless', 'hopeless', 'restless', 'insomnia', 'sleepless',
    'nauseous', 'sweating', 'trembling', 'shaking', 'racing', 'pounding',
    'fail', 'failure', 'blank', 'freeze', 'forgot', 'forget', 'confused',
    'distracted', 'unprepared', 'inadequate', 'stupid', 'dumb', 'worthless',
    'catastrophe', 'disaster', 'horrible', 'terrible', 'awful', 'nightmare',
    'apprehensive', 'agitated', 'frantic', 'desperate', 'doom',
]

_keyword_pattern = re.compile(
    r'\b(' + '|'.join(re.escape(kw) for kw in ANXIETY_KEYWORDS) + r')\b',
    re.IGNORECASE,
)


def extract_text_features(text):
    """Analyze free-text response for sentiment polarity and anxiety keywords.

    Args:
        text: The user's free-text response string.

    Returns:
        dict with 'polarity' (float, -1 to 1) and 'anxiety_keyword_count' (int).
    """
    if not text or not text.strip():
        return {'polarity': 0.0, 'anxiety_keyword_count': 0}

    blob = TextBlob(text)
    polarity = blob.sentiment.polarity

    matches = _keyword_pattern.findall(text)
    anxiety_keyword_count = len(matches)

    return {
        'polarity': round(polarity, 4),
        'anxiety_keyword_count': anxiety_keyword_count,
    }
