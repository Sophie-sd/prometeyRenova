"""Telegram-bot money page: routes, sitemap, i18n, form."""
import json
import re
from html import unescape

from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from django.utils import translation

from apps.core.i18n_views import translate_path
from apps.core.models import FormSubmission
from apps.core.seo import META_OVERRIDES
from apps.core.sitemaps import StaticViewSitemap
from apps.core.telegram_bot_copy import faq_pairs
from apps.core.utils import get_site_contact_settings


class TelegramBotPageTests(TestCase):
    def test_reverse_uk_path(self):
        self.assertEqual(reverse('telegram_bot'), '/telegram-bot/')

    def test_get_uk_en_ru_200(self):
        for lang, path in (
            ('uk', '/telegram-bot/'),
            ('en', '/en/telegram-bot/'),
            ('ru', '/ru/telegram-bot/'),
        ):
            with self.subTest(lang=lang):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                html = response.content.decode()
                self.assertIn('plBotRoot', html)
                self.assertIn('tg-figma/tg-figma.css', html)
                self.assertNotIn('internet-shop-v2.js', html)
                self.assertNotIn('internet-shop-v2.css', html)
                self.assertNotIn('internet-shop-v2-anim.css', html)
                self.assertNotIn('corporate-website-v2-anim.css', html)
                self.assertNotIn('tz-generator-', html)
                self.assertNotIn('shop_hero', html)
                self.assertNotIn('id="tzRoot"', html)
                self.assertIn('application/ld+json', html)
                self.assertIn('FAQPage', html)
                self.assertIn('name="source_page"', html)
                self.assertIn('value="telegram-bot"', html)
                self.assertIn('data-form-type="telegram-bot"', html)
                self.assertIn('data-qa="lead-form"', html)
                self.assertNotIn('data-testid="lead-form"', html)
                self.assertIn('name="honeypot"', html)
                self.assertIn('pl-bot__honeypot', html)
                self.assertIn('id="pl-bot-form"', html)
                self.assertIn('tgf-demo', html)
                self.assertIn('tgf-demo__card', html)

    def test_section_order_and_cta_copy(self):
        html = self.client.get('/telegram-bot/').content.decode()
        main = html[html.index('<main'):html.index('</main>')]
        ids = (
            'tgf-who-title',
            'tgf-types-title',
            'tgf-incl-title',
            'tgf-ai-title',
            'tgf-int-title',
            'tgf-price-title',
            'tgf-flow-title',
            'tgf-vs-title',
            'tgf-combo-title',
            'pl-bot-faq',
            'pl-bot-form',
        )
        positions = [html.find(f'id="{item}"') for item in ids]
        self.assertTrue(all(pos > 0 for pos in positions), positions)
        self.assertEqual(positions, sorted(positions))
        self.assertNotIn('id="tgf-pkg-title"', html)
        self.assertNotIn('id="tgf-factors-title"', html)
        self.assertNotIn('id="pl-bot-int-title"', html)
        for gone in (
            'Пакети розробки',
            'MVP / Заявки',
            'Індивідуальний кошторис',
            'без публічного прайса',
            'Оферта',
            'Приклади',
            '/portfolio/',
        ):
            self.assertNotIn(gone, main, gone)
        self.assertNotIn('Надіслати бриф', html)
        self.assertNotRegex(
            html,
            r'<button\b[^>]*type="submit"[^>]*>\s*Отримати кошторис\s*</button>',
        )
        self.assertRegex(
            html,
            r'<a\b[^>]*href="#pl-bot-form"[^>]*class="tgf-btn tgf-btn--light"[^>]*>\s*Розрахувати вартість бота →\s*</a>',
        )
        self.assertRegex(
            html,
            r'<button\b[^>]*type="submit"[^>]*>\s*Отримати прорахунок\s*</button>',
        )
        self.assertEqual(html.count('<h1'), 1)
        self.assertIn('id="pl-bot-form-title"', html)
        self.assertIn('>Розробка Telegram-бота під ключ від 100 €</h1>', html)

    def test_meta_jsonld_faq_warranty_and_form(self):
        for lang, path in (
            ('uk', '/telegram-bot/'),
            ('ru', '/ru/telegram-bot/'),
            ('en', '/en/telegram-bot/'),
        ):
            with self.subTest(lang=lang):
                html = self.client.get(path).content.decode()
                main = html[html.index('<main'):html.index('</main>')]
                title, description = META_OVERRIDES[('telegram_bot', lang)]
                h1 = {
                    'uk': 'Розробка Telegram-бота під ключ від 100 €',
                    'ru': 'Разработка Telegram-бота под ключ от 100 €',
                    'en': 'Turnkey Telegram Bot Development from €100',
                }[lang]
                self.assertIn(f'<title>{title}</title>', html)
                self.assertIn(f'content="{description}"', html)
                self.assertEqual(html.count('<h1'), 1)
                self.assertIn(f'>{h1}</h1>', main)
                for bad in (
                    'пожиттєв', '1 рік', 'рік підтримки', '90 днів',
                    'пожизнен', 'год поддержки', '1 год', '90 дней',
                    'lifetime', '1 year', '90 days',
                ):
                    self.assertNotIn(bad, main.lower(), bad)

        html = self.client.get('/telegram-bot/').content.decode()
        self.assertIn('На всі наші сайти й продукти діє гарантія на код.', html)
        scripts = re.findall(
            r'<script type="application/ld\+json">(.*?)</script>',
            html,
            flags=re.S,
        )
        self.assertEqual(len(scripts), 4)
        blocks = [json.loads(raw) for raw in scripts]
        by_type = {}
        for block in blocks:
            kind = block['@type']
            if isinstance(kind, list):
                kind = '+'.join(kind)
            by_type[kind] = block
        self.assertIn('Organization+ProfessionalService', by_type)
        service = by_type['Service']
        self.assertEqual(service['offers']['price'], '100')
        self.assertEqual(service['offers']['priceCurrency'], 'EUR')
        self.assertNotIn('AggregateRating', html)
        self.assertNotIn('"Review"', html)
        faq = by_type['FAQPage']['mainEntity']
        self.assertEqual(len(faq), 11)
        self.assertIn('BreadcrumbList', by_type)
        with translation.override('uk'):
            pairs = faq_pairs()
        self.assertEqual(len(pairs), 11)
        self.assertEqual([item['name'] for item in faq], [item['q'] for item in pairs])
        self.assertEqual(
            [item['acceptedAnswer']['text'] for item in faq],
            [item['a'] for item in pairs],
        )
        main = unescape(html[html.index('<main'):html.index('</main>')])
        for item in pairs:
            self.assertIn(item['q'], main)
            self.assertIn(item['a'], main)
        self.assertIn('data-form-type="telegram-bot"', html)
        self.assertIn('name="honeypot"', html)
        self.assertIn('name="source_page"', html)
        self.assertIn('value="telegram-bot"', html)
        for field in ('name', 'phone', 'bot_task', 'integrations', 'details'):
            self.assertIn(f'name="{field}"', html)
        self.assertIn('ШІ-асистент', html)
        self.assertIn('>Інше<', html)
        self.assertNotIn('Ще не визначився', html)
        self.assertIn(f'href="{get_site_contact_settings().telegram_url}"', html)
        self.assertIn('class="tgf-hero__tg"', html)
        self.assertIn('https://t.me/', html)

    def test_hreflang_and_canonical_use_url_tag_pattern(self):
        html = self.client.get('/telegram-bot/').content.decode()
        self.assertIn('https://www.prometeylabs.com/telegram-bot/', html)
        self.assertIn('hreflang="uk"', html)
        self.assertIn('hreflang="en"', html)
        self.assertIn('hreflang="ru"', html)
        self.assertIn('hreflang="x-default"', html)
        self.assertNotIn('PageSpeed', html)
        self.assertNotIn('LCP 0.8', html)
        self.assertNotIn('0.8s', html)
        self.assertNotIn('lighthouse', html.lower())

    def test_existing_money_routes_still_200(self):
        for name in (
            'home',
            'internet_shop_v2',
            'corporate_website_v2',
            'calculator',
            'tz_generator',
            'portfolio',
            'blog:blog_list',
            'contacts',
        ):
            with self.subTest(name=name):
                response = self.client.get(reverse(name))
                self.assertIn(response.status_code, (200, 302))

    def test_footer_points_to_telegram_bot(self):
        html = self.client.get('/').content.decode()
        self.assertIn('href="/telegram-bot/"', html)


class TelegramBotSitemapTests(SimpleTestCase):
    def test_pages_include_telegram_and_shop(self):
        pages = StaticViewSitemap.PAGES
        self.assertIn('telegram_bot', pages)
        self.assertIn('internet_shop_v2', pages)
        # SEO 2026-11-03: no <priority>/<changefreq> in sitemap any more.

    def test_reverse_all_static_sitemap_names(self):
        for name in StaticViewSitemap.PAGES:
            with self.subTest(name=name):
                self.assertTrue(reverse(name))


class TelegramBotSitemapResponseTests(TestCase):
    def test_sitemap_xml_contains_bot_and_shop(self):
        response = self.client.get('/sitemap.xml')
        self.assertEqual(response.status_code, 200)
        text = response.content.decode()
        self.assertIn('/telegram-bot/', text)
        self.assertIn('/internet-shop-v2/', text)


class TelegramBotFormTests(TestCase):
    def setUp(self):
        self.submit_url = reverse('form_submit')

    def test_telegram_bot_form_saves_distinct_type(self):
        response = self.client.post(self.submit_url, {
            'form_type': 'telegram-bot',
            'name': 'Олена Бот',
            'phone': '+380631234567',
            'source_page': 'telegram-bot',
            'bot_task': 'Заявки та кваліфікація ліда',
            'details': 'Потрібен бот для запису',
        })
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertTrue(data['success'])
        submission = FormSubmission.objects.latest('id')
        self.assertEqual(submission.form_type, 'telegram-bot')
        self.assertIn('/telegram-bot/', submission.details)
        extra = submission.extra_data or {}
        self.assertEqual(extra.get('source_page'), 'telegram-bot')

    def test_telegram_bot_underscore_alias(self):
        response = self.client.post(self.submit_url, {
            'form_type': 'telegram_bot',
            'name': 'Олена Бот',
            'phone': '+380631234567',
        })
        self.assertEqual(response.status_code, 200)
        self.assertTrue(json.loads(response.content)['success'])
        self.assertEqual(FormSubmission.objects.latest('id').form_type, 'telegram-bot')

    def test_filled_honeypot_is_silent_success_without_save(self):
        before = FormSubmission.objects.count()
        response = self.client.post(self.submit_url, {
            'form_type': 'telegram-bot',
            'name': 'Олена Бот',
            'phone': '+380631234567',
            'source_page': 'telegram-bot',
            'honeypot': 'bot-filled',
        })
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertTrue(data['success'])
        self.assertEqual(FormSubmission.objects.count(), before)

    def test_unknown_form_type_does_not_500(self):
        response = self.client.post(self.submit_url, {
            'form_type': 'not-a-real-type',
            'name': 'Олена Бот',
            'phone': '+380631234567',
        })
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertFalse(data['success'])


@override_settings(ROOT_URLCONF='config.urls')
class TelegramBotI18nPathTests(SimpleTestCase):
    def test_translate_path_uk_to_en(self):
        self.assertEqual(translate_path('/telegram-bot/', 'en'), '/en/telegram-bot/')

    def test_translate_path_en_to_uk(self):
        self.assertEqual(translate_path('/en/telegram-bot/', 'uk'), '/telegram-bot/')

    def test_set_language_from_bot_page(self):
        response = self.client.post(
            reverse('set_language'),
            {'language': 'en', 'next': '/telegram-bot/'},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], '/en/telegram-bot/')
