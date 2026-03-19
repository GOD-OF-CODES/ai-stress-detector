"""
Train a lightweight anxiety level classifier.
Uses a Random Forest on questionnaire answers + NLP features.
"""

import os
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import LabelEncoder
import joblib


def train():
    data_path = os.path.join('data', 'training_data.csv')
    if not os.path.exists(data_path):
        print("Training data not found. Running generate_dataset.py first...")
        from generate_dataset import generate_dataset
        generate_dataset()

    df = pd.read_csv(data_path)
    print(f"Loaded {len(df)} samples")

    # Features: 15 question answers + total_score + nlp_sentiment + nlp_keywords + has_free_text
    feature_cols = [f'q{i+1}' for i in range(15)] + [
        'total_score', 'nlp_sentiment', 'nlp_keywords', 'has_free_text'
    ]
    X = df[feature_cols].values
    y = df['level'].values

    # Encode labels
    le = LabelEncoder()
    le.fit(['low', 'moderate', 'high', 'severe'])
    y_encoded = le.transform(y)

    # Train Random Forest
    clf = RandomForestClassifier(
        n_estimators=100,
        max_depth=12,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1,
    )

    # Cross-validation
    scores = cross_val_score(clf, X, y_encoded, cv=5, scoring='accuracy')
    print(f"Cross-val accuracy: {scores.mean():.4f} (+/- {scores.std():.4f})")

    # Train on full data
    clf.fit(X, y_encoded)

    # Save model and label encoder
    os.makedirs('models', exist_ok=True)
    model_path = os.path.join('models', 'anxiety_clf.pkl')
    encoder_path = os.path.join('models', 'label_encoder.pkl')

    joblib.dump(clf, model_path)
    joblib.dump(le, encoder_path)

    model_size = os.path.getsize(model_path) / (1024 * 1024)
    encoder_size = os.path.getsize(encoder_path) / (1024 * 1024)
    print(f"Saved model: {model_path} ({model_size:.2f} MB)")
    print(f"Saved encoder: {encoder_path} ({encoder_size:.3f} MB)")
    print(f"Total size: {model_size + encoder_size:.2f} MB")

    # Feature importance
    importances = clf.feature_importances_
    top_features = sorted(zip(feature_cols, importances), key=lambda x: -x[1])[:5]
    print("\nTop 5 features:")
    for name, imp in top_features:
        print(f"  {name}: {imp:.4f}")


if __name__ == '__main__':
    train()
