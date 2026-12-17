from django.http import JsonResponse
from django.shortcuts import redirect
from django.utils import timezone
from .mixins import (
    BasePageView,
    homepage_clients,
    portfolio_page_projects,
)
from .portfolio_categories import portfolio_filter_context
from .form_handlers import (
    validate_phone, phone_error_message, clip_lead_name, create_form_response, get_form_type_from_path,
    create_form_data, send_form_email, save_form_submission,
    send_test_result_email, ensure_form_language,
)
from .keycrm_service import sync_submission_to_keycrm
from .phone import normalize_phone
import logging
import threading
from django.utils.translation import gettext_lazy as _

logger = logging.getLogger(__name__)


def _dispatch_async(submission_id, form_data, email_sender=None):
    """
    У фоновому потоці: надсилає email і синхронізує заявку з KeyCRM.

    Робиться після того, як заявку вже збережено в БД. Це звільняє HTTP-відповідь
    від блокувань на SMTP (до 10 с) та KeyCRM API (до 15 с) — користувач бачить
    «Дякуємо» одразу, незалежно від продуктивності зовнішніх сервісів.
    """
    sender = email_sender or send_form_email

    def run():
        from django.db import close_old_connections

        close_old_connections()
        try:
            from apps.core.models import FormSubmission

            email_success, email_error = sender(form_data)
            if not email_success:
                logger.warning(
                    f"Email not sent for submission {submission_id}: {email_error}"
                )

            try:
                submission = FormSubmission.objects.get(id=submission_id)
            except FormSubmission.DoesNotExist:
                logger.error(f"Submission {submission_id} not found in async dispatch")
                return

            if email_success and not submission.email_sent:
                submission.email_sent = True
                submission.email_sent_at = timezone.now()
                submission.save(update_fields=['email_sent', 'email_sent_at'])

            sync_submission_to_keycrm(submission)
        except Exception as e:
            logger.error(f"Async dispatch error for submission {submission_id}: {e}")
        finally:
            close_old_connections()

    threading.Thread(target=run, daemon=True, name=f"submission-{submission_id}").start()


# ===== БАЗОВІ СТОРІНКИ =====

class HomeView(BasePageView):
    template_name = 'pages/home.html'
    page_title = _('PrometeyLabs - Розробка сайтів під ключ | Telegram боти | Реклама')
    meta_description = _('PrometeyLabs - професійна розробка сайтів під ключ, створення Telegram ботів, налаштування реклами Google Ads, навчання веб-розробки. Сучасні технології, конкурентні ціни.')
    og_title = _('PrometeyLabs - Розробка сайтів під ключ')

    def get_context_data(self, **kwargs):
        from django.utils import translation
        from .ads_context import home_hreflang_context
        context = super().get_context_data(**kwargs)
        context['home_clients'] = homepage_clients()
        context.update(home_hreflang_context())
        if translation.get_language() == 'ru':
            context['lang_suggest_uk_url'] = '/'
        context.update(rozrobka_proof_context())
        return context


class PortfolioView(BasePageView):
    template_name = 'pages/portfolio.html'
    page_title = _('Портфоліо | Створені нами сайти під ключ - PrometeyLabs')
    meta_description = _('Портфоліо PrometeyLabs - приклади створених сайтів під ключ, Telegram ботів, налаштованої реклами. Подивіться на наші роботи та оцініть якість.')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        projects = portfolio_page_projects()
        context['portfolio_projects'] = projects
        context.update(portfolio_filter_context(projects))
        return context


class CalculatorView(BasePageView):
    template_name = 'pages/calculator.html'
    page_title = _('Розрахувати вартість сайту | Калькулятор ціни - PrometeyLabs')
    meta_description = _('Розрахуйте вартість створення сайту онлайн. Сучасні технології знижують ціну розробки. Тест для точного розрахунку вартості проекту.')

class DeveloperView(BasePageView):
    """Landing курсів тимчасово прихований — заявки через developer-modal на інших сторінках."""

    def dispatch(self, request, *args, **kwargs):
        from django.urls import reverse
        url = reverse('home')
        qs = request.META.get('QUERY_STRING', '')
        # Preserve gclid/utm_* for Ads attribution.
        return redirect(f'{url}?{qs}' if qs else url)

class ContactsView(BasePageView):
    template_name = 'pages/contacts.html'
    page_title = _('Контакти | PrometeyLabs - Зв\'яжіться з нами')
    meta_description = _('Зв\'яжіться з командою PrometeyLabs для розробки сайтів, Telegram ботів, реклами чи навчання. Київ, Україна.')


class TelegramBotView(BasePageView):
    """Money-сторінка Telegram-бота: одна ціна «від 100 €», без пакетів."""

    template_name = 'pages/telegram-bot.html'
    page_title = _('Розробка Telegram-бота під ключ від 100 € | PrometeyLabs')
    meta_description = _(
        'Розробка чат-бота в Telegram під ключ від 100 €: заявки, онлайн-запис, CRM і оплата в чаті. '
        'Ціна й строк у договорі, код і токен ваші, гарантія на код.'
    )
    og_title = _('Розробка Telegram-бота під ключ від 100 € | PrometeyLabs')
    keywords = _(
        'розробка telegram бота під ключ, замовити telegram бота, telegram бот ціна, '
        'чат-бот telegram для бізнесу'
    )

    def get_context_data(self, **kwargs):
        from .telegram_bot_copy import faq_pairs, json_ld_blocks

        context = super().get_context_data(**kwargs)
        context['faq_items'] = faq_pairs()
        context['ads_json_ld'] = json_ld_blocks()
        return context

def rozrobka_proof_context():
    """rs_showcase and rs_review_bodies for the homepage, /rozrobka-sajtiv/ and /corporate-website-v2/."""
    from .rozrobka_portfolio import rozrobka_showcase
    from .rozrobka_reviews import rozrobka_review_bodies
    return {
        'rs_showcase': rozrobka_showcase(),
        'rs_review_bodies': rozrobka_review_bodies(),
    }


class RozrobkaSajtivView(BasePageView):
    """Ads-лендінг «розробка сайтів»: Soft € над фолдом на мобільному."""

    template_name = 'pages/rozrobka-sajtiv.html'
    page_title = _('Розробка сайтів під ключ в Україні | PrometeyLabs')
    meta_description = _(
        'Розробка сайтів будь-якої складності під ключ: лендінги від 150 €, '
        'корпоративні від 350 €, магазини від 650 €. Бюджет і строки у договорі, '
        'гарантія на код. Отримати консультацію.'
    )
    og_title = _('Розробка сайтів під ключ | PrometeyLabs')
    keywords = _(
        'розробка сайтів, сайт під ключ, лендінг, корпоративний сайт, '
        'інтернет-магазин, PrometeyLabs'
    )

    def get_context_data(self, **kwargs):
        from django.utils import translation
        from .ads_context import rs_ads_context
        from .rozrobka_portfolio import rozrobka_portfolio_cards
        context = super().get_context_data(**kwargs)
        context['rs_portfolio'] = rozrobka_portfolio_cards()
        context.update(rozrobka_proof_context())
        context.update(rs_ads_context())
        if translation.get_language() == 'ru':
            context['lang_suggest_uk_url'] = '/rozrobka-sajtiv/'
        return context


class OfferView(BasePageView):
    page_title = _('Публічний договір (оферта) про надання послуг | PrometeyLabs')
    meta_description = _('Публічний договір (оферта) про надання ІТ-послуг від PrometeyLabs. Офіційні умови надання послуг веб-розробки, мобільних застосунків та маркетингу.')

    def get_template_names(self):
        from django.utils import translation
        if translation.get_language() == 'ru':
            return ['pages/offer-ru.html']
        return ['pages/offer.html']

class PrivacyView(BasePageView):
    page_title = _('Політика конфіденційності | PrometeyLabs')
    meta_description = _('Політика конфіденційності PrometeyLabs. Дізнайтеся, як ми захищаємо ваші персональні дані відповідно до законодавства України та GDPR.')

    def get_template_names(self):
        from django.utils import translation
        if translation.get_language() == 'ru':
            return ['pages/privacy-ru.html']
        return ['pages/privacy.html']

class CookiesView(BasePageView):
    page_title = _('Політика використання файлів cookie | PrometeyLabs')
    meta_description = _('Політика використання файлів cookie від PrometeyLabs. Дізнайтеся, які файли cookie ми використовуємо та як керувати налаштуваннями.')

    def get_template_names(self):
        from django.utils import translation
        if translation.get_language() == 'ru':
            return ['pages/cookies-ru.html']
        return ['pages/cookies.html']

class RefundPolicyView(BasePageView):
    page_title = _('Політика повернення коштів | PrometeyLabs')
    meta_description = _('Політика повернення коштів від PrometeyLabs. Дізнайтеся про умови і порядок повернення коштів за наші послуги.')

    def get_template_names(self):
        from django.utils import translation
        if translation.get_language() == 'ru':
            return ['pages/refund-ru.html']
        return ['pages/refund.html']

class IntellectualPropertyView(BasePageView):
    page_title = _('Політика щодо інтелектуальної власності | PrometeyLabs')
    meta_description = _('Політика щодо інтелектуальної власності від PrometeyLabs. Дізнайтеся про права на контент та захист авторських прав.')

    def get_template_names(self):
        from django.utils import translation
        if translation.get_language() == 'ru':
            return ['pages/intellectual-property-ru.html']
        return ['pages/intellectual-property.html']

class MonobankChastView(BasePageView):
    page_title = 'Покупка частинами monobank | Universal Bank | PrometeyLabs'
    meta_description = 'Юридична інформація щодо послуги Покупка частинами від monobank | Universal Bank.'
    template_name = 'pages/monobank-chastynamy.html'


class InternetShopV2View(BasePageView):
    """Нова landing-сторінка інтернет-магазинів (v2) — старий /internet-shop/ 301-редіректить сюди."""
    page_title = _('Створення інтернет-магазину під ключ від 650€ | PrometeyLabs')
    meta_description = _(
        'Створення інтернет-магазину під ключ від 650 €: дизайн, код і інтеграції без плагінів і абонплати. '
        'Запуск за 3 тижні, гарантія на код. Магазин лишається вашим.'
    )
    og_title = _('Створення інтернет-магазину під ключ від 650€ | PrometeyLabs')

    def get_template_names(self):
        from django.utils import translation
        if translation.get_language() == 'ru':
            return ['pages/internet-shop-v2-ru.html']
        return ['pages/internet-shop-v2.html']

    def get_context_data(self, **kwargs):
        from .ads_context import shop_ads_context
        from .rozrobka_reviews import rozrobka_review_bodies
        context = super().get_context_data(**kwargs)
        context['home_clients'] = homepage_clients()
        context.update(shop_ads_context())
        context['hide_developer_modal'] = True
        context['hide_lang_suggest'] = True
        context['shop_videos'] = {
            'intro': {
                'id': 'o4OvYDAMeGE',
                'poster': 'images/internet-shop/video/shop-video-4.webp',
                'time': '00:47',
            },
            'packages': {
                'id': 'T3ldCTDRrrM',
                'poster': 'images/internet-shop/video/shop-video-5.webp',
                'time': '01:06',
            },
        }
        context['rs_review_bodies'] = rozrobka_review_bodies()
        return context


class CorporateWebsiteV2View(BasePageView):
    """Сторінка корпоративних сайтів та лендінгів. Старий /corporate-website/ редіректить сюди."""
    page_title = _('Корпоративні сайти та лендінги під ключ — ціна і строки | PrometeyLabs')
    meta_description = _(
        'Корпоративні сайти та лендінги під ключ: лендінг 150–300 € за 3–7 днів, сайт 350–500 € за 7–14 днів. Технічне SEO, швидке завантаження, гарантія на код.'
    )
    og_title = _('Корпоративні сайти, що домінують у пошуку — PrometeyLabs')
    template_name = 'pages/corporate-website-v2.html'

    def get_context_data(self, **kwargs):
        from django.utils import translation
        from .ads_context import corporate_ads_context
        context = super().get_context_data(**kwargs)
        context['home_clients'] = homepage_clients()
        context.update(corporate_ads_context())
        context.update(rozrobka_proof_context())
        if translation.get_language() == 'ru':
            context['lang_suggest_uk_url'] = '/corporate-website-v2/'
        return context


class KontekstnaReklamaView(BasePageView):
    """Посадкова Google Ads."""

    template_name = 'pages/kontekstna-reklama.html'

    def get_context_data(self, **kwargs):
        from .ads_context import kontekstna_ads_context
        from .rozrobka_reviews import rozrobka_review_bodies
        context = super().get_context_data(**kwargs)
        context['hide_lang_suggest'] = True
        context['rs_review_bodies'] = rozrobka_review_bodies()
        context.update(kontekstna_ads_context())
        return context


class ReklamaInternetMagazynuView(BasePageView):
    """Посадкова Google Shopping і Performance Max: uk, ru, en."""

    template_name = 'pages/reklama-internet-magazynu.html'

    def get_context_data(self, **kwargs):
        from .ads_context import shopping_ads_context
        from .rozrobka_reviews import rozrobka_review_bodies
        context = super().get_context_data(**kwargs)
        context['hide_lang_suggest'] = True
        context['rs_review_bodies'] = rozrobka_review_bodies()
        context.update(shopping_ads_context())
        return context


class SeoProsuvanniaView(BasePageView):
    """Посадкова SEO-просування: uk, ru і en індексуються. Ціни — apps/core/page_prices.py."""

    template_name = 'pages/seo-prosuvannia.html'

    def get_context_data(self, **kwargs):
        from .ads_context import seo_prosuvannia_ads_context
        from .rozrobka_reviews import rozrobka_review_bodies
        context = super().get_context_data(**kwargs)
        context['hide_lang_suggest'] = True
        context['rs_review_bodies'] = rozrobka_review_bodies()
        context.update(seo_prosuvannia_ads_context())
        return context


class ThankYouView(BasePageView):
    template_name = 'pages/thank_you.html'
    page_title = _('Дякуємо за вашу заявку | PrometeyLabs')
    meta_description = _('Ваша заявка успішно отримана. Ми з вами скоро зв\'яжемось.')


# ===== AJAX ОБРОБКА ФОРМ =====

def handle_form_submission(request):
    """Обробка AJAX форм"""
    ensure_form_language(request)
    if request.method != 'POST':
        return create_form_response(False, _('Метод не дозволений'))
    
    try:
        # Отримуємо тип форми з data-form-type або окремого поля
        form_type = request.POST.get('form_type') or get_form_type_from_path(request)
        if form_type in ('telegram-bot', 'telegram_bot') and request.POST.get('honeypot'):
            # Silent success — same as democorp/demolanding; do not save spam.
            return create_form_response(
                True,
                _('Дякуємо! Заявку на Telegram-бота отримано. Ми зв\'яжемося з вами найближчим часом.'),
                redirect='/thank-you/'
            )
        name = clip_lead_name(request.POST.get('name', ''))
        phone = request.POST.get('phone', '').strip()

        # Ім'я не блокує заявку. Обов'язковий лише валідний телефон.
        if not validate_phone(phone):
            return create_form_response(False, phone_error_message(phone))
        phone = normalize_phone(phone)  # E.164
        
        # Обробка різних типів форм
        handlers = {
            'site-request': handle_site_request,
            'site_request': handle_site_request,  # Альтернативна назва з підкреслюванням
            'developer': handle_developer_request,
            'consultation': handle_consultation_request,
            'contact': handle_contact_request,
            'call_request': handle_call_request,
            'footer-consultation': handle_footer_consultation,
            'telegram-bot': handle_telegram_bot_request,
            'telegram_bot': handle_telegram_bot_request,
        }
        
        handler = handlers.get(form_type)
        if handler:
            return handler(request, name, phone)
        else:
            return create_form_response(False, _('Невідомий тип форми: {form_type}').format(form_type=form_type))
            
    except Exception as e:
        logger.error(f"Form submission error: {e}")
        return create_form_response(False, _('Сталася помилка при обробці заявки. Спробуйте ще раз.'))

# Функції get_form_type_from_path та validate_phone перенесені в form_handlers.py

def handle_site_request(request, name, phone):
    """Обробка заявки на сайт"""
    email = request.POST.get('email', '').strip()
    details = request.POST.get('details', '').strip()
    source_page = request.POST.get('source_page', '').strip()
    website = (request.POST.get('website') or request.POST.get('site_url') or '').strip()[:300]
    if website:
        details = (details + '\n' if details else '') + 'Адреса сайту: ' + website

    extra = {}
    if source_page:
        extra['source_page'] = source_page
    if website:
        extra['website'] = website

    form_data = create_form_data(
        _('Заявка на розробку сайту'), name, phone, request,
        email=email,
        details=details,
        **extra,
    )

    submission_saved, submission_id, save_error = save_form_submission(
        'site-request', form_data, email_success=False
    )

    if not submission_saved:
        logger.error(f"Failed to save site-request submission: {save_error}")
        return create_form_response(False, _('Помилка при збереженні заявки. Спробуйте ще раз.'))

    _dispatch_async(submission_id, form_data)

    return create_form_response(
        True,
        _('Дякуємо! Ваша заявка отримана. Ми зв\'яжемося з вами найближчим часом.'),
        redirect='/thank-you/'
    )


def handle_telegram_bot_request(request, name, phone):
    """Заявка зі сторінки /telegram-bot/ — окремий тип для KeyCRM/адмінки."""
    email = request.POST.get('email', '').strip()
    bot_task = request.POST.get('bot_task', '').strip()
    integrations = request.POST.get('integrations', '').strip()
    message = (
        request.POST.get('details', '').strip()
        or request.POST.get('message', '').strip()
    )
    source_page = request.POST.get('source_page', '').strip() or 'telegram-bot'

    detail_parts = ['Джерело: /telegram-bot/', 'Тип: заявка на Telegram-бота']
    if bot_task:
        detail_parts.append(f'Задача бота: {bot_task}')
    if integrations:
        detail_parts.append(f'Інтеграції: {integrations}')
    if message:
        detail_parts.append(message)
    details = '\n'.join(detail_parts)

    form_data = create_form_data(
        _('Заявка на Telegram-бота'), name, phone, request,
        email=email,
        details=details,
        source_page=source_page,
    )

    submission_saved, submission_id, save_error = save_form_submission(
        'telegram-bot', form_data, email_success=False
    )

    if not submission_saved:
        logger.error(f"Failed to save telegram-bot submission: {save_error}")
        return create_form_response(False, _('Помилка при збереженні заявки. Спробуйте ще раз.'))

    _dispatch_async(submission_id, form_data)

    return create_form_response(
        True,
        _('Дякуємо! Заявку на Telegram-бота отримано. Ми зв\'яжемося з вами найближчим часом.'),
        redirect='/thank-you/'
    )


def handle_developer_request(request, name, phone):
    """Обробка заявки на курси"""
    email = request.POST.get('email', '').strip()
    course_type = request.POST.get('course_type', '').strip()
    experience = request.POST.get('experience', '').strip()
    
    form_data = create_form_data(
        _('Заявка на курси програмування'), name, phone, request,
        email=email,
        course_type=course_type,
        experience=experience
    )

    submission_saved, submission_id, save_error = save_form_submission(
        'developer', form_data, email_success=False
    )

    if not submission_saved:
        logger.error(f"Failed to save developer submission: {save_error}")
        return create_form_response(False, _('Помилка при збереженні заявки. Спробуйте ще раз.'))

    _dispatch_async(submission_id, form_data)

    return create_form_response(
        True,
        _('Дякуємо! Ваша заявка на курси отримана. Ми надішлемо детальну інформацію.'),
        redirect='/thank-you/'
    )

def handle_consultation_request(request, name, phone):
    """Обробка заявки на консультацію"""
    email = request.POST.get('email', '').strip()
    topic = request.POST.get('topic', '').strip()
    
    form_data = create_form_data(
        _('Заявка на консультацію'), name, phone, request,
        email=email,
        topic=topic
    )

    submission_saved, submission_id, save_error = save_form_submission(
        'consultation', form_data, email_success=False
    )

    if not submission_saved:
        logger.error(f"Failed to save consultation submission: {save_error}")
        return create_form_response(False, _('Помилка при збереженні заявки. Спробуйте ще раз.'))

    _dispatch_async(submission_id, form_data)

    return create_form_response(
        True,
        _('Дякуємо! Наш спеціаліст зв\'яжеться з вами протягом 15 хвилин.'),
        redirect='/thank-you/'
    )

def handle_contact_request(request, name, phone):
    """Обробка заявки зі сторінки контактів"""
    email = request.POST.get('email', '').strip()
    message = request.POST.get('message', '').strip()
    
    form_data = create_form_data(
        _('Заявка зі сторінки контактів'), name, phone, request,
        email=email,
        message=message
    )

    submission_saved, submission_id, save_error = save_form_submission(
        'contact', form_data, email_success=False
    )

    if not submission_saved:
        logger.error(f"Failed to save contact submission: {save_error}")
        return create_form_response(False, _('Помилка при збереженні заявки. Спробуйте ще раз.'))

    _dispatch_async(submission_id, form_data)

    return create_form_response(
        True,
        _('Дякуємо за ваше повідомлення! Ми зв\'яжемося з вами найближчим часом.'),
        redirect='/thank-you/'
    )



def handle_test_submission(request):
    """Обробка тесту для калькулятора"""
    ensure_form_language(request)
    if request.method != 'POST':
        return create_form_response(False, _('Метод не дозволений'))
    
    try:
        name = clip_lead_name(request.POST.get('name', ''))
        phone = request.POST.get('phone', '').strip()

        if not validate_phone(phone):
            return create_form_response(False, phone_error_message(phone))
        phone = normalize_phone(phone)  # E.164

        # Джерело для KeyCRM (вбудований тест на /rozrobka-sajtiv/ передає details)
        details = request.POST.get('details', '').strip()[:500]
        
        # Отримуємо відповіді на тест
        answers = {}
        # Питання 1, 3, 4 - radio (одне значення)
        for i in [1, 3, 4]:
            answer = request.POST.get(f'question_{i}')
            if answer:
                answers[f'question_{i}'] = answer
        
        # Питання 2, 5 - checkbox (масив значень)
        for i in [2, 5]:
            answers_list = request.POST.getlist(f'question_{i}')
            if answers_list:
                answers[f'question_{i}'] = answers_list
        
        # Перевіряємо, чи користувач поставив галочку "alt-services"
        alt_services_checked = request.POST.get('alt-services') == 'on'
        
        # Підготовка даних для email
        test_data = {
            'name': name,
            'phone': phone,
            'answers': answers,
            'alt_services_checked': alt_services_checked,
            'ip': request.META.get('REMOTE_ADDR', ''),
            'user_agent': request.META.get('HTTP_USER_AGENT', '')
        }
        
        # Підготовка даних для БД
        form_data = create_form_data(
            _('Результат тесту калькулятора'), name, phone, request,
            answers=answers,
            alt_services_checked=alt_services_checked
        )
        if details:
            form_data['details'] = details
        
        submission_saved, submission_id, save_error = save_form_submission(
            'test_result', form_data, email_success=False
        )

        if not submission_saved:
            logger.error(f"Failed to save test_result submission: {save_error}")
            return create_form_response(False, _('Помилка при обробці тесту'))

        _dispatch_async(
            submission_id,
            form_data,
            email_sender=lambda _fd, _captured=test_data: send_test_result_email(_captured),
        )

        success_message = _('Дякуємо! Ми зв\'яжемося з вами найближчим часом.')
        
        return create_form_response(
            True,
            success_message,
            redirect='/thank-you/',
            answers=answers,
            alt_services_checked=alt_services_checked
        )
        
    except Exception as e:
        logger.error(f"Test submission error: {e}")
        return create_form_response(False, _('Помилка при обробці тесту'))

def handle_call_request(request, name, phone):
    """Обробка заявки на дзвінок"""
    form_data = create_form_data(
        _('Замовлення дзвінка'), name, phone, request
    )

    submission_saved, submission_id, save_error = save_form_submission(
        'call-request', form_data, email_success=False
    )

    if not submission_saved:
        logger.error(f"Failed to save call-request submission: {save_error}")
        return create_form_response(False, _('Помилка при збереженні заявки. Спробуйте ще раз.'))

    _dispatch_async(submission_id, form_data)

    return create_form_response(
        True,
        _('Дякуємо! Наш менеджер зателефонує вам протягом 15 хвилин.'),
        redirect='/thank-you/'
    )

def handle_footer_consultation(request, name, phone):
    """Обробка заявки з footer форми консультації"""
    form_data = create_form_data(
        _('Заявка з footer - Консультація'), name, phone, request
    )

    submission_saved, submission_id, save_error = save_form_submission(
        'footer-consultation', form_data, email_success=False
    )

    if not submission_saved:
        logger.error(f"Failed to save footer-consultation submission: {save_error}")
        return create_form_response(False, _('Помилка при збереженні заявки. Спробуйте ще раз.'))

    _dispatch_async(submission_id, form_data)

    return create_form_response(
        True,
        _('Дякуємо! Ми зв\'яжемося з вами найближчим часом.'),
        redirect='/thank-you/'
    )

