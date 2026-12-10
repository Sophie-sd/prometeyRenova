"""Replace the website-price article (uk/ru/en) when the old 2024 text is still there.

Idempotent: a second run does not write and does not touch updated_at.
Historical models have no custom save(), so every column is set explicitly
and writes go through QuerySet.update().
"""
from datetime import datetime
from zoneinfo import ZoneInfo

from django.db import migrations

SLUG = 'skilky-koshtuye-zrobyty-sajt-v-ukrayini-realni-tsiny'
OLD_MARKER = 'Реальні ціни станом на кінець 2024'
# datePublished for a row this migration creates. Existing rows keep created_at.
PUBLISHED_AT = datetime(2025, 11, 5, 0, 0, tzinfo=ZoneInfo('Europe/Kyiv'))
READING_TIME = 4

UK_H1 = 'Скільки коштує зробити сайт в Україні у 2026: реальні ціни'
UK_META_TITLE = 'Скільки коштує зробити сайт в Україні у 2026: ціни в €'
UK_DESCRIPTION = (
    'Скільки коштує сайт в Україні у 2026: лендінг 150–300 €, корпоративний 350–500 €, '
    'магазин від 650 €. Що входить у ціну, приховані витрати й строки розробки.'
)
RU_H1 = 'Сколько стоит сделать сайт в Украине в 2026: реальные цены'
RU_META_TITLE = 'Сколько стоит сделать сайт в Украине в 2026: цены в €'
RU_DESCRIPTION = (
    'Сколько стоит сайт в Украине в 2026: лендинг 150–300 €, корпоративный 350–500 €, '
    'магазин от 650 €. Что входит в цену, скрытые расходы и сроки разработки.'
)
EN_H1 = 'How Much Does It Cost to Build a Website in Ukraine in 2026: Real Prices'
EN_META_TITLE = 'How Much Does a Website Cost in Ukraine in 2026: Prices in €'
EN_DESCRIPTION = (
    'How much a website costs in Ukraine in 2026: landing page €150–€300, corporate site €350–€500, '
    'online store from €650. What\'s included, hidden costs, timelines.'
)

HTML_UK = """<p><em>Автор: PrometeyLabs</em></p>

<p>Коротко: у PrometeyLabs лендінг коштує 150–300 €, корпоративний сайт — 350–500 €, інтернет-магазин — від 650 €, веб-додаток — 1 500–5 000 €. Ціну й строк фіксуємо в договорі. Нижче пояснюємо, з чого складається сума, що входить у ціну і за що доведеться платити окремо. Готові до розрахунку? <a href="/rozrobka-sajtiv/">Розробка сайтів під ключ</a> — там є квіз на 2 хвилини.</p>

<h2>Скільки коштує сайт: коротка відповідь</h2>

<table>
<thead>
<tr>
<th scope="col">Тип сайту</th>
<th scope="col">Ціна</th>
<th scope="col">Строк</th>
<th scope="col">Кому підходить</th>
</tr>
</thead>
<tbody>
<tr>
<td><a href="/corporate-website-v2/">Лендінг</a></td>
<td>150–300 €</td>
<td>3–7 днів</td>
<td>одна послуга або продукт, запуск реклами</td>
</tr>
<tr>
<td><a href="/corporate-website-v2/">Корпоративний сайт</a></td>
<td>350–500 €</td>
<td>7–14 днів</td>
<td>компанія з кількома послугами, портфоліо, блогом</td>
</tr>
<tr>
<td><a href="/internet-shop-v2/">Інтернет-магазин</a></td>
<td>від 650 €</td>
<td>14–21 день</td>
<td>онлайн-продажі з кошиком, оплатою й доставкою</td>
</tr>
<tr>
<td>Веб-додаток / SaaS</td>
<td>1 500–5 000 €</td>
<td>14–30 днів</td>
<td>сервіс із кабінетами, логікою, інтеграціями</td>
</tr>
</tbody>
</table>

<p>Ціни актуальні на грудень 2026. Оплата етапами, для магазинів і корпоративних сайтів можна частинами — до 15 платежів.</p>

<h2>Від чого залежить ціна сайту</h2>

<p>Ціну визначають п'ять речей:</p>

<ol>
<li><strong>Тип і кількість сторінок.</strong> Одна сторінка-лендінг чи сайт із розділами послуг, кейсами й блогом.</li>
<li><strong>Дизайн.</strong> Готова структура чи індивідуальний дизайн під ваш бренд.</li>
<li><strong>Функції.</strong> Форми, калькулятор, онлайн-запис, кабінет клієнта, каталог і кошик.</li>
<li><strong>Інтеграції.</strong> CRM, оплата (LiqPay, Mono), Нова Пошта, Telegram-сповіщення.</li>
<li><strong>Строк.</strong> Терміновий запуск планується окремо.</li>
</ol>

<p>Тому дві «прості» сторінки можуть коштувати по-різному: лендінг із формою — це одне, лендінг із калькулятором і передачею заявок у CRM — інше.</p>

<h2>Що збільшує вартість сайту</h2>

<p>Ціна з діапазону відповідає типовому проєкту свого виду. Вона зростає, коли до обсягу додається те, що виходить за його межі:</p>

<ul>
<li><strong>Онлайн-оплата й доставка.</strong> Для магазину це онлайн-оплата на сайті та інтеграція зі службами доставки.</li>
<li><strong>Великий каталог.</strong> Масовий імпорт товарів і допомога з наповненням каталогу — понад базовий магазин до 100 товарів.</li>
<li><strong>Особистий кабінет і ролі.</strong> Особистий кабінет, ролі користувачів та інтеграції з потрібними сервісами характерні для веб-додатків.</li>
<li><strong>CRM і сповіщення.</strong> Магазин із CRM і Telegram-сповіщеннями — від 1 500 €.</li>
<li><strong>Telegram-бот.</strong> Бот для заявок чи замовлень — окремий проєкт, від 100 € (<a href="/telegram-bot/">розробка Telegram-бота</a>).</li>
<li><strong>Терміновий запуск.</strong> Скорочені строки плануються окремо.</li>
</ul>

<p>Усе, що входить у проєкт, описується в технічному завданні, а ціну й строк ми фіксуємо в договорі.</p>

<h2>Що входить у ціну, а що ні</h2>

<p><strong>У кожен проєкт входить:</strong> індивідуальний дизайн, адаптивна версія, адмінпанель, базова SEO-підготовка, аналітика, домен і SSL, розгортання на сервері, навчання роботі з адмінкою та гарантія на код.</p>

<p><strong>Що саме входить залежно від типу сайту:</strong></p>

<ul>
<li><strong>Лендінг:</strong> розробка структури сайту під ваші цілі, індивідуальний дизайн, форма заявки, адміністративна панель для керування сайтом, адаптивна версія для всіх пристроїв, базова SEO-підготовка, підключення аналітики, підключення домену та SSL-сертифіката, розгортання на сервері, навчання роботі з адмінкою, гарантія на код.</li>
<li><strong>Корпоративний сайт:</strong> продумана карта сайту з погодженням структури, індивідуальний дизайн, форми заявок, адміністративна панель для керування сайтом, адаптивна версія для всіх пристроїв, базова SEO-підготовка, підключення аналітики, підключення домену та SSL-сертифіката, розгортання на сервері, навчання роботі з адмінкою, гарантія на код.</li>
<li><strong>Інтернет-магазин:</strong> продумана карта сайту, каталог з категоріями та розумною фільтрацією, картки товарів, кошик і оформлення замовлення, адміністративна панель з міні-CRM для обробки замовлень, юридичні сторінки, індивідуальний дизайн, адаптивна версія, базова SEO-підготовка, підключення аналітики, підключення домену та SSL-сертифіката, розгортання на сервері, навчання роботі з адмінкою, гарантія на код. Можемо реалізувати онлайн-оплату на сайті, інтеграцію зі службами доставки, масовий імпорт товарів і допомогу з наповненням каталогу.</li>
<li><strong>Веб-додаток / SaaS:</strong> аналіз задачі й технічне завдання, проєктування логіки та структури, індивідуальний дизайн інтерфейсу, розробка функціоналу за ТЗ, адміністративна панель, підключення аналітики, розгортання на сервері, навчання роботі з системою, гарантія на код. За потреби можемо реалізувати особистий кабінет, ролі користувачів та інтеграції з потрібними сервісами.</li>
</ul>

<p><strong>Не входить:</strong> реклама, тексти з нуля, наповнення сайту контентом і товарами, сторонні платні API та ліцензії, нові модулі після здачі. Їх рахуємо окремо, якщо вони вам потрібні.</p>

<h2>Скільки часу займає розробка сайту</h2>

<p>Лендінг — 3–7 днів, корпоративний сайт — 7–14 днів, інтернет-магазин — 14–21 день, веб-додаток — 14–30 днів. Найбільше строк залежить від того, як швидко погоджуються дизайн і тексти. Точний строк записуємо в договір.</p>

<h2>Додаткові витрати після запуску</h2>

<p>Щоб сайт працював, окремо оплачуються:</p>

<ul>
<li><strong>домен</strong> — щороку, у реєстратора;</li>
<li><strong>хостинг (сервер)</strong> — зазвичай приблизно 7–8 $ на місяць;</li>
<li><strong>платні сервіси</strong>, якщо підключені: SMS, сторонні API, токени ШІ;</li>
<li><strong>реклама</strong>: бюджет у Google Ads оплачується напряму Google, налаштування в нас — від 200 € (<a href="/kontekstna-reklama/">налаштування Google Ads</a>).</li>
</ul>

<p>Підключення домену та SSL і розгортання сайту на сервері входять у проєкт, а оплата самого домену й хостингу — окремо.</p>

<p>На всі наші сайти й продукти діє гарантія на код. Якщо після запуску виявиться помилка в коді або функція з ТЗ працює не так, як погоджено, ми безкоштовно її виправимо. Нові функції та зміни дизайну обговорюємо окремо.</p>

<h2>Конструктор чи розробка під ключ: що дешевше на дистанції</h2>

<p>Конструктор дешевший на старті й підходить для простої сторінки в межах шаблону. Але за нього платять щомісяця, поки сайт існує, а структура й адмінка в нього універсальні. Після розробки під ключ сайт і код — ваші, без щомісячної плати платформі. Якщо сайт має продавати роками, мати свою структуру, оплату чи інтеграції, розробка зазвичай вигідніша.</p>

<h2>На що звернути увагу в комерційній пропозиції</h2>

<p>Порівнювати студії лише за підсумковою сумою ненадійно: однакова ціна може означати різний обсяг роботи. Перед рішенням перевірте в пропозиції:</p>

<ul>
<li><strong>Обсяг.</strong> Чи розписано, що саме входить у ціну: дизайн, адаптивна версія, адмінпанель, базова SEO-підготовка, аналітика, домен і SSL, навчання роботі з адмінкою. Обсяг робіт має бути описаний у технічному завданні, а не лише «на словах».</li>
<li><strong>Ціна й строк.</strong> Чи вказані вони чітко та чи зафіксовані в договорі.</li>
<li><strong>Окремі витрати.</strong> Чи прямо сказано, що оплачується окремо: домен, хостинг, платні сервіси, реклама.</li>
<li><strong>Порядок оплати.</strong> Оплата етапами, а для магазинів і корпоративних сайтів — частинами до 15 платежів через «Покупку частинами monobank». Умови краще з'ясувати до підписання.</li>
<li><strong>Після запуску.</strong> Хто виправляє помилки й на яких умовах діє гарантія.</li>
</ul>

<p>Якщо щось із цього в пропозиції не названо, питайте про це до підписання договору.</p>

<h2>Як не переплатити: 6 питань до студії</h2>

<ol>
<li>Чи фіксуються ціна й строк у договорі?</li>
<li>Кому належать код і доступи після оплати?</li>
<li>Що саме входить у ціну, а що доплачується?</li>
<li>Чи є гарантія і на що вона поширюється?</li>
<li>Чи можна самому міняти тексти й фото без програміста?</li>
<li>Чи можна подивитися реальні роботи й відгуки?</li>
</ol>

<p>У нас відповіді такі: так; вам; список вище; гарантія на код; так; <a href="/portfolio/">портфоліо</a> і 60+ відгуків у Google з оцінкою 5,0.</p>

<h2>Як дізнатися точну ціну свого сайту</h2>

<p>Дайте відповідь на 5 питань у квізі — це 2 хвилини, безкоштовно й без зобов'язань. Ми назвемо вартість і строк, а потім зафіксуємо їх у договорі.</p>

<p><a class="article-cta" href="/rozrobka-sajtiv/#pl-rs-calc">Розрахувати вартість сайту →</a></p>

<h2>Часті питання</h2>

<h3>Скільки коштує найпростіший сайт?</h3>

<p>Лендінг (одна сторінка з формою заявки) — від 150 €, запуск за 3–7 днів.</p>

<h3>Скільки коштує інтернет-магазин?</h3>

<p>Базовий магазин до 100 товарів з оплатою LiqPay і Mono та Новою Поштою — від 650 €. Магазин із CRM і Telegram-сповіщеннями — від 1 500 €. Детальніше: <a href="/internet-shop-v2/">створення інтернет-магазину</a>.</p>

<h3>Чи можна оплатити частинами?</h3>

<p>Так. Оплата етапами за договором, для магазинів і корпоративних сайтів — частинами до 15 платежів через «Покупку частинами monobank».</p>

<h3>Чи будуть щомісячні платежі студії?</h3>

<p>Обов'язкової щомісячної плати немає. Окремо оплачуються лише домен, хостинг і сервіси, які ви самі обираєте.</p>
"""
HTML_RU = """<p><em>Автор: PrometeyLabs</em></p>

<p>Коротко: в PrometeyLabs лендинг стоит 150–300 €, корпоративный сайт — 350–500 €, интернет-магазин — от 650 €, веб-приложение — 1 500–5 000 €. Цену и срок фиксируем в договоре. Ниже объясняем, из чего складывается сумма, что входит в цену и за что придётся платить отдельно. Готовы к расчёту? <a href="/ru/rozrobka-sajtiv/">Разработка сайтов под ключ</a> — там есть квиз на 2 минуты.</p>

<h2>Сколько стоит сайт: короткий ответ</h2>

<table>
<thead>
<tr>
<th scope="col">Тип сайта</th>
<th scope="col">Цена</th>
<th scope="col">Срок</th>
<th scope="col">Для кого подходит</th>
</tr>
</thead>
<tbody>
<tr>
<td><a href="/ru/corporate-website-v2/">Лендинг</a></td>
<td>150–300 €</td>
<td>3–7 дней</td>
<td>одна услуга или продукт, запуск рекламы</td>
</tr>
<tr>
<td><a href="/ru/corporate-website-v2/">Корпоративный сайт</a></td>
<td>350–500 €</td>
<td>7–14 дней</td>
<td>компания с несколькими услугами, портфолио, блогом</td>
</tr>
<tr>
<td><a href="/ru/internet-shop-v2/">Интернет-магазин</a></td>
<td>от 650 €</td>
<td>14–21 день</td>
<td>онлайн-продажи с корзиной, оплатой и доставкой</td>
</tr>
<tr>
<td>Веб-приложение / SaaS</td>
<td>1 500–5 000 €</td>
<td>14–30 дней</td>
<td>сервис с кабинетами, логикой, интеграциями</td>
</tr>
</tbody>
</table>

<p>Цены актуальны на декабрь 2026. Оплата этапами, для магазинов и корпоративных сайтов можно частями — до 15 платежей.</p>

<h2>От чего зависит цена сайта</h2>

<p>Цену определяют пять вещей:</p>

<ol>
<li><strong>Тип и количество страниц.</strong> Одностраничный лендинг или сайт с разделами услуг, кейсами и блогом.</li>
<li><strong>Дизайн.</strong> Готовая структура или индивидуальный дизайн под ваш бренд.</li>
<li><strong>Функции.</strong> Формы, калькулятор, онлайн-запись, кабинет клиента, каталог и корзина.</li>
<li><strong>Интеграции.</strong> CRM, оплата (LiqPay, Mono), Новая почта, Telegram-уведомления.</li>
<li><strong>Срок.</strong> Срочный запуск планируется отдельно.</li>
</ol>

<p>Поэтому две «простые» страницы могут стоить по-разному: лендинг с формой — это одно, лендинг с калькулятором и передачей заявок в CRM — другое.</p>

<h2>Что увеличивает стоимость сайта</h2>

<p>Цена из диапазона соответствует типовому проекту своего вида. Она растёт, когда к объёму добавляется то, что выходит за его рамки:</p>

<ul>
<li><strong>Онлайн-оплата и доставка.</strong> Для магазина это онлайн-оплата на сайте и интеграция со службами доставки.</li>
<li><strong>Большой каталог.</strong> Массовый импорт товаров и помощь с наполнением каталога — сверх базового магазина до 100 товаров.</li>
<li><strong>Личный кабинет и роли.</strong> Личный кабинет, роли пользователей и интеграции с нужными сервисами характерны для веб-приложений.</li>
<li><strong>CRM и уведомления.</strong> Магазин с CRM и Telegram-уведомлениями — от 1 500 €.</li>
<li><strong>Telegram-бот.</strong> Бот для заявок или заказов — отдельный проект, от 100 € (<a href="/ru/telegram-bot/">разработка Telegram-бота</a>).</li>
<li><strong>Срочный запуск.</strong> Сокращённые сроки планируются отдельно.</li>
</ul>

<p>Всё, что входит в проект, описывается в техническом задании, а цену и срок мы фиксируем в договоре.</p>

<h2>Что входит в цену, а что нет</h2>

<p><strong>В каждый проект входит:</strong> индивидуальный дизайн, адаптивная версия, админпанель, базовая SEO-подготовка, аналитика, домен и SSL, развёртывание на сервере, обучение работе с админкой и гарантия на код.</p>

<p><strong>Что именно входит в зависимости от типа сайта:</strong></p>

<ul>
<li><strong>Лендинг:</strong> разработка структуры сайта под ваши цели, индивидуальный дизайн, форма заявки, административная панель для управления сайтом, адаптивная версия для всех устройств, базовая SEO-подготовка, подключение аналитики, подключение домена и SSL-сертификата, развёртывание на сервере, обучение работе с админкой, гарантия на код.</li>
<li><strong>Корпоративный сайт:</strong> продуманная карта сайта с согласованием структуры, индивидуальный дизайн, формы заявок, административная панель для управления сайтом, адаптивная версия для всех устройств, базовая SEO-подготовка, подключение аналитики, подключение домена и SSL-сертификата, развёртывание на сервере, обучение работе с админкой, гарантия на код.</li>
<li><strong>Интернет-магазин:</strong> продуманная карта сайта, каталог с категориями и умной фильтрацией, карточки товаров, корзина и оформление заказа, административная панель с мини-CRM для обработки заказов, юридические страницы, индивидуальный дизайн, адаптивная версия, базовая SEO-подготовка, подключение аналитики, подключение домена и SSL-сертификата, развёртывание на сервере, обучение работе с админкой, гарантия на код. Можем реализовать онлайн-оплату на сайте, интеграцию со службами доставки, массовый импорт товаров и помощь с наполнением каталога.</li>
<li><strong>Веб-приложение / SaaS:</strong> анализ задачи и техническое задание, проектирование логики и структуры, индивидуальный дизайн интерфейса, разработка функционала по ТЗ, административная панель, подключение аналитики, развёртывание на сервере, обучение работе с системой, гарантия на код. При необходимости можем реализовать личный кабинет, роли пользователей и интеграции с нужными сервисами.</li>
</ul>

<p><strong>Не входит:</strong> реклама, тексты с нуля, наполнение сайта контентом и товарами, сторонние платные API и лицензии, новые модули после сдачи. Их считаем отдельно, если они вам нужны.</p>

<h2>Сколько времени занимает разработка сайта</h2>

<p>Лендинг — 3–7 дней, корпоративный сайт — 7–14 дней, интернет-магазин — 14–21 день, веб-приложение — 14–30 дней. Больше всего срок зависит от того, как быстро согласуются дизайн и тексты. Точный срок записываем в договор.</p>

<h2>Дополнительные расходы после запуска</h2>

<p>Чтобы сайт работал, отдельно оплачиваются:</p>

<ul>
<li><strong>домен</strong> — ежегодно, у регистратора;</li>
<li><strong>хостинг (сервер)</strong> — обычно примерно 7–8 $ в месяц;</li>
<li><strong>платные сервисы</strong>, если подключены: SMS, сторонние API, токены ИИ;</li>
<li><strong>реклама</strong>: бюджет в Google Ads оплачивается напрямую Google, настройка у нас — от 200 € (<a href="/ru/kontekstna-reklama/">настройка Google Ads</a>).</li>
</ul>

<p>Подключение домена и SSL и развёртывание сайта на сервере входят в проект, а оплата самого домена и хостинга — отдельно.</p>

<p>На все наши сайты и продукты действует гарантия на код. Если после запуска обнаружится ошибка в коде или функция из ТЗ работает не так, как согласовано, мы бесплатно её исправим. Новые функции и изменения дизайна обсуждаем отдельно.</p>

<h2>Конструктор или разработка под ключ: что дешевле на дистанции</h2>

<p>Конструктор дешевле на старте и подходит для простой страницы в рамках шаблона. Но за него платят каждый месяц, пока сайт существует, а структура и админка у него универсальные. После разработки под ключ сайт и код — ваши, без ежемесячной платы платформе. Если сайт должен продавать годами, иметь свою структуру, оплату или интеграции, разработка обычно выгоднее.</p>

<h2>На что обратить внимание в коммерческом предложении</h2>

<p>Сравнивать студии только по итоговой сумме ненадёжно: одинаковая цена может означать разный объём работы. Перед решением проверьте в предложении:</p>

<ul>
<li><strong>Объём.</strong> Расписано ли, что именно входит в цену: дизайн, адаптивная версия, админпанель, базовая SEO-подготовка, аналитика, домен и SSL, обучение работе с админкой. Объём работ должен быть описан в техническом задании, а не только «на словах».</li>
<li><strong>Цена и срок.</strong> Указаны ли они чётко и зафиксированы ли в договоре.</li>
<li><strong>Отдельные расходы.</strong> Прямо ли сказано, что оплачивается отдельно: домен, хостинг, платные сервисы, реклама.</li>
<li><strong>Порядок оплаты.</strong> Оплата этапами, а для магазинов и корпоративных сайтов — частями до 15 платежей через «Покупку частями monobank». Условия лучше выяснить до подписания.</li>
<li><strong>После запуска.</strong> Кто исправляет ошибки и на каких условиях действует гарантия.</li>
</ul>

<p>Если что-то из этого в предложении не названо, спрашивайте об этом до подписания договора.</p>

<h2>Как не переплатить: 6 вопросов к студии</h2>

<ol>
<li>Фиксируются ли цена и срок в договоре?</li>
<li>Кому принадлежат код и доступы после оплаты?</li>
<li>Что именно входит в цену, а что оплачивается отдельно?</li>
<li>Есть ли гарантия и на что она распространяется?</li>
<li>Можно ли самому менять тексты и фото без программиста?</li>
<li>Можно ли посмотреть реальные работы и отзывы?</li>
</ol>

<p>У нас ответы такие: да; вам; список выше; гарантия на код; да; <a href="/ru/portfolio/">портфолио</a> и 60+ отзывов в Google с оценкой 5,0.</p>

<h2>Как узнать точную цену своего сайта</h2>

<p>Ответьте на 5 вопросов в квизе — это 2 минуты, бесплатно и без обязательств. Мы назовём стоимость и срок, а потом зафиксируем их в договоре.</p>

<p><a class="article-cta" href="/ru/rozrobka-sajtiv/#pl-rs-calc">Рассчитать стоимость сайта →</a></p>

<h2>Частые вопросы</h2>

<h3>Сколько стоит самый простой сайт?</h3>

<p>Лендинг (одна страница с формой заявки) — от 150 €, запуск за 3–7 дней.</p>

<h3>Сколько стоит интернет-магазин?</h3>

<p>Базовый магазин до 100 товаров с оплатой LiqPay и Mono и Новой почтой — от 650 €. Магазин с CRM и Telegram-уведомлениями — от 1 500 €. Подробнее: <a href="/ru/internet-shop-v2/">создание интернет-магазина</a>.</p>

<h3>Можно ли оплатить частями?</h3>

<p>Да. Оплата этапами по договору, для магазинов и корпоративных сайтов — частями до 15 платежей через «Покупку частями monobank».</p>

<h3>Будут ли ежемесячные платежи студии?</h3>

<p>Обязательной ежемесячной платы нет. Отдельно оплачиваются только домен, хостинг и сервисы, которые вы выбираете сами.</p>
"""
HTML_EN = """<p><em>Author: PrometeyLabs</em></p>

<p>In short: at PrometeyLabs a landing page costs €150–€300, a corporate website €350–€500, an online store starts from €650, and a web app costs €1,500–€5,000. We fix the price and timeline in the contract. Below we explain what the total is made of, what is included in the price and what you pay for separately. Ready to calculate? <a href="/en/rozrobka-sajtiv/">Turnkey website development</a> — there is a 2-minute quiz.</p>

<h2>How much does a website cost: the short answer</h2>

<table>
<thead>
<tr>
<th scope="col">Website type</th>
<th scope="col">Price</th>
<th scope="col">Timeline</th>
<th scope="col">Best for</th>
</tr>
</thead>
<tbody>
<tr>
<td><a href="/en/corporate-website-v2/">Landing page</a></td>
<td>€150–€300</td>
<td>3–7 days</td>
<td>one service or product, running ads</td>
</tr>
<tr>
<td><a href="/en/corporate-website-v2/">Corporate website</a></td>
<td>€350–€500</td>
<td>7–14 days</td>
<td>a company with several services, a portfolio, a blog</td>
</tr>
<tr>
<td><a href="/en/internet-shop-v2/">Online store</a></td>
<td>from €650</td>
<td>14–21 days</td>
<td>online sales with a cart, payment and delivery</td>
</tr>
<tr>
<td>Web app / SaaS</td>
<td>€1,500–€5,000</td>
<td>14–30 days</td>
<td>a service with user accounts, logic, integrations</td>
</tr>
</tbody>
</table>

<p>Prices are current as of December 2026. Payment is made in stages; for online stores and corporate websites you can also pay in instalments — up to 15 payments.</p>

<h2>What the price of a website depends on</h2>

<p>Five things determine the price:</p>

<ol>
<li><strong>Type and number of pages.</strong> A one-page landing or a site with service sections, case studies and a blog.</li>
<li><strong>Design.</strong> A ready-made structure or a custom design for your brand.</li>
<li><strong>Features.</strong> Forms, a calculator, online booking, a customer account, a catalog and a cart.</li>
<li><strong>Integrations.</strong> CRM, payments (LiqPay, Mono), Nova Poshta, Telegram notifications.</li>
<li><strong>Timeline.</strong> An urgent launch is planned separately.</li>
</ol>

<p>That is why two "simple" pages can cost differently: a landing page with a form is one thing, a landing page with a calculator that sends leads to a CRM is another.</p>

<h2>What increases the cost of a website</h2>

<p>The price from the range fits a typical project of its kind. It grows when something beyond that scope is added:</p>

<ul>
<li><strong>Online payment and delivery.</strong> For a store, this means online payment on the site and integration with delivery services.</li>
<li><strong>A large catalog.</strong> Bulk product import and help with filling the catalog — beyond the basic store of up to 100 products.</li>
<li><strong>User accounts and roles.</strong> User accounts, user roles and integrations with the services you need are typical for web apps.</li>
<li><strong>CRM and notifications.</strong> A store with CRM and Telegram notifications starts from €1,500.</li>
<li><strong>Telegram bot.</strong> A bot for leads or orders is a separate project, from €100 (<a href="/en/telegram-bot/">Telegram bot development</a>).</li>
<li><strong>Urgent launch.</strong> Shorter timelines are planned separately.</li>
</ul>

<p>Everything included in the project is described in the technical specification, and we fix the price and timeline in the contract.</p>

<h2>What is included in the price and what is not</h2>

<p><strong>Every project includes:</strong> custom design, responsive version, admin panel, basic SEO setup, analytics, domain and SSL, server deployment, admin panel training and code warranty.</p>

<p><strong>What exactly is included, by website type:</strong></p>

<ul>
<li><strong>Landing page:</strong> site structure built around your goals, custom design, lead form, admin panel to manage the site, responsive version for all devices, basic SEO setup, analytics setup, domain and SSL certificate connection, server deployment, admin panel training, code warranty.</li>
<li><strong>Corporate website:</strong> well-planned sitemap with structure approval, custom design, lead forms, admin panel to manage the site, responsive version for all devices, basic SEO setup, analytics setup, domain and SSL certificate connection, server deployment, admin panel training, code warranty.</li>
<li><strong>Online store:</strong> well-planned sitemap, catalog with categories and smart filtering, product pages, cart and checkout, admin panel with a mini-CRM for order processing, legal pages, custom design, responsive version, basic SEO setup, analytics setup, domain and SSL certificate connection, server deployment, admin panel training, code warranty. We can also implement online payment, delivery service integration, bulk product import and help with filling the catalog.</li>
<li><strong>Web app / SaaS:</strong> task analysis and specification, logic and structure design, custom interface design, functionality development per specification, admin panel, analytics setup, server deployment, system training, code warranty. If needed, we can implement user accounts, user roles and integrations with the services you need.</li>
</ul>

<p><strong>Not included:</strong> advertising, copywriting from scratch, filling the site with content and products, third-party paid APIs and licenses, new modules after delivery. We price them separately if you need them.</p>

<h2>How long website development takes</h2>

<p>A landing page takes 3–7 days, a corporate website 7–14 days, an online store 14–21 days, and a web app 14–30 days. The timeline depends most on how quickly the design and texts are approved. We write the exact timeline into the contract.</p>

<h2>Additional costs after launch</h2>

<p>To keep the site running, you pay separately for:</p>

<ul>
<li><strong>the domain</strong> — every year, to the registrar;</li>
<li><strong>hosting (server)</strong> — usually about $7–8 per month;</li>
<li><strong>paid services</strong>, if connected: SMS, third-party APIs, AI tokens;</li>
<li><strong>advertising</strong>: the Google Ads budget is paid directly to Google, and our setup starts from €200 (<a href="/en/kontekstna-reklama/">Google Ads setup</a>).</li>
</ul>

<p>Connecting the domain and SSL and deploying the site to the server are part of the project, while paying for the domain itself and for hosting is separate.</p>

<p>All our websites and products come with a code warranty. If a code error turns up after launch or a feature from the brief does not work as agreed, we fix it free of charge. New features and design changes are discussed separately.</p>

<h2>Website builder or turnkey development: which is cheaper in the long run</h2>

<p>A website builder is cheaper at the start and suits a simple page within a template. But you pay for it every month for as long as the site exists, and its structure and admin panel are generic. After turnkey development, the site and the code are yours, with no monthly fee to a platform. If the site has to sell for years and needs its own structure, payments or integrations, custom development usually pays off.</p>

<h2>What to look for in a commercial proposal</h2>

<p>Comparing studios by the final amount alone is unreliable: the same price can mean a different scope of work. Before you decide, check the proposal for:</p>

<ul>
<li><strong>Scope.</strong> Whether it spells out what exactly is included in the price: design, responsive version, admin panel, basic SEO setup, analytics, domain and SSL, admin panel training. The scope should be described in the technical specification, not just "verbally".</li>
<li><strong>Price and timeline.</strong> Whether they are stated clearly and fixed in the contract.</li>
<li><strong>Separate costs.</strong> Whether it says outright what is paid separately: the domain, hosting, paid services, advertising.</li>
<li><strong>Payment terms.</strong> Payment in stages, and for online stores and corporate websites — in instalments of up to 15 payments via monobank Pay in Parts. It is better to clarify the terms before signing.</li>
<li><strong>After launch.</strong> Who fixes errors and under what conditions the warranty applies.</li>
</ul>

<p>If any of this is not named in the proposal, ask about it before signing the contract.</p>

<h2>How not to overpay: 6 questions to ask a studio</h2>

<ol>
<li>Are the price and timeline fixed in the contract?</li>
<li>Who owns the code and the access credentials after payment?</li>
<li>What exactly is included in the price, and what costs extra?</li>
<li>Is there a warranty, and what does it cover?</li>
<li>Can you change texts and photos yourself without a programmer?</li>
<li>Can you see real work and reviews?</li>
</ol>

<p>Our answers are: yes; you do; the list above; code warranty; yes; the <a href="/en/portfolio/">portfolio</a> and 60+ Google reviews with a 5.0 rating.</p>

<h2>How to find out the exact price of your website</h2>

<p>Answer 5 questions in the quiz — it takes 2 minutes, is free and carries no obligation. We will name the cost and timeline, and then fix them in the contract.</p>

<p><a class="article-cta" href="/en/rozrobka-sajtiv/#pl-rs-calc">Calculate website cost →</a></p>

<h2>Frequently asked questions</h2>

<h3>How much does the simplest website cost?</h3>

<p>A landing page (a single page with a lead form) starts from €150, with launch in 3–7 days.</p>

<h3>How much does an online store cost?</h3>

<p>A basic store of up to 100 products with LiqPay and Mono payments and Nova Poshta starts from €650. A store with CRM and Telegram notifications starts from €1,500. Read more: <a href="/en/internet-shop-v2/">online store development</a>.</p>

<h3>Can I pay in instalments?</h3>

<p>Yes. Payment is made in stages under the contract, and for online stores and corporate websites — in instalments of up to 15 payments via monobank Pay in Parts.</p>

<h3>Will there be monthly payments to the studio?</h3>

<p>There is no mandatory monthly fee. You pay separately only for the domain, hosting and the services you choose yourself.</p>
"""

# CharField limits. Text fields (content) are not length-capped at the database.
_LIMITS = {
    'title': 200,
    'title_ru': 200,
    'title_en': 200,
    'excerpt': 300,
    'excerpt_ru': 300,
    'excerpt_en': 300,
    'keywords': 255,
    'keywords_ru': 255,
    'keywords_en': 255,
    'meta_title': 60,
    'meta_title_ru': 60,
    'meta_title_en': 60,
    'og_title': 60,
    'seo_title': 70,
    'meta_description': 160,
    'meta_description_ru': 160,
    'meta_description_en': 160,
    'og_description': 160,
    'seo_description': 160,
}

UK_FIELDS = {
    'title': UK_H1,
    'excerpt': UK_DESCRIPTION,
    'content': HTML_UK,
    'meta_title': UK_META_TITLE,
    'og_title': UK_META_TITLE,
    'seo_title': UK_META_TITLE,
    'meta_description': UK_DESCRIPTION,
    'og_description': UK_DESCRIPTION,
    'seo_description': UK_DESCRIPTION,
    'keywords': '',
}
RU_FIELDS = {
    'title_ru': RU_H1,
    'excerpt_ru': RU_DESCRIPTION,
    'content_ru': HTML_RU,
    'keywords_ru': '',
}
EN_FIELDS = {
    'title_en': EN_H1,
    'excerpt_en': EN_DESCRIPTION,
    'content_en': HTML_EN,
    'keywords_en': '',
}
META_FIELDS = {
    'meta_title_ru': RU_META_TITLE,
    'meta_description_ru': RU_DESCRIPTION,
    'meta_title_en': EN_META_TITLE,
    'meta_description_en': EN_DESCRIPTION,
}


def _fit(name, value):
    limit = _LIMITS.get(name)
    if limit is not None and len(value) > limit:
        print(f'blog.0006: {name} is {len(value)} characters (limit {limit}); left unchanged')
        return None
    return value


def _take(mapping):
    kept = {}
    for name, value in mapping.items():
        fitted = _fit(name, value)
        if fitted is not None:
            kept[name] = fitted
    return kept


def _apply(apps):
    BlogPost = apps.get_model('blog', 'BlogPost')
    post = BlogPost.objects.filter(slug=SLUG).first()
    if post is None:
        created = {
            'slug': SLUG,
            'is_published': True,
            'category': 'web-development',
            'reading_time': READING_TIME,
        }
        created.update(_take(UK_FIELDS))
        created.update(_take(RU_FIELDS))
        created.update(_take(EN_FIELDS))
        created.update(_take(META_FIELDS))
        post = BlogPost.objects.create(**created)
        # auto_now_add stamps "now"; the brief wants 2025-11-05 00:00 Europe/Kyiv.
        BlogPost.objects.filter(pk=post.pk).update(created_at=PUBLISHED_AT)
        post = BlogPost.objects.get(pk=post.pk)

    fields = {}
    content = post.content or ''
    if content == HTML_UK:
        pass
    elif OLD_MARKER in content:
        fields.update(_take(UK_FIELDS))
    else:
        print(
            f'blog.0006: uk content of {SLUG} left unchanged '
            '(no 2024 price marker and text is not the new article)'
        )

    content_ru = post.content_ru or ''
    if content_ru == HTML_RU:
        pass
    elif (not content_ru.strip()) or (OLD_MARKER in content_ru):
        fields.update(_take(RU_FIELDS))
    else:
        print(f'blog.0006: ru content of {SLUG} left unchanged')

    content_en = post.content_en or ''
    if content_en == HTML_EN:
        pass
    elif not content_en.strip():
        fields.update(_take(EN_FIELDS))
    else:
        print(f'blog.0006: en content of {SLUG} left unchanged')

    for name, value in META_FIELDS.items():
        fitted = _fit(name, value)
        if fitted is None:
            continue
        current = getattr(post, name) or ''
        if current == fitted:
            continue
        if current == '':
            fields[name] = fitted
        else:
            print(f'blog.0006: {name} of {SLUG} left unchanged')

    if not fields:
        return
    if post.reading_time != READING_TIME:
        fields['reading_time'] = READING_TIME
    from django.utils import timezone
    fields['updated_at'] = timezone.now()
    BlogPost.objects.filter(pk=post.pk).update(**fields)


def forwards(apps, schema_editor):
    connection = getattr(schema_editor, 'connection', None)
    try:
        if connection is not None:
            # Savepoint: a database error rolls this article back and does not
            # abort the migration transaction, so the deploy keeps going.
            with connection.atomic():
                _apply(apps)
        else:
            _apply(apps)
    except Exception as exc:
        print(f'blog.0006 article cost 2026: {type(exc).__name__}: {exc}')


def backwards(apps, schema_editor):
    """No-op.

    The previous article text is not restored from this migration.
    Roll back by reverting the PR and restoring the database from a backup.
    The old Ukrainian text also lives in
    apps/blog/management/commands/seed_initial_data.py.
    """
    return


class Migration(migrations.Migration):

    dependencies = [
        ('blog', '0005_blogpost_en_and_meta_i18n_fields'),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
