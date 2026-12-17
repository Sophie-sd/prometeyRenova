from django.urls import path
from django.utils.translation import gettext_lazy as _
from django.views.generic import RedirectView
from . import presentation_views
from . import proposal_views
from . import tz_views
from . import views
from . import webhooks

urlpatterns = [
    # Основні сторінки
    path('', views.HomeView.as_view(), name='home'),
    path('portfolio/', views.PortfolioView.as_view(), name='portfolio'),
    path('calculator/', views.CalculatorView.as_view(), name='calculator'),
    path('developer/', views.DeveloperView.as_view(), name='developer'),
    path('contacts/', views.ContactsView.as_view(), name='contacts'),
    path('offer/', views.OfferView.as_view(), name='offer'),
    path('privacy/', views.PrivacyView.as_view(), name='privacy'),
    path('cookies/', views.CookiesView.as_view(), name='cookies'),
    path('refund/', views.RefundPolicyView.as_view(), name='refund'),
    path('intellectual-property/', views.IntellectualPropertyView.as_view(), name='intellectual_property'),
    path('monobank-chastynamy/', views.MonobankChastView.as_view(), name='monobank_chastynamy'),
    path(
        'internet-shop/',
        RedirectView.as_view(
            pattern_name='internet_shop_v2',
            permanent=True,
            query_string=True,
        ),
        name='internet_shop',
    ),
    path('internet-shop-v2/', views.InternetShopV2View.as_view(), name='internet_shop_v2'),
    path('corporate-website-v2/', views.CorporateWebsiteV2View.as_view(), name='corporate_website_v2'),
    path('tz-dlia-saitu/', tz_views.TzGeneratorView.as_view(), name='tz_generator'),
    path('telegram-bot/', views.TelegramBotView.as_view(), name='telegram_bot'),
    path('rozrobka-sajtiv/', views.RozrobkaSajtivView.as_view(), name='rozrobka_sajtiv'),
    path('kontekstna-reklama/', views.KontekstnaReklamaView.as_view(), name='kontekstna_reklama'),
    path('seo-prosuvannia/', views.SeoProsuvanniaView.as_view(), name='seo_prosuvannia'),
    path('reklama-internet-magazynu/', views.ReklamaInternetMagazynuView.as_view(), name='reklama_internet_magazynu'),
    path(_('dorobka-sajtu/'), RedirectView.as_view(pattern_name='home', permanent=True, query_string=True)),
    # ru перекладає slug на dorabotka-sajta/; старий /ru/dorobka-sajtu/ лишається 301 на головну.
    path('dorobka-sajtu/', RedirectView.as_view(pattern_name='home', permanent=True, query_string=True)),
    path(
        'internet-shop-ru/',
        RedirectView.as_view(url='/ru/internet-shop-v2/', permanent=True, query_string=True),
        name='internet_shop_ru',
    ),
    path(
        'corporate-website/',
        RedirectView.as_view(
            pattern_name='corporate_website_v2',
            permanent=True,
            query_string=True,
        ),
        name='corporate_website',
    ),
    path('thank-you/', views.ThankYouView.as_view(), name='thank_you'),
    path(
        'proposal/ultramarket-prezentatsiia-eea8d641/',
        presentation_views.private_presentation,
        {'slug': 'ultramarket-prezentatsiia-eea8d641'},
        name='private_presentation_ultramarket',
    ),
    path(
        'proposal/<slug:slug>/',
        proposal_views.ProposalDetailView.as_view(),
        name='proposal_detail',
    ),

    # AJAX обробка форм
    path('forms/submit/', views.handle_form_submission, name='form_submit'),
    path('forms/test/', views.handle_test_submission, name='test_submit'),
    path('forms/tz/', tz_views.handle_tz_submission, name='tz_submit'),
    path('forms/tz/<str:token>/pdf/', tz_views.download_tz_pdf, name='tz_pdf'),
    path('forms/tz/<str:token>/upsell/', tz_views.handle_tz_upsell, name='tz_upsell'),

    # Webhooks
    path('webhook/keycrm/', webhooks.keycrm_webhook, name='keycrm_webhook'),
]