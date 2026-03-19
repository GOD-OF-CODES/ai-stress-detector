"""
Generate synthetic training data for exam anxiety classification.
Creates realistic questionnaire responses mapped to anxiety levels.
"""

import json
import random
import csv
import os
import numpy as np

random.seed(42)
np.random.seed(42)

# Reverse-scored items (0-indexed: items 5, 14, 15 → indices 4, 13, 14)
REVERSE_ITEMS = {4, 13, 14}

# Anxiety level definitions with score ranges and response profiles
LEVEL_PROFILES = {
    'low': {
        'normal_mean': 2.0, 'normal_std': 0.7,
        'reverse_mean': 4.0, 'reverse_std': 0.7,
        'sentiment_range': (0.1, 0.8),
        'keyword_range': (0, 2),
    },
    'moderate': {
        'normal_mean': 2.8, 'normal_std': 0.8,
        'reverse_mean': 3.0, 'reverse_std': 0.8,
        'sentiment_range': (-0.2, 0.3),
        'keyword_range': (1, 5),
    },
    'high': {
        'normal_mean': 3.8, 'normal_std': 0.7,
        'reverse_mean': 2.2, 'reverse_std': 0.7,
        'sentiment_range': (-0.5, 0.0),
        'keyword_range': (3, 8),
    },
    'severe': {
        'normal_mean': 4.5, 'normal_std': 0.5,
        'reverse_mean': 1.5, 'reverse_std': 0.5,
        'sentiment_range': (-0.9, -0.3),
        'keyword_range': (5, 15),
    },
}

NUM_SAMPLES_PER_LEVEL = 500


def generate_answers(profile):
    """Generate 15 questionnaire answers based on an anxiety profile."""
    answers = []
    for i in range(15):
        if i in REVERSE_ITEMS:
            val = np.random.normal(profile['reverse_mean'], profile['reverse_std'])
        else:
            val = np.random.normal(profile['normal_mean'], profile['normal_std'])
        answers.append(int(np.clip(round(val), 1, 5)))
    return answers


def compute_total_score(answers):
    """Compute total score with reverse scoring (matches utils/scoring.py logic)."""
    processed = list(answers)
    for i in REVERSE_ITEMS:
        processed[i] = 6 - processed[i]
    return sum(processed)


def generate_dataset():
    """Generate the full synthetic dataset."""
    rows = []

    for level, profile in LEVEL_PROFILES.items():
        for _ in range(NUM_SAMPLES_PER_LEVEL):
            answers = generate_answers(profile)
            total_score = compute_total_score(answers)

            # Generate NLP features (simulating free-text analysis)
            has_text = random.random() > 0.15  # 85% provide free text
            if has_text:
                sentiment = round(random.uniform(*profile['sentiment_range']), 4)
                keywords = random.randint(*profile['keyword_range'])
            else:
                sentiment = 0.0
                keywords = 0

            row = answers + [total_score, sentiment, keywords, int(has_text), level]
            rows.append(row)

    random.shuffle(rows)

    # Write CSV
    os.makedirs('data', exist_ok=True)
    header = [f'q{i+1}' for i in range(15)] + [
        'total_score', 'nlp_sentiment', 'nlp_keywords', 'has_free_text', 'level'
    ]

    output_path = os.path.join('data', 'training_data.csv')
    with open(output_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)

    print(f"Generated {len(rows)} samples -> {output_path}")
    print(f"Distribution: {NUM_SAMPLES_PER_LEVEL} per level x {len(LEVEL_PROFILES)} levels")

    # Print sample stats
    for level in LEVEL_PROFILES:
        level_rows = [r for r in rows if r[-1] == level]
        scores = [r[15] for r in level_rows]
        print(f"  {level:>8}: score range [{min(scores)}-{max(scores)}], mean={np.mean(scores):.1f}")


if __name__ == '__main__':
    generate_dataset()
