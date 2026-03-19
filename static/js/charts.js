// charts.js — Chart.js visualizations for ExamEase AI

const levelColors = {
    low: '#198754',
    moderate: '#ffc107',
    high: '#fd7e14',
    severe: '#dc3545'
};

// ---- Result Page Charts ----

if (typeof assessmentData !== 'undefined') {

    // 1. Sub-Score Radar Chart
    const subLabels = Object.keys(assessmentData.subScores).map(
        k => k.charAt(0).toUpperCase() + k.slice(1)
    );
    const subValues = Object.values(assessmentData.subScores);

    new Chart(document.getElementById('subScoreChart'), {
        type: 'radar',
        data: {
            labels: subLabels,
            datasets: [{
                label: 'Your Sub-Scores',
                data: subValues,
                backgroundColor: 'rgba(13, 110, 253, 0.15)',
                borderColor: '#0d6efd',
                pointBackgroundColor: '#0d6efd',
                borderWidth: 2
            }]
        },
        options: {
            scales: {
                r: {
                    beginAtZero: true,
                    max: 5,
                    ticks: { stepSize: 1 }
                }
            },
            plugins: { legend: { display: false } }
        }
    });

    // 2. Gauge / Doughnut Chart for Combined Score
    const score = assessmentData.combinedScore;
    const color = levelColors[assessmentData.predictedLevel] || '#6c757d';

    new Chart(document.getElementById('gaugeChart'), {
        type: 'doughnut',
        data: {
            labels: ['Score', 'Remaining'],
            datasets: [{
                data: [score, 100 - score],
                backgroundColor: [color, '#e9ecef'],
                borderWidth: 0
            }]
        },
        options: {
            circumference: 180,
            rotation: -90,
            cutout: '75%',
            plugins: {
                legend: { display: false },
                tooltip: { enabled: false }
            }
        },
        plugins: [{
            id: 'gaugeText',
            afterDraw(chart) {
                const { ctx, chartArea } = chart;
                const cx = (chartArea.left + chartArea.right) / 2;
                const cy = chartArea.bottom - 10;
                ctx.save();
                ctx.textAlign = 'center';
                ctx.font = 'bold 28px Inter, sans-serif';
                ctx.fillStyle = color;
                ctx.fillText(score.toFixed(1), cx, cy - 10);
                ctx.font = '14px Inter, sans-serif';
                ctx.fillStyle = '#6c757d';
                ctx.fillText('out of 100', cx, cy + 10);
                ctx.restore();
            }
        }]
    });

    // 3. Per-Question Bar Chart
    const qLabels = assessmentData.questionnaireScores.map((_, i) => 'Q' + (i + 1));

    new Chart(document.getElementById('questionChart'), {
        type: 'bar',
        data: {
            labels: qLabels,
            datasets: [{
                label: 'Score (1-5)',
                data: assessmentData.questionnaireScores,
                backgroundColor: assessmentData.questionnaireScores.map(v =>
                    v <= 2 ? '#198754' : v <= 3 ? '#ffc107' : v <= 4 ? '#fd7e14' : '#dc3545'
                ),
                borderRadius: 4
            }]
        },
        options: {
            scales: {
                y: { beginAtZero: true, max: 5, ticks: { stepSize: 1 } }
            },
            plugins: { legend: { display: false } }
        }
    });
}

// ---- History Page Trend Chart ----

if (typeof historyData !== 'undefined' && document.getElementById('trendChart')) {
    const sorted = [...historyData].reverse();
    const labels = sorted.map(a => a.timestamp);
    const scores = sorted.map(a => a.combined_score);
    const colors = sorted.map(a => levelColors[a.predicted_level] || '#6c757d');

    new Chart(document.getElementById('trendChart'), {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Combined Score',
                data: scores,
                borderColor: '#0d6efd',
                backgroundColor: 'rgba(13, 110, 253, 0.1)',
                fill: true,
                tension: 0.3,
                pointBackgroundColor: colors,
                pointRadius: 6,
                pointBorderColor: '#fff',
                pointBorderWidth: 2
            }]
        },
        options: {
            scales: {
                y: { beginAtZero: true, max: 100 }
            },
            plugins: { legend: { display: false } }
        }
    });
}
