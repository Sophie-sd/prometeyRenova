"""Рахунки й посилання від ТОВ, еквайринг лише для ФОП Дмитренко, перевірка суми Monobank."""
import importlib
import json
from datetime import date
from decimal import Decimal
from unittest.mock import patch

from django.apps import apps as django_apps
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from apps.payment.admin import PaymentLinkAdminForm
from apps.payment.invoice_admin import InvoiceAdminForm
from apps.payment.invoice_models import Invoice, InvoiceItem
from apps.payment.invoice_pdf import render_invoice_html
from apps.payment.models import PaymentLink, RecipientProfile, SubscriptionCharge

User = get_user_model()

DMYTRENKO_IPN = '3770706565'


def make_recipient(**kw):
    data = dict(
        name='Профіль',
        recipient='ФОП Тест',
        iban='UA000000000000000000000000000',
        ipn='1111111111',
        bank='Банк',
        mfo='300001',
        bank_edrpou='12345678',
    )
    data.update(kw)
    return RecipientProfile.objects.create(**data)


def make_dmytrenko(**kw):
    data = dict(
        name='ФОП Дмитренко',
        recipient='ФОП Дмитренко Софія Дмитрівна',
        ipn=DMYTRENKO_IPN,
        card_payment_allowed=True,
    )
    data.update(kw)
    return make_recipient(**data)


def make_bonislavskyi(**kw):
    data = dict(name='ФОП Боніславський', recipient='ФОП Боніславський Василь Вацлавович', ipn='2222222222')
    data.update(kw)
    return make_recipient(**data)


def make_tov(**kw):
    data = dict(
        name='ТОВ ПРОМЕТЕЙЛАБС ГРУП',
        recipient='ТОВ "ПРОМЕТЕЙЛАБС ГРУП"',
        ipn='46595443',
        iban='UA603220010000026005700026890',
        bank='АТ УНІВЕРСАЛ БАНК',
        mfo='322001',
        bank_edrpou='21133352',
        entity_type=RecipientProfile.EntityType.TOV,
        full_name='ТОВАРИСТВО З ОБМЕЖЕНОЮ ВІДПОВІДАЛЬНІСТЮ «ПРОМЕТЕЙЛАБС ГРУП»',
        legal_address='01024, м. Київ, вул. Антоновича, буд. 7, цокольні приміщення групи № 1 (в літ. В)',
        signer_position='Директор',
        signer_name='Дмитренко С.Д.',
        tax_status_line='Платник єдиного податку 3 групи за ставкою 5%, без реєстрації ПДВ',
    )
    data.update(kw)
    return make_recipient(**data)


def make_link(recipient, **kw):
    data = dict(
        client_name='Тестовий клієнт',
        description='Оплата за Договором № 2212202601 від 22.12.2026 р., аванс 50%',
        recipient=recipient,
        currency=PaymentLink.Currency.UAH,
        amount=Decimal('1000.00'),
        use_acquiring=False,
    )
    data.update(kw)
    return PaymentLink.objects.create(**data)


def make_invoice(recipient):
    inv = Invoice(
        invoice_date=date(2026, 12, 22),
        recipient=recipient,
        client_name='ТОВ ТЕСТОВИЙ КЛІЄНТ',
        client_tax_id='00000000',
        contract_number='2212202601',
        contract_date=date(2026, 12, 22),
    )
    inv.save()
    InvoiceItem.objects.create(invoice=inv, title='ТЕСТ послуга', quantity=Decimal('1'), price=Decimal('1000'))
    inv.recalculate_total()
    return inv


class RecipientCardFlagTests(TestCase):
    def test_default_card_flag_is_off(self):
        r = make_recipient()
        self.assertFalse(r.card_payment_allowed)
        self.assertEqual(r.entity_type, 'fop')

    def test_dmytrenko_can_enable_card(self):
        r = make_dmytrenko()
        r.full_clean()
        self.assertTrue(r.acquiring_allowed())

    def test_bonislavskyi_cannot_enable_card(self):
        r = make_bonislavskyi()
        r.card_payment_allowed = True
        with self.assertRaises(ValidationError):
            r.save()

    def test_tov_cannot_enable_card_even_with_dmytrenko_tax_id(self):
        r = make_tov(ipn=DMYTRENKO_IPN)
        r.card_payment_allowed = True
        with self.assertRaises(ValidationError):
            r.full_clean()

    def test_renaming_does_not_bypass(self):
        r = make_bonislavskyi(name='ФОП Дмитренко', recipient='ФОП Дмитренко Софія Дмитрівна')
        r.card_payment_allowed = True
        with self.assertRaises(ValidationError):
            r.save()

    def test_changing_type_of_dmytrenko_to_tov_blocks_card(self):
        r = make_dmytrenko()
        r.entity_type = RecipientProfile.EntityType.TOV
        with self.assertRaises(ValidationError):
            r.save()

    def test_admin_form_rejects_card_for_bonislavskyi(self):
        admin_user = User.objects.create_superuser('adm', 'a@example.com', 'x')
        r = make_bonislavskyi()
        self.client.force_login(admin_user)
        url = reverse('admin:payment_recipientprofile_change', args=[r.pk])
        resp = self.client.post(url, {
            'name': r.name, 'recipient': r.recipient, 'iban': r.iban, 'ipn': r.ipn,
            'bank': r.bank, 'mfo': r.mfo, 'bank_edrpou': r.bank_edrpou,
            'is_active': 'on', 'entity_type': 'fop', 'card_payment_allowed': 'on',
            'full_name': '', 'legal_address': '', 'signer_position': '', 'signer_name': '', 'tax_status_line': '',
        })
        self.assertEqual(resp.status_code, 200)
        r.refresh_from_db()
        self.assertFalse(r.card_payment_allowed)
        self.assertContains(resp, 'лише для ФОП Дмитренко')


class MigrationIdentificationTests(TestCase):
    def _run(self):
        mod = importlib.import_module('apps.payment.migrations.0012_alter_recipientprofile_options_and_more')
        mod.enable_card_for_fop_dmytrenko(django_apps, None)

    def test_enables_only_fop_dmytrenko(self):
        d = make_dmytrenko(card_payment_allowed=False)
        b = make_bonislavskyi()
        t = make_tov()
        self._run()
        d.refresh_from_db(); b.refresh_from_db(); t.refresh_from_db()
        self.assertTrue(d.card_payment_allowed)
        self.assertFalse(b.card_payment_allowed)
        self.assertFalse(t.card_payment_allowed)

    def test_tov_with_same_tax_id_not_enabled(self):
        t = make_tov(recipient='ТОВ Дмитренко', ipn=DMYTRENKO_IPN)
        self._run()
        t.refresh_from_db()
        self.assertFalse(t.card_payment_allowed)

    def test_not_found_does_nothing(self):
        b = make_bonislavskyi()
        self._run()
        b.refresh_from_db()
        self.assertFalse(b.card_payment_allowed)

    def test_multiple_matches_enable_nothing(self):
        d1 = make_dmytrenko(card_payment_allowed=False)
        d2 = make_dmytrenko(card_payment_allowed=False, name='ФОП Дмитренко 2')
        self._run()
        d1.refresh_from_db(); d2.refresh_from_db()
        self.assertFalse(d1.card_payment_allowed)
        self.assertFalse(d2.card_payment_allowed)


class InvoicePdfTests(TestCase):
    def test_fop_invoice_keeps_rnokpp_and_name_before_line(self):
        r = make_recipient(recipient='ФОП Дмитренко Софія Дмитрівна', ipn=DMYTRENKO_IPN)
        inv = make_invoice(r)
        html = render_invoice_html(inv)
        self.assertIn('РНОКПП 3770706565', html)
        self.assertNotIn('ЄДРПОУ 3770706565', html)
        self.assertNotIn('Без ПДВ', html)
        self.assertIn('ФОП\u00a0Дмитренко\u00a0С.Д.&nbsp;&nbsp;__________________', html)
        self.assertEqual(inv.valid_until, date(2026, 12, 25))

    def test_tov_invoice_content(self):
        inv = make_invoice(make_tov())
        html = render_invoice_html(inv)
        self.assertIn('ТОВАРИСТВО З ОБМЕЖЕНОЮ ВІДПОВІДАЛЬНІСТЮ «ПРОМЕТЕЙЛАБС ГРУП»', html)
        self.assertIn('ЄДРПОУ 46595443', html)
        self.assertNotIn('РНОКПП 46595443', html)
        self.assertIn('вул. Антоновича', html)
        self.assertIn('Платник єдиного податку 3 групи за ставкою 5%, без реєстрації ПДВ', html)
        self.assertIn('Без ПДВ', html)
        self.assertIn('Директор&nbsp;&nbsp;__________________&nbsp;&nbsp;Дмитренко С.Д.', html)
        self.assertNotIn('М.П.', html)
        self.assertIn('грн', html)

    def test_tov_snapshot_survives_profile_change(self):
        r = make_tov()
        inv = make_invoice(r)
        r.tax_status_line = 'Інший статус'
        r.save()
        html = render_invoice_html(Invoice.objects.get(pk=inv.pk))
        self.assertIn('Платник єдиного податку 3 групи', html)
        self.assertNotIn('Інший статус', html)

    def test_shared_numbering(self):
        a = make_invoice(make_dmytrenko())
        b = make_invoice(make_tov())
        self.assertEqual(b.number, a.number + 1)


class PaymentLinkRecipientTests(TestCase):
    def _form_data(self, recipient, **kw):
        data = {
            'client_name': 'Клієнт',
            'description': 'Оплата',
            'recipient': recipient.pk if recipient else '',
            'currency': 'UAH',
            'amount': '1000.00',
            'exchange_rate': '40.00',
            'status': 'new',
            'duration_minutes': '0',
            'company_info': '',
            'payment_instructions': '',
        }
        data.update(kw)
        return data

    def test_admin_form_rejects_acquiring_for_bonislavskyi_and_tov(self):
        for r in (make_bonislavskyi(), make_tov()):
            form = PaymentLinkAdminForm(data=self._form_data(r, use_acquiring='on'))
            self.assertFalse(form.is_valid())
            self.assertIn('use_acquiring', form.errors)

    def test_admin_form_allows_acquiring_for_dmytrenko(self):
        form = PaymentLinkAdminForm(data=self._form_data(make_dmytrenko(), use_acquiring='on'))
        self.assertTrue(form.is_valid(), form.errors)

    def test_admin_form_rejects_subscription_for_tov(self):
        form = PaymentLinkAdminForm(data=self._form_data(make_tov(), is_subscription='on'))
        self.assertFalse(form.is_valid())
        self.assertIn('is_subscription', form.errors)

    def test_choices_only_active_but_keep_saved_inactive(self):
        active = make_dmytrenko()
        inactive = make_tov(is_active=False)
        new_form = PaymentLinkAdminForm()
        self.assertIn(active, new_form.fields['recipient'].queryset)
        self.assertNotIn(inactive, new_form.fields['recipient'].queryset)
        link = make_link(inactive)
        edit_form = PaymentLinkAdminForm(instance=link)
        self.assertIn(inactive, edit_form.fields['recipient'].queryset)
        inv_form = InvoiceAdminForm()
        self.assertNotIn(inactive, inv_form.fields['recipient'].queryset)

    def test_purpose_adds_bez_pdv_only_for_tov(self):
        tov_link = make_link(make_tov())
        self.assertTrue(tov_link.payment_purpose().endswith(', Без ПДВ'))
        fop_link = make_link(make_dmytrenko())
        self.assertEqual(fop_link.payment_purpose(), fop_link.description)
        already = make_link(make_tov(), description='Оплата, без ПДВ')
        self.assertEqual(already.payment_purpose(), 'Оплата, без ПДВ')


class PaymentPageAndCreateInvoiceTests(TestCase):
    def test_card_button_only_for_dmytrenko(self):
        d = make_link(make_dmytrenko(), use_acquiring=True)
        b = make_link(make_bonislavskyi(), use_acquiring=True)
        t = make_link(make_tov(), use_acquiring=True)
        rd = self.client.get(reverse('payment:payment_page', args=[d.unique_id]))
        rb = self.client.get(reverse('payment:payment_page', args=[b.unique_id]))
        rt = self.client.get(reverse('payment:payment_page', args=[t.unique_id]))
        self.assertContains(rd, 'pay-section--action')
        self.assertNotContains(rb, 'pay-section--action')
        self.assertNotContains(rt, 'pay-section--action')
        self.assertContains(rt, 'ЄДРПОУ')
        self.assertContains(rt, 'Без ПДВ')
        self.assertContains(rt, 'UA603220010000026005700026890')

    @patch('apps.payment.views.MonobankAcquiringService')
    def test_direct_post_rejected_for_bonislavskyi_and_tov(self, svc_cls):
        for r in (make_bonislavskyi(), make_tov()):
            link = make_link(r, use_acquiring=True)
            resp = self.client.post(reverse('payment:create_invoice', args=[link.unique_id]))
            self.assertEqual(resp.status_code, 400)
        svc_cls.assert_not_called()

    @patch('apps.payment.views.MonobankAcquiringService')
    def test_direct_post_allowed_for_dmytrenko(self, svc_cls):
        svc_cls.return_value.create_invoice.return_value = ('inv-1', 'https://pay.example/inv-1')
        link = make_link(make_dmytrenko(), use_acquiring=True)
        resp = self.client.post(reverse('payment:create_invoice', args=[link.unique_id]))
        self.assertEqual(resp.status_code, 302)
        svc_cls.return_value.create_invoice.assert_called_once()


class MonobankWebhookAmountTests(TestCase):
    def setUp(self):
        self.link = make_link(make_dmytrenko(), use_acquiring=True, monobank_invoice_id='mono-1')

    def post(self, payload):
        with patch('apps.payment.views.MonobankAcquiringService') as svc:
            svc.return_value.verify_signature.return_value = True
            return self.client.post(
                reverse('payment:monobank_webhook'),
                data=json.dumps(payload),
                content_type='application/json',
                HTTP_X_SIGN='sig',
            )

    def payload(self, **kw):
        data = {
            'invoiceId': 'mono-1',
            'status': 'success',
            'reference': str(self.link.unique_id),
            'amount': 100000,
            'ccy': 980,
            'finalAmount': 100000,
        }
        data.update(kw)
        return data

    def test_correct_payment_marks_paid(self):
        resp = self.post(self.payload())
        self.assertEqual(resp.status_code, 200)
        self.link.refresh_from_db()
        self.assertEqual(self.link.status, PaymentLink.Status.PAID)
        self.assertFalse(self.link.monobank_amount_mismatch)

    def test_wrong_amount_does_not_mark_paid(self):
        resp = self.post(self.payload(amount=50000, finalAmount=50000))
        self.assertEqual(resp.status_code, 200)
        self.link.refresh_from_db()
        self.assertNotEqual(self.link.status, PaymentLink.Status.PAID)
        self.assertTrue(self.link.monobank_amount_mismatch)
        self.assertIn('50000', self.link.monobank_mismatch_note)

    def test_wrong_final_amount_does_not_mark_paid(self):
        self.post(self.payload(finalAmount=90000))
        self.link.refresh_from_db()
        self.assertNotEqual(self.link.status, PaymentLink.Status.PAID)
        self.assertTrue(self.link.monobank_amount_mismatch)

    def test_wrong_currency_does_not_mark_paid(self):
        self.post(self.payload(ccy=840))
        self.link.refresh_from_db()
        self.assertNotEqual(self.link.status, PaymentLink.Status.PAID)
        self.assertTrue(self.link.monobank_amount_mismatch)

    def test_missing_amount_does_not_mark_paid(self):
        p = self.payload()
        del p['amount']
        self.post(p)
        self.link.refresh_from_db()
        self.assertNotEqual(self.link.status, PaymentLink.Status.PAID)

    def test_one_kopiyka_difference_is_mismatch(self):
        self.post(self.payload(amount=99999, finalAmount=99999))
        self.link.refresh_from_db()
        self.assertNotEqual(self.link.status, PaymentLink.Status.PAID)

    def test_repeated_correct_webhook_is_idempotent(self):
        self.post(self.payload())
        self.link.refresh_from_db()
        paid_at = self.link.payment_processed_at
        self.post(self.payload())
        self.link.refresh_from_db()
        self.assertEqual(self.link.status, PaymentLink.Status.PAID)
        self.assertEqual(self.link.payment_processed_at, paid_at)

    def test_mismatch_does_not_unpay_already_paid(self):
        self.post(self.payload())
        self.post(self.payload(amount=1, finalAmount=1))
        self.link.refresh_from_db()
        self.assertEqual(self.link.status, PaymentLink.Status.PAID)

    def test_correct_after_mismatch_marks_paid_and_clears_flag(self):
        self.post(self.payload(amount=5, finalAmount=5))
        self.post(self.payload())
        self.link.refresh_from_db()
        self.assertEqual(self.link.status, PaymentLink.Status.PAID)
        self.assertFalse(self.link.monobank_amount_mismatch)

    def test_webhook_for_earlier_bonislavskyi_payment_still_processed(self):
        link = make_link(make_bonislavskyi(), use_acquiring=True, monobank_invoice_id='mono-b')
        self.post({
            'invoiceId': 'mono-b', 'status': 'success', 'reference': str(link.unique_id),
            'amount': 100000, 'ccy': 980, 'finalAmount': 100000,
        })
        link.refresh_from_db()
        self.assertEqual(link.status, PaymentLink.Status.PAID)

    def test_invalid_signature_rejected(self):
        with patch('apps.payment.views.MonobankAcquiringService') as svc:
            svc.return_value.verify_signature.return_value = False
            resp = self.client.post(
                reverse('payment:monobank_webhook'),
                data=json.dumps(self.payload()),
                content_type='application/json',
            )
        self.assertEqual(resp.status_code, 403)
        self.link.refresh_from_db()
        self.assertNotEqual(self.link.status, PaymentLink.Status.PAID)

    def test_subscription_mismatch_does_not_activate(self):
        link = make_link(make_dmytrenko(), use_acquiring=True, is_subscription=True, monobank_invoice_id='mono-s')
        with patch('apps.payment.views._activate_subscription') as act:
            self.post({
                'invoiceId': 'mono-s', 'status': 'success', 'reference': str(link.unique_id),
                'amount': 10, 'ccy': 980,
            })
            act.assert_not_called()
        link.refresh_from_db()
        self.assertNotEqual(link.status, PaymentLink.Status.PAID)

    def test_subscription_charge_mismatch_not_success(self):
        charge = SubscriptionCharge.objects.create(source_payment=self.link, amount_uah=Decimal('1000.00'))
        self.post({
            'invoiceId': 'mono-c', 'status': 'success', 'reference': f'sub-charge-{charge.id}',
            'amount': 100, 'ccy': 980,
        })
        charge.refresh_from_db()
        self.assertEqual(charge.status, SubscriptionCharge.Status.FAILED)
        self.link.refresh_from_db()
        self.assertIsNone(self.link.last_charged_at)
