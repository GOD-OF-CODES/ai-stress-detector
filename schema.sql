CREATE TABLE IF NOT EXISTS assessments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    questionnaire_scores TEXT NOT NULL,
    free_text_response TEXT,
    nlp_sentiment_score REAL,
    nlp_anxiety_keywords_count INTEGER,
    total_questionnaire_score REAL,
    combined_score REAL,
    predicted_level TEXT NOT NULL,
    model_confidence REAL,
    sub_scores TEXT
);

CREATE TABLE IF NOT EXISTS feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    assessment_id INTEGER,
    helpful BOOLEAN,
    comment TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (assessment_id) REFERENCES assessments(id)
);
