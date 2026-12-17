"""/reklama-internet-magazynu/ — посадкова реклами інтернет-магазину (uk, ru, en)."""
import re

from django.test import TestCase

HOST = 'www.prometeylabs.com'

PAGES = (
    ('/reklama-internet-magazynu/', 'Реклама інтернет-магазину в Google: Shopping і Performance Max'),
    ('/ru/reklama-internet-magazynu/', 'Реклама интернет-магазина в Google: Shopping и Performance Max'),
    ('/en/reklama-internet-magazynu/', 'Online Store Ads on Google: Shopping and Performance Max'),
)


class ReklamaInternetMagazynuPageTests(TestCase):
    def _html(self, url):
        resp = self.client.get(url, secure=True, HTTP_HOST=HOST)
        self.assertEqual(resp.status_code, 200, url)
        return resp.content.decode()

    def test_page_ok_in_all_languages_with_h1_and_quiz(self):
        for url, h1 in PAGES:
            with self.subTest(url=url):
                html = self._html(url)
                self.assertRegex(html, r'<h1[^>]*>\s*' + re.escape(h1) + r'\s*</h1>')
                self.assertIn('id="kr-quiz-form"', html)
                self.assertIn('name="source_page" value="reklama-internet-magazynu"', html)
                self.assertIn('data-kr-prefix=', html)
                self.assertEqual(len(re.findall(r'<script\b', html)), html.count('</script>'))

    def test_quiz_has_tz_questions_and_note(self):
        html = self._html('/reklama-internet-magazynu/')
        for text in ('На чому створено ваш магазин?', 'Сайт, створений у PrometeyLabs', 'Магазину ще немає',
                     'Скільки товарів у каталозі?', 'Що з Merchant Center?',
                     'Яку рекламу в Google ви вже запускали?', 'Не знаю, порадьте'):
            self.assertIn(text, html)
        self.assertNotIn('Що потрібно рекламувати?', html)
        self.assertEqual(html.count('data-step="'), 6)
        self.assertRegex(html, r'data-kr-site-note data-kr-note-name="q1" data-kr-note-values="none" hidden>Можемо також створити інтернет-магазин, готовий до Google Shopping\.')

    def test_tz_lead_blocks_in_order(self):
        html = self._html('/reklama-internet-magazynu/')
        ids = ['rim-fit-title', 'rim-lead-audit-title', 'rim-scope-title', 'rim-vs-title', 'rim-lead-callback-title',
               'rim-team-title', 'rim-steps-title', 'rim-messenger-title', 'rim-clear-title', 'rim-price-title',
               'rim-format-title', 'pl-rs-reviews-title', 'rim-lead-calc-title', 'rim-faq-title', 'rim-more-title']
        pos = [html.index(f'id="{i}"') for i in ids]
        self.assertEqual(pos, sorted(pos))
        self.assertIn('Безкоштовний аналіз ніші та конкурентів', html)
        self.assertIn('Отримати аналіз', html)
        self.assertIn('Замовте зворотний дзвінок', html)
        self.assertIn('Замовити дзвінок', html)
        self.assertIn('Зручніше в месенджері?', html)
        self.assertRegex(html, r'href="https://t\.me/prometeylabs"[^>]*>Написати в Telegram</a>')
        self.assertGreaterEqual(html.count('data-modal="call-request-modal"'), 2)

    def test_team_block_button_and_calc_subtitle(self):
        html = self._html('/reklama-internet-magazynu/')
        self.assertRegex(html, r'href="/internet-shop-v2/"><span>Створення інтернет-магазину</span>')
        self.assertIn('Відповісте на 5 питань за хвилину — надішлемо розрахунок і безкоштовно проконсультуємо', html)
        self.assertIn('5 питань · близько 1 хвилини', html)

    def test_approved_shop_content_kept(self):
        html = self._html('/reklama-internet-magazynu/')
        self.assertIn('Merchant Center, фід, кампанії, відстеження', html)
        self.assertIn('від 200 €', html)
        self.assertIn('від 150 €', html)
        self.assertNotIn('[HOLD]', html)

    def test_ru_en_have_no_ukrainian_in_new_blocks(self):
        for url, _h1 in PAGES[1:]:
            with self.subTest(url=url):
                html = self._html(url)
                part = html[html.index('id="rim-lead-audit-title"'):html.index('id="rim-scope-title"')]
                part += html[html.index('id="rim-lead-callback-title"'):html.index('id="rim-team-title"')]
                part += html[html.index('id="rim-messenger-title"'):html.index('id="rim-clear-title"')]
                part += html[html.index('id="kr-quiz-form"'):html.index('</form>')]
                text = re.sub(r'<[^>]+>', ' ', part)
                if '/en/' in url:
                    self.assertNotRegex(text, r'[А-Яа-яІіЇїЄєҐґ]')
                else:
                    self.assertNotRegex(text, r'[іїєґІЇЄҐ]')
