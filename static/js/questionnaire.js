/* Questionnaire navigation and answer management */

document.addEventListener('DOMContentLoaded', function () {
    const TOTAL_QUESTIONS = 15;
    const answers = {};
    let currentStep = 0;

    const steps = document.querySelectorAll('.question-step');
    const prevBtn = document.getElementById('prevBtn');
    const nextBtn = document.getElementById('nextBtn');
    const progressBar = document.getElementById('progressBar');
    const progressText = document.getElementById('progressText');

    function showStep(index) {
        steps.forEach(function (s, i) {
            s.style.display = i === index ? 'block' : 'none';
        });
        prevBtn.disabled = index === 0;
        nextBtn.textContent = index === TOTAL_QUESTIONS - 1 ? 'Continue to Free Text' : 'Next';

        var pct = ((index + 1) / TOTAL_QUESTIONS) * 100;
        progressBar.style.width = pct + '%';
        progressText.textContent = 'Question ' + (index + 1) + ' of ' + TOTAL_QUESTIONS;

        // Add section label
        var sectionLabel = document.getElementById('sectionLabel');
        if (sectionLabel) {
            sectionLabel.textContent = index < 10 ? 'Section A: Exam Anxiety Assessment' : 'Section B: Study & Lifestyle Habits';
        }
    }

    function getCurrentAnswer() {
        var step = steps[currentStep];
        var selected = step.querySelector('input[type="radio"]:checked');
        return selected ? parseInt(selected.value) : null;
    }

    // Highlight selected likert option
    document.querySelectorAll('.likert-option input[type="radio"]').forEach(function (radio) {
        radio.addEventListener('change', function () {
            var parent = this.closest('.question-step');
            parent.querySelectorAll('.likert-option').forEach(function (opt) {
                opt.classList.remove('selected');
            });
            this.closest('.likert-option').classList.add('selected');
        });
    });

    nextBtn.addEventListener('click', function () {
        var answer = getCurrentAnswer();
        if (answer === null) {
            // Show inline validation instead of alert
            var step = steps[currentStep];
            var warning = step.querySelector('.validation-warning');
            if (!warning) {
                warning = document.createElement('div');
                warning.className = 'validation-warning text-danger mt-2';
                warning.innerHTML = '<small>Please select an answer before continuing.</small>';
                step.appendChild(warning);
            }
            warning.style.display = 'block';
            return;
        }
        answers[currentStep] = answer;

        if (currentStep === TOTAL_QUESTIONS - 1) {
            // Store all answers and navigate to free text page
            sessionStorage.setItem('answers', JSON.stringify(Object.values(answers)));
            window.location.href = '/assess/freetext';
        } else {
            currentStep++;
            showStep(currentStep);
            // Restore answer if user already answered this question
            if (answers[currentStep] !== undefined) {
                var step = steps[currentStep];
                var radio = step.querySelector('input[value="' + answers[currentStep] + '"]');
                if (radio) {
                    radio.checked = true;
                    radio.closest('.likert-option').classList.add('selected');
                }
            }
        }
    });

    prevBtn.addEventListener('click', function () {
        if (currentStep > 0) {
            // Save current answer before going back
            var answer = getCurrentAnswer();
            if (answer !== null) {
                answers[currentStep] = answer;
            }
            currentStep--;
            showStep(currentStep);
            // Restore previous answer
            if (answers[currentStep] !== undefined) {
                var step = steps[currentStep];
                var radio = step.querySelector('input[value="' + answers[currentStep] + '"]');
                if (radio) {
                    radio.checked = true;
                    radio.closest('.likert-option').classList.add('selected');
                }
            }
        }
    });

    // Allow keyboard navigation
    document.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowRight' || e.key === 'Enter') {
            if (e.target.tagName !== 'TEXTAREA') {
                e.preventDefault();
                nextBtn.click();
            }
        } else if (e.key === 'ArrowLeft') {
            if (e.target.tagName !== 'TEXTAREA') {
                e.preventDefault();
                prevBtn.click();
            }
        }
    });

    // Initialize first step
    showStep(0);
});
