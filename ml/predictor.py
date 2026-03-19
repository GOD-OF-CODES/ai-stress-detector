"""
ML-based anxiety level prediction.
Loads trained model and provides predict_anxiety() for use by app.py.
"""

import os
import numpy as np
import joblib

_MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'models')
_clf = None
_le = None


def _load_model():
    """Load the trained model and label encoder (lazy, once)."""
    global _clf, _le
    model_path = os.path.join(_MODEL_DIR, 'anxiety_clf.pkl')
    encoder_path = os.path.join(_MODEL_DIR, 'label_encoder.pkl')

    if not os.path.exists(model_path):
        raise FileNotFoundError(
            f"Trained model not found at {model_path}. "
            "Run 'python generate_dataset.py && python train_model.py' first."
        )

    _clf = joblib.load(model_path)
    _le = joblib.load(encoder_path)


def _compute_total_score(answers):
    """Compute total score with reverse scoring."""
    reverse_items = {4, 13, 14}  # 0-indexed
    processed = list(answers)
    for i in reverse_items:
        processed[i] = 6 - processed[i]
    return sum(processed)


def predict_anxiety(answers, free_text=None):
    """
    Predict anxiety level from questionnaire answers and optional free text.

    Args:
        answers: List of 15 integers (1-5 scale)
        free_text: Optional free-text response string (or None)

    Returns:
        Tuple of (predicted_level, confidence)
        - predicted_level: 'low', 'moderate', 'high', or 'severe'
        - confidence: float 0-1
    """
    global _clf, _le
    if _clf is None:
        _load_model()

    total_score = _compute_total_score(answers)

    # Extract NLP features if free text provided
    has_text = 0
    sentiment = 0.0
    keywords = 0

    if free_text and free_text.strip():
        has_text = 1
        try:
            from nlp.analyzer import extract_text_features
            features = extract_text_features(free_text)
            sentiment = features['polarity']
            keywords = features['anxiety_keyword_count']
        except Exception:
            pass  # Fall back to questionnaire-only features

    # Build feature vector: 15 answers + total_score + sentiment + keywords + has_text
    feature_vector = np.array(
        list(answers) + [total_score, sentiment, keywords, has_text],
        dtype=float
    ).reshape(1, -1)

    # Predict with probabilities
    proba = _clf.predict_proba(feature_vector)[0]
    pred_idx = np.argmax(proba)
    predicted_level = _le.inverse_transform([pred_idx])[0]
    confidence = round(float(proba[pred_idx]), 4)

    return predicted_level, confidence
