/* Step switcher for /kontekstna-reklama/. base.js posts the form. */
(function () {
    'use strict';

    function boot() {
        initQuiz();
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', boot);
    } else {
        boot();
    }

    function initQuiz() {
        var quiz = document.querySelector('.pl-kr-quiz[data-kr-quiz]');
        var startBtn = document.querySelector('[data-kr-start]');
        var opened = false;

        if (quiz) quiz.setAttribute('hidden', '');

        function openQuiz(skipScroll) {
            if (opened || !quiz) return;
            opened = true;
            var band = document.getElementById('kr-quiz');
            if (band) band.classList.add('pl-kr-quiz-band--open');
            quiz.removeAttribute('hidden');
            if (startBtn) startBtn.setAttribute('hidden', '');
            var first = quiz.querySelector('[data-step="1"] .pl-kr-quiz__option input:checked')
                || quiz.querySelector('[data-step="1"] .pl-kr-quiz__option input');
            if (first && first.focus) first.focus({ preventScroll: true });
            if (skipScroll) return;
            var anchor = document.getElementById('kr-quiz');
            if (anchor && anchor.scrollIntoView) anchor.scrollIntoView();
        }

        document.addEventListener('click', function (e) {
            var t = e.target;
            if (!t || !t.closest) return;
            if (!t.closest('a[href="#kr-quiz"], [data-kr-start]')) return;
            openQuiz(!!t.closest('[data-calc-scroll]'));
        });

        if (location.hash === '#kr-quiz') openQuiz();

        var form = document.getElementById('kr-quiz-form');
        if (!form) return;

        var steps = Array.prototype.slice.call(form.querySelectorAll('.pl-kr-quiz__step'));
        var bar = form.querySelector('[data-kr-bar]');
        var stepNum = form.querySelector('[data-kr-step]');
        var stepLabel = form.querySelector('[data-kr-step-label]');
        var nav = form.querySelector('[data-kr-nav]');
        var prevBtn = form.querySelector('[data-kr-prev]');
        var nextBtn = form.querySelector('[data-kr-next]');
        var skipBtn = form.querySelector('[data-kr-skip]');
        var note = form.querySelector('[data-kr-site-note]');
        var phone = document.getElementById('kr-quiz-phone');
        var details = document.getElementById('kr-quiz-details');
        var submitBtn = form.querySelector('button[type="submit"]');
        var current = 0;

        function isQuestion(step) {
            return step.getAttribute('data-step') !== 'contact';
        }

        function answered(step) {
            return !!step.querySelector('input:checked');
        }

        function show(index) {
            steps.forEach(function (step, i) {
                if (i === index) step.removeAttribute('hidden');
                else step.setAttribute('hidden', '');
            });

            var step = steps[index];
            var question = isQuestion(step);

            if (bar) bar.setAttribute('data-progress', question ? String(index + 1) : 'done');
            if (stepNum && question) stepNum.textContent = String(index + 1);
            if (stepLabel) stepLabel.hidden = !question;
            if (nav) nav.hidden = !question;
            setPrevSlot(index > 0 && question);
            if (nextBtn && question) nextBtn.disabled = !answered(step);
            if (!question) syncNote();
            current = index;
        }

        function setPrevSlot(visible) {
            if (!prevBtn) return;
            if (visible) {
                prevBtn.classList.remove('pl-kr-quiz__prev--slot');
                prevBtn.setAttribute('aria-hidden', 'false');
                prevBtn.setAttribute('tabindex', '0');
                return;
            }
            prevBtn.classList.add('pl-kr-quiz__prev--slot');
            prevBtn.setAttribute('aria-hidden', 'true');
            prevBtn.setAttribute('tabindex', '-1');
        }

        function syncNote() {
            if (!note) return;
            var picked = form.querySelector('input[name="q3"]:checked');
            var weak = picked && (picked.value === 'old' || picked.value === 'none');
            note.hidden = !weak;
        }

        function go(requireAnswer) {
            var step = steps[current];
            if (!step || !isQuestion(step)) return;
            if (requireAnswer && !answered(step)) return;
            if (current < steps.length - 1) show(current + 1);
        }

        function goPrev() {
            if (current > 0 && steps[current] && isQuestion(steps[current])) show(current - 1);
        }

        function optionAnswer(input) {
            var label = input.closest('label');
            if (!label) return '';
            var span = label.querySelector('span');
            return span ? span.textContent.replace(/\s+/g, ' ').trim() : '';
        }

        function compileDetails() {
            if (!details) return;
            var lines = [form.getAttribute('data-kr-prefix') || 'Google Ads (контекстна реклама)'];
            steps.forEach(function (step) {
                var n = step.getAttribute('data-step');
                if (n !== '1' && n !== '2' && n !== '3' && n !== '4' && n !== '5') return;
                var picked = step.querySelector('input:checked');
                if (!picked) return;
                var q = step.querySelector('.pl-kr-quiz__question');
                var question = q ? q.textContent.replace(/\s+/g, ' ').trim() : '';
                lines.push(question + ': ' + optionAnswer(picked));
            });
            details.value = lines.join('\n');
        }

        function handleSubmitClick(e) {
            var r = window.PhoneMask.check(phone);
            if (!r.valid) {
                e.preventDefault();
                window.PhoneMask.showError(phone, r.message);
                if (phone) phone.focus();
                return;
            }
            compileDetails();
        }

        form.addEventListener('change', function (e) {
            var input = e.target;
            if (!input || input.type !== 'radio') return;
            var step = input.closest('.pl-kr-quiz__step');
            if (step !== steps[current] || !isQuestion(step)) return;
            if (nextBtn) nextBtn.disabled = false;
        });

        form.addEventListener('submit', function () {
            compileDetails();
        }, true);

        form.addEventListener('keydown', function (e) {
            if (e.key !== 'Enter' || e.isComposing) return;
            if (!steps[current] || !isQuestion(steps[current])) return;
            var tag = e.target && e.target.tagName;
            if (tag === 'BUTTON' || tag === 'A' || tag === 'TEXTAREA') return;
            e.preventDefault();
            go(true);
        });

        if (submitBtn) submitBtn.addEventListener('click', handleSubmitClick);
        if (prevBtn) prevBtn.addEventListener('click', goPrev);
        if (nextBtn) nextBtn.addEventListener('click', function () { go(true); });
        if (skipBtn) skipBtn.addEventListener('click', function () { go(false); });

        show(0);
    }
}());
