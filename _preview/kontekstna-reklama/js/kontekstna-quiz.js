/* Step switcher for the static quiz. Nothing is sent over the network. */
(function () {
    'use strict';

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
        var form = document.getElementById('kr-quiz-form');
        if (!form) return;

        var steps = Array.prototype.slice.call(form.querySelectorAll('.pl-kr-quiz__step'));
        var bar = form.querySelector('[data-kr-bar]');
        var stepNum = form.querySelector('[data-kr-step]');
        var stepLabel = form.querySelector('[data-kr-step-label]');
        var nav = form.querySelector('[data-kr-nav]');
        var nextBtn = form.querySelector('[data-kr-next]');
        var skipBtn = form.querySelector('[data-kr-skip]');
        var note = form.querySelector('[data-kr-site-note]');
        var phone = document.getElementById('kr-quiz-phone');
        var phoneError = form.querySelector('[data-kr-phone-error]');
        var current = 0;
        var PHONE_INVALID = 'Введіть коректний номер телефону';
        var PHONE_FOREIGN = 'Приймаємо лише українські номери +380';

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
            if (nextBtn && question) nextBtn.disabled = !answered(step);
            if (!question) syncNote();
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
            var raw = phone.value.trim();
            var digits = raw.replace(/\D/g, '');
            if (!digits || /[^\d\s()+\-.]/.test(raw)) return PHONE_INVALID;
            var intl = raw.charAt(0) === '+' || digits.slice(0, 2) === '00';
            if (digits.slice(0, 2) === '00') digits = digits.slice(2);
            var national;
            if (digits.indexOf('380') === 0) national = digits.slice(3);
            else if ('380'.indexOf(digits) === 0) return PHONE_INVALID;
            else if (intl) return PHONE_FOREIGN;
            else if (digits.slice(0, 2) === '80' && digits.length === 11) national = digits.slice(2);
            else national = digits;
            if (national.charAt(0) === '0') national = national.slice(1);
            return national.length === 9 ? '' : PHONE_INVALID;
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

        show(0);
    }
}());
