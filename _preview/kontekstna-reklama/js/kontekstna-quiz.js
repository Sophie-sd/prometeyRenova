/* Step switcher for the static quiz. Nothing is sent over the network. */
(function () {
    'use strict';

    document.documentElement.classList.add('pl-kr-js');

    function boot() {
        initReviews();
        initQuiz();
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', boot);
    } else {
        boot();
    }

    function initReviews() {
        var buttons = document.querySelectorAll('[data-pl-rs-review-more]');
        if (!buttons.length) return;

        function overflows(text) {
            if (text.scrollHeight > text.clientHeight) return true;
            text.classList.remove('is-collapsed');
            var full = text.scrollHeight;
            text.classList.add('is-collapsed');
            return full > text.clientHeight;
        }

        function sync(text, btn) {
            if (text.classList.contains('is-expanded')) {
                btn.hidden = false;
                return;
            }
            text.classList.add('is-collapsed');
            btn.hidden = !overflows(text);
        }

        Array.prototype.forEach.call(buttons, function (btn) {
            var text = document.getElementById(btn.getAttribute('aria-controls'));
            if (!text) return;
            text.classList.add('is-collapsed');
            text.classList.remove('is-expanded');
            btn.setAttribute('aria-expanded', 'false');
            btn.addEventListener('click', function () {
                var expand = text.classList.contains('is-collapsed');
                text.classList.toggle('is-collapsed', !expand);
                text.classList.toggle('is-expanded', expand);
                btn.setAttribute('aria-expanded', expand ? 'true' : 'false');
                if (!expand) sync(text, btn);
            });
            sync(text, btn);
        });
    }

    function initQuiz() {
        var root = document.querySelector('[data-kr-quiz]');
        var form = document.getElementById('kr-quiz-form');
        if (!root || !form) return;

        var steps = Array.prototype.slice.call(form.querySelectorAll('.pl-kr-quiz__step'));
        var bar = form.querySelector('[data-kr-bar]');
        var stepNum = form.querySelector('[data-kr-step]');
        var stepLabel = form.querySelector('[data-kr-step-label]');
        var lastLabel = form.querySelector('[data-kr-last-label]');
        var nav = form.querySelector('[data-kr-nav]');
        var nextBtn = form.querySelector('[data-kr-next]');
        var skipBtn = form.querySelector('[data-kr-skip]');
        var note = form.querySelector('[data-kr-site-note]');
        var phone = document.getElementById('kr-quiz-phone');
        var phoneError = form.querySelector('[data-kr-phone-error]');
        var progress = form.querySelector('[data-kr-progress]');
        var card = root.querySelector('[data-kr-quiz-card]');
        var closeBtn = root.querySelector('[data-kr-quiz-close]');
        var scrim = root.querySelector('[data-kr-quiz-scrim]');
        var current = 0;
        var lastFocus = null;

        function isQuestion(step) {
            var kind = step.getAttribute('data-step');
            return kind !== 'contact' && kind !== 'thanks';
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
            var kind = step.getAttribute('data-step');
            var question = isQuestion(step);

            if (bar) {
                bar.setAttribute('data-progress', question ? String(index + 1) : 'done');
            }
            if (stepNum && question) stepNum.textContent = String(index + 1);
            if (stepLabel) stepLabel.hidden = !question;
            if (lastLabel) lastLabel.hidden = kind !== 'contact';
            if (progress) progress.hidden = kind === 'thanks';
            if (nav) nav.hidden = !question;
            if (nextBtn && question) nextBtn.disabled = !answered(step);
            if (kind === 'contact') syncNote();
            current = index;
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

        function phoneMessage() {
            if (!phone) return '';
            var digits = phone.value.replace(/\D/g, '');
            if (!digits.length) return 'Внесіть номер телефону';
            if (digits.length < 7) return 'Введіть коректний номер телефону';
            return '';
        }

        function setPhoneError(message) {
            if (!phone || !phoneError) return;
            if (!message) {
                phoneError.textContent = '';
                phoneError.hidden = true;
                phone.classList.remove('is-error');
                phone.removeAttribute('aria-invalid');
                phone.removeAttribute('aria-describedby');
                return;
            }
            phoneError.textContent = message;
            phoneError.hidden = false;
            phone.classList.add('is-error');
            phone.setAttribute('aria-invalid', 'true');
            phone.setAttribute('aria-describedby', 'kr-quiz-phone-error');
        }

        function focusables() {
            return Array.prototype.filter.call(
                root.querySelectorAll('button, a[href], input'),
                function (el) {
                    if (el.disabled || el.closest('[hidden]')) return false;
                    return el.getClientRects().length > 0;
                }
            );
        }

        function openQuiz(from) {
            lastFocus = from || null;
            root.classList.add('is-open');
            if (card) {
                card.setAttribute('role', 'dialog');
                card.setAttribute('aria-modal', 'true');
                card.setAttribute('aria-labelledby', 'kr-quiz-dialog-title');
            }
            document.documentElement.classList.add('pl-kr-lock');
            var target = closeBtn || focusables()[0];
            if (target) target.focus();
        }

        function closeQuiz() {
            root.classList.remove('is-open');
            if (card) {
                card.removeAttribute('role');
                card.removeAttribute('aria-modal');
            }
            document.documentElement.classList.remove('pl-kr-lock');
            if (lastFocus && typeof lastFocus.focus === 'function') lastFocus.focus();
        }

        form.addEventListener('change', function (e) {
            var input = e.target;
            if (!input || input.type !== 'radio') return;
            var step = input.closest('.pl-kr-quiz__step');
            if (step !== steps[current] || !isQuestion(step)) return;
            if (nextBtn) nextBtn.disabled = false;
        });

        form.addEventListener('submit', function (e) {
            e.preventDefault();
            var message = phoneMessage();
            if (message) {
                setPhoneError(message);
                if (phone) phone.focus();
                return;
            }
            setPhoneError('');
            var thanks = -1;
            steps.forEach(function (step, i) {
                if (step.getAttribute('data-step') === 'thanks') thanks = i;
            });
            if (thanks >= 0) show(thanks);
        });

        form.addEventListener('keydown', function (e) {
            if (e.key !== 'Enter' || e.isComposing) return;
            if (!steps[current] || !isQuestion(steps[current])) return;
            var tag = e.target && e.target.tagName;
            if (tag === 'BUTTON' || tag === 'A' || tag === 'TEXTAREA') return;
            e.preventDefault();
            go(true);
        });

        if (phone) phone.addEventListener('input', function () { setPhoneError(''); });
        if (nextBtn) nextBtn.addEventListener('click', function () { go(true); });
        if (skipBtn) skipBtn.addEventListener('click', function () { go(false); });
        if (closeBtn) closeBtn.addEventListener('click', closeQuiz);
        if (scrim) scrim.addEventListener('click', closeQuiz);

        document.addEventListener('click', function (e) {
            var link = e.target.closest && e.target.closest('a[href="#kr-quiz"]');
            if (!link) return;
            openQuiz(link);
        });

        document.addEventListener('keydown', function (e) {
            if (!root.classList.contains('is-open')) return;
            if (e.key === 'Escape') {
                closeQuiz();
                return;
            }
            if (e.key !== 'Tab') return;
            var items = focusables();
            if (!items.length) return;
            var first = items[0];
            var last = items[items.length - 1];
            if (e.shiftKey && document.activeElement === first) {
                e.preventDefault();
                last.focus();
            } else if (!e.shiftKey && document.activeElement === last) {
                e.preventDefault();
                first.focus();
            }
        });

        if (window.location.hash === '#kr-quiz') openQuiz(null);
        window.addEventListener('hashchange', function () {
            if (window.location.hash === '#kr-quiz') openQuiz(null);
        });

        show(0);
    }
}());
