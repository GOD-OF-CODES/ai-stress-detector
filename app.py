import os
import json
import sqlite3
import uuid
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash, g

import config

app = Flask(__name__)
app.secret_key = config.SECRET_KEY


def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(config.DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db():
    os.makedirs(os.path.dirname(config.DATABASE), exist_ok=True)
    db = sqlite3.connect(config.DATABASE)
    with open(os.path.join(config.BASE_DIR, 'schema.sql'), 'r') as f:
        db.executescript(f.read())
    db.close()


def get_session_id():
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
    return session['session_id']


def load_questionnaire():
    path = os.path.join(config.BASE_DIR, 'data', 'questionnaire.json')
    with open(path, 'r') as f:
        return json.load(f)


# --- Routes ---

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/assess')
def assess():
    questionnaire = load_questionnaire()
    return render_template('questionnaire.html', questionnaire=questionnaire)


@app.route('/assess/freetext')
def freetext():
    questionnaire = load_questionnaire()
    return render_template('freetext.html', prompts=questionnaire['free_text_prompts'])


@app.route('/api/submit', methods=['POST'])
def submit_assessment():
    data = request.get_json()
    if not data or 'answers' not in data:
        return jsonify({'error': 'Missing answers'}), 400

    answers = data['answers']
    free_text = data.get('free_text', '')

    try:
        from utils.scoring import compute_questionnaire_score, compute_combined_score, get_recommendations
        from nlp.analyzer import extract_text_features
        from ml.predictor import predict_anxiety

        total_score, sub_scores, processed = compute_questionnaire_score(answers)

        nlp_sentiment = None
        nlp_keywords = 0
        if free_text and free_text.strip():
            text_features = extract_text_features(free_text)
            nlp_sentiment = text_features['polarity']
            nlp_keywords = text_features['anxiety_keyword_count']

        combined = compute_combined_score(total_score, nlp_sentiment, nlp_keywords, free_text)
        predicted_level, confidence = predict_anxiety(answers, free_text if free_text.strip() else None)
        recommendations = get_recommendations(predicted_level)

        db = get_db()
        cursor = db.execute(
            '''INSERT INTO assessments
               (session_id, questionnaire_scores, free_text_response,
                nlp_sentiment_score, nlp_anxiety_keywords_count,
                total_questionnaire_score, combined_score,
                predicted_level, model_confidence, sub_scores)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
            (get_session_id(), json.dumps(answers), free_text,
             nlp_sentiment, nlp_keywords, total_score, combined,
             predicted_level, confidence, json.dumps(sub_scores))
        )
        db.commit()
        assessment_id = cursor.lastrowid

        return jsonify({
            'assessment_id': assessment_id,
            'redirect': f'/result/{assessment_id}'
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/result/<int:assessment_id>')
def result(assessment_id):
    db = get_db()
    row = db.execute('SELECT * FROM assessments WHERE id = ?', (assessment_id,)).fetchone()
    if not row:
        flash('Assessment not found.', 'danger')
        return redirect(url_for('index'))

    questionnaire = load_questionnaire()
    from utils.scoring import get_recommendations
    assessment = dict(row)
    assessment['questionnaire_scores'] = json.loads(assessment['questionnaire_scores'])
    assessment['sub_scores'] = json.loads(assessment['sub_scores']) if assessment['sub_scores'] else {}
    assessment['recommendations'] = get_recommendations(assessment['predicted_level'])

    return render_template('result.html', assessment=assessment, questionnaire=questionnaire)


@app.route('/api/result/<int:assessment_id>')
def api_result(assessment_id):
    db = get_db()
    row = db.execute('SELECT * FROM assessments WHERE id = ?', (assessment_id,)).fetchone()
    if not row:
        return jsonify({'error': 'Not found'}), 404

    data = dict(row)
    data['questionnaire_scores'] = json.loads(data['questionnaire_scores'])
    data['sub_scores'] = json.loads(data['sub_scores']) if data['sub_scores'] else {}
    return jsonify(data)


@app.route('/history')
def history():
    db = get_db()
    rows = db.execute(
        'SELECT * FROM assessments WHERE session_id = ? ORDER BY timestamp DESC',
        (get_session_id(),)
    ).fetchall()
    assessments = []
    for row in rows:
        a = dict(row)
        a['questionnaire_scores'] = json.loads(a['questionnaire_scores'])
        a['sub_scores'] = json.loads(a['sub_scores']) if a['sub_scores'] else {}
        assessments.append(a)
    return render_template('history.html', assessments=assessments)


@app.route('/api/feedback', methods=['POST'])
def submit_feedback():
    data = request.get_json()
    if not data or 'assessment_id' not in data:
        return jsonify({'error': 'Missing assessment_id'}), 400

    db = get_db()
    db.execute(
        'INSERT INTO feedback (assessment_id, helpful, comment) VALUES (?, ?, ?)',
        (data['assessment_id'], data.get('helpful', True), data.get('comment', ''))
    )
    db.commit()
    return jsonify({'status': 'ok'})


@app.route('/about')
def about():
    return render_template('about.html')


if __name__ == '__main__':
    init_db()
    app.run(debug=config.DEBUG, port=5000)
