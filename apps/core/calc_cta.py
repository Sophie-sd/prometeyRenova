"""SSOT: головна помаранчева кнопка-квіз «Розрахувати…» на рекламних посадкових.

Одна дія на першому екрані (ads_page_structure_skill rule 2–3), текст = дія з
оголошення + об'єкт (ads_page_copy_skill: «Дієслово + результат»), мікротекст =
що буде після натиску (кроки, час, результат). Тільки правда про квіз:
ніде не обіцяємо «ціну одразу» чи «без дзвінка» — телефон квіз просить у кінці.

target:
  * '#…'        — квіз на цій самій сторінці (shop-v2 #zayavka, corp-v2 #calculator);
  * 'calculator' — сторінка /calculator/ (та /ru/calculator/) з автостартом тесту.
"""

CALC_CTA = {
    'home': {
        'target': 'calculator',
        'uk': {
            'label': 'Розрахувати вартість сайту',
            'micro': '',
        },
        'ru': {
            'label': 'Рассчитать стоимость сайта',
            'micro': '',
        },
        'en': {
            'label': 'Calculate website cost',
            'micro': '',
        },
    },
    # ТЗ 27.10.2026: тест вбудовано на сторінку (#pl-rs-calc); sticky — і на десктопі,
    # без стрілки, з власною подією sticky_cta_click (не конверсія).
    'rozrobka': {
        'target': '#pl-rs-calc',
        'sticky_desktop': True,
        'sticky_arrow': False,
        'sticky_event': 'sticky_cta_click',
        'uk': {
            'label': 'Розрахувати вартість онлайн',
            'sticky': 'Розрахуйте вартість онлайн',
            'micro': '5 питань · 2 хвилини · безкоштовно, без зобов’язань',
        },
        'ru': {
            'label': 'Рассчитать стоимость онлайн',
            'sticky': 'Рассчитайте стоимость онлайн',
            'micro': '5 вопросов · 2 минуты · бесплатно, без обязательств',
        },
        'en': {
            'label': 'Calculate the cost online',
            'sticky': 'Calculate the cost online',
            'micro': '5 questions · 2 minutes · free, no obligation',
        },
    },
    # ТЗ 27.10.2026 (shop-v2) п. 4.2 / 4.16 / 4.17: тест перенесено на 3-тє місце (#zayavka);
    # sticky — і на десктопі, без стрілки, sticky_cta_click (як на /rozrobka-sajtiv/).
    'shop': {
        'target': '#zayavka',
        'sticky_desktop': True,
        'sticky_arrow': False,
        'sticky_event': 'sticky_cta_click',
        'uk': {
            'label': 'Розрахувати вартість магазину',
            'sticky': 'Розрахуйте вартість онлайн',
            'micro': '',
        },
        'ru': {
            'label': 'Рассчитать стоимость магазина',
            'sticky': 'Рассчитайте стоимость онлайн',
            'micro': '',
        },
        'en': {
            'label': 'Calculate the store cost',
            'sticky': 'Calculate the cost online',
            'micro': '',
        },
    },
    # ТЗ Софії 28.10.2026 п. 3.1: sticky і на десктопі, текст як на /rozrobka-sajtiv/;
    # ціль/data-calc-cta/data-calc-page без змін, подію (data-calc-event) не додаємо.
    'corp': {
        'target': '#calculator',
        'sticky_desktop': True,
        'sticky_arrow': False,
        'uk': {
            'label': 'Розрахувати вартість сайту',
            'sticky': 'Розрахуйте вартість онлайн',
            'micro': '',
        },
        'ru': {
            'label': 'Рассчитать стоимость сайта',
            'sticky': 'Рассчитайте стоимость онлайн',
            'micro': '',
        },
        'en': {
            'label': 'Calculate the website cost',
            'sticky': 'Calculate the cost online',
            'micro': '',
        },
    },
    # /reklama-internet-magazynu/: той самий sticky, що в ads. Label повторює
    # hero-кнопку сторінки в кожній мові.
    'shopping': {
        'target': '#kr-quiz',
        'sticky_desktop': True,
        'sticky_arrow': False,
        'sticky_event': 'sticky_cta_click',
        'uk': {
            'label': 'Отримати розрахунок реклами магазину',
            'sticky': 'Розрахуйте вартість онлайн',
            'micro': '',
        },
        'ru': {
            'label': 'Получить расчёт рекламы магазина',
            'sticky': 'Рассчитайте стоимость онлайн',
            'micro': '',
        },
        'en': {
            'label': 'Get a store ads cost estimate',
            'sticky': 'Calculate the cost online',
            'micro': '',
        },
    },
    # /seo-prosuvannia/: той самий sticky, що в ads. Hero-кнопка на сторінці
    # береться з label за мовою (uk, ru, en).
    'seo': {
        'target': '#kr-quiz',
        'sticky_desktop': True,
        'sticky_arrow': False,
        'sticky_event': 'sticky_cta_click',
        'uk': {
            'label': 'Отримати розрахунок SEO для вашого сайту',
            'sticky': 'Розрахуйте вартість онлайн',
            'micro': '',
        },
        'ru': {
            'label': 'Получить расчёт SEO для вашего сайта',
            'sticky': 'Рассчитайте стоимость онлайн',
            'micro': '',
        },
        'en': {
            'label': 'Get an SEO estimate for your website',
            'sticky': 'Calculate the cost online',
            'micro': '',
        },
    },
    # /kontekstna-reklama/: sticky як на shop — і на десктопі, без стрілки,
    # sticky_cta_click. Ціль — квіз на цій сторінці. Label повторює hero-кнопку.
    'ads': {
        'target': '#kr-quiz',
        'sticky_desktop': True,
        'sticky_arrow': False,
        'sticky_event': 'sticky_cta_click',
        'uk': {
            'label': 'Отримати розрахунок вартості Google Ads',
            'sticky': 'Розрахуйте вартість онлайн',
            'micro': '',
        },
        'ru': {
            'label': 'Получить расчёт стоимости Google Ads',
            'sticky': 'Рассчитайте стоимость онлайн',
            'micro': '',
        },
        'en': {
            'label': 'Get a Google Ads cost estimate',
            'sticky': 'Calculate the cost online',
            'micro': '',
        },
    },
}

CALC_START_QUERY = '?start=1'


def calc_cta_copy(page, lang):
    """Return {'label', 'sticky', 'micro', 'target', 'sticky_*'} for page × lang (uk fallback)."""
    entry = CALC_CTA[page]
    code = (lang or '').split('-')[0]
    if code not in entry:
        code = 'uk'
    data = dict(entry[code])
    data['target'] = entry['target']
    # sticky options (shared component): defaults = mobile-only bar with arrow, cta_calc_click
    data['sticky_desktop'] = entry.get('sticky_desktop', False)
    data['sticky_arrow'] = entry.get('sticky_arrow', True)
    data['sticky_event'] = entry.get('sticky_event', '')
    # коротший текст для мобільного sticky (кнопка ~290px поруч із FAB) — без «…»
    data.setdefault('sticky', data['label'])
    return data
