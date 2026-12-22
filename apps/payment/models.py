import uuid
import os
from decimal import Decimal
from django.db import models
from django.utils import timezone
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


class PaymentSettings(models.Model):
    title = models.CharField(max_length=255, default='Оплата послуг')
    description = models.TextField(blank=True, default='')
    default_contract_file = models.FileField(upload_to='contracts/', blank=True, null=True)

    class Meta:
        verbose_name = _('Налаштування платіжної системи')
        verbose_name_plural = _('Налаштування платіжної системи')

    def save(self, *args, **kwargs):
        if not self.pk and PaymentSettings.objects.exists():
            raise ValidationError('Дозволено лише один запис PaymentSettings')
        super().save(*args, **kwargs)
        cache.delete('payment_settings')

    def delete(self, *args, **kwargs):
        result = super().delete(*args, **kwargs)
        cache.delete('payment_settings')
        return result

    def __str__(self):
        return self.title or f'Payment Settings #{self.pk}'


# РНОКПП ФОП Дмитренко Софії Дмитрівни (публічні реквізити сайту, футер).
# Еквайринг дозволено лише цьому ФОП. Директор ТОВ теж Дмитренко, тому
# перевіряємо і тип «ФОП», і точний податковий номер, а не прізвище.
FOP_DMYTRENKO_TAX_ID = '3770706565'


def normalize_tax_id(value) -> str:
    return ''.join(ch for ch in str(value or '') if ch.isdigit())


class RecipientProfile(models.Model):
    """ФОП / ТОВ — профіль отримувача платежу."""

    class EntityType(models.TextChoices):
        FOP = 'fop', _('ФОП')
        TOV = 'tov', _('ТОВ')

    name = models.CharField(max_length=255, verbose_name=_('Назва профілю'))
    recipient = models.CharField(max_length=255, verbose_name=_('Отримувач'))
    iban = models.CharField(max_length=100, verbose_name=_('IBAN'))
    ipn = models.CharField(max_length=50, verbose_name=_('ІПН/ЄДРПОУ'))
    bank = models.CharField(max_length=255, blank=True, default='', verbose_name=_('Банк'))
    mfo = models.CharField(max_length=20, blank=True, default='', verbose_name=_('МФО'))
    bank_edrpou = models.CharField(max_length=20, blank=True, default='', verbose_name=_('ЄДРПОУ Банку'))
    is_active = models.BooleanField(default=True, verbose_name=_('Активний'))

    entity_type = models.CharField(
        max_length=3,
        choices=EntityType.choices,
        default=EntityType.FOP,
        verbose_name=_('Тип отримувача'),
    )
    full_name = models.CharField(
        max_length=500,
        blank=True,
        default='',
        verbose_name=_('Повна назва'),
        help_text=_('Для ТОВ — повна юридична назва. Якщо порожньо, використовується поле «Отримувач».'),
    )
    legal_address = models.CharField(
        max_length=500,
        blank=True,
        default='',
        verbose_name=_('Юридична адреса'),
    )
    signer_position = models.CharField(
        max_length=100,
        blank=True,
        default='',
        verbose_name=_('Підписант: посада'),
    )
    signer_name = models.CharField(
        max_length=150,
        blank=True,
        default='',
        verbose_name=_('Підписант: ПІБ'),
        help_text=_('Наприклад: Дмитренко С.Д.'),
    )
    tax_status_line = models.CharField(
        max_length=255,
        blank=True,
        default='',
        verbose_name=_('Податковий статус'),
        help_text=_('Рядок для рахунка від ТОВ. Можна змінити, якщо зміниться система оподаткування.'),
    )
    card_payment_allowed = models.BooleanField(
        default=False,
        verbose_name=_('Дозволена оплата карткою (еквайринг)'),
        help_text=_('Еквайринг можна увімкнути лише для ФОП Дмитренко. Для інших отримувачів — лише переказ на рахунок.'),
    )

    class Meta:
        ordering = ['name']
        verbose_name = _('Профіль отримувача')
        verbose_name_plural = _('Профілі отримувачів')

    def __str__(self):
        return self.name

    @property
    def is_tov(self) -> bool:
        return self.entity_type == self.EntityType.TOV

    def is_fop_dmytrenko(self) -> bool:
        return (
            self.entity_type == self.EntityType.FOP
            and normalize_tax_id(self.ipn) == FOP_DMYTRENKO_TAX_ID
        )

    def acquiring_allowed(self) -> bool:
        """Картка доступна лише якщо ознаку ввімкнено і профіль — ФОП Дмитренко."""
        return bool(self.card_payment_allowed) and self.is_fop_dmytrenko()

    def clean(self):
        super().clean()
        if self.card_payment_allowed and not self.is_fop_dmytrenko():
            raise ValidationError({
                'card_payment_allowed': _(
                    'Оплату карткою (еквайринг) можна увімкнути лише для ФОП Дмитренко '
                    '(тип «ФОП» і РНОКПП цього ФОП). Для інших отримувачів, зокрема '
                    'ФОП Боніславський і ТОВ, доступний лише переказ на рахунок.'
                ),
            })

    def save(self, *args, **kwargs):
        # Захист і поза адмінкою: перейменування чи зміна типу не вмикають картку.
        if self.card_payment_allowed and not self.is_fop_dmytrenko():
            raise ValidationError({
                'card_payment_allowed': _(
                    'Оплату карткою (еквайринг) можна увімкнути лише для ФОП Дмитренко '
                    '(тип «ФОП» і РНОКПП цього ФОП). Для інших отримувачів, зокрема '
                    'ФОП Боніславський і ТОВ, доступний лише переказ на рахунок.'
                ),
            })
        super().save(*args, **kwargs)

    def as_requisites_rows(self) -> list:
        if self.is_tov:
            recipient_value = (self.full_name or self.recipient or '').strip()
            tax_label = 'ЄДРПОУ'
        else:
            recipient_value = self.recipient
            tax_label = 'ІПН/ЄДРПОУ'
        fields = [
            ('Отримувач',    recipient_value,  True),
            ('IBAN',         self.iban,         True),
            (tax_label,      self.ipn,          True),
        ]
        if self.is_tov and self.legal_address:
            fields.append(('Адреса', self.legal_address, True))
        fields += [
            ('Банк',         self.bank,         False),
            ('МФО',          self.mfo,          False),
            ('ЄДРПОУ Банку', self.bank_edrpou,  False),
        ]
        return [{'label': lbl, 'value': val, 'copyable': cp} for lbl, val, cp in fields if val]


class PaymentLink(models.Model):
    class Status(models.TextChoices):
        NEW = 'new', _('Новий')
        PENDING = 'pending', _('Очікує')
        PAID = 'paid', _('Оплачено')
        EXPIRED = 'expired', _('Прострочено')
        DEACTIVATED = 'deactivated', _('Деактивовано')

    class Currency(models.TextChoices):
        USD = 'USD', 'USD ($)'
        EUR = 'EUR', 'EUR (€)'
        UAH = 'UAH', 'UAH (₴)'

    class SubscriptionStatus(models.TextChoices):
        PENDING_CARD = 'pending_card', _('Очікує прив\'язки картки')
        ACTIVE = 'active', _('Активна')
        PAUSED = 'paused', _('Призупинена')
        CANCELLED = 'cancelled', _('Скасована')

    unique_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    client_name = models.CharField(max_length=255, verbose_name=_('Ім\'я клієнта'))
    client_email = models.EmailField(blank=True, null=True, verbose_name=_('Email клієнта'))
    description = models.TextField(blank=True, default='', verbose_name=_('Опис замовлення'))
    recipient = models.ForeignKey(
        RecipientProfile,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        verbose_name=_('Отримувач'),
        related_name='payment_links',
    )
    company_info = models.TextField(blank=True, default='', verbose_name=_('Реквізити (авто з профілю)'))
    payment_instructions = models.TextField(blank=True, default='', verbose_name=_('Інструкції'))
    contract_file = models.FileField(upload_to='contracts/', blank=True, null=True)
    use_acquiring = models.BooleanField(
        default=True,
        verbose_name=_('Увімкнути еквайринг (картка / Apple Pay / Google Pay)'),
    )

    currency = models.CharField(
        max_length=3,
        choices=Currency.choices,
        default=Currency.USD,
        verbose_name=_('Валюта'),
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name=_('Сума'))
    exchange_rate = models.DecimalField(
        max_digits=12, decimal_places=2,
        default=Decimal('40.00'),
        verbose_name=_('Курс до UAH'),
        help_text=_('Ігнорується при валюті UAH'),
    )
    final_amount_uah = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        editable=False,
        verbose_name=_('Сума в UAH'),
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NEW,
        verbose_name=_('Статус'),
    )
    duration_minutes = models.PositiveIntegerField(default=0, help_text='0 — безстроково')
    first_opened_at = models.DateTimeField(blank=True, null=True)
    expires_at = models.DateTimeField(blank=True, null=True)

    monobank_invoice_id = models.CharField(max_length=128, blank=True, default='')
    monobank_invoice_url = models.URLField(blank=True, default='')
    payment_processed_at = models.DateTimeField(blank=True, null=True)

    monobank_amount_mismatch = models.BooleanField(
        default=False,
        verbose_name=_('Розбіжність суми Monobank'),
    )
    monobank_mismatch_note = models.TextField(
        blank=True,
        default='',
        verbose_name=_('Деталі розбіжності Monobank'),
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Створено'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('Оновлено'))

    # ── Підписка ─────────────────────────────────────────────────────────────
    is_subscription = models.BooleanField(
        default=False,
        verbose_name=_('Активувати підписку'),
        help_text=_('Якщо увімкнено — перший платіж збереже картку клієнта для щомісячного списання.'),
    )
    subscription_status = models.CharField(
        max_length=20,
        choices=SubscriptionStatus.choices,
        blank=True,
        default='',
        verbose_name=_('Статус підписки'),
    )
    card_token = models.CharField(
        max_length=255,
        blank=True,
        default='',
        verbose_name=_('Токен картки'),
    )
    next_charge_date = models.DateField(
        null=True,
        blank=True,
        verbose_name=_('Наступне списання'),
    )
    last_charged_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_('Останнє списання'),
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = _('Платіжне посилання')
        verbose_name_plural = _('Платіжні посилання')

    def __str__(self):
        return f'{self.client_name} — {self.amount} {self.currency}'

    def save(self, *args, **kwargs):
        if self.amount is not None:
            if self.currency == self.Currency.UAH:
                self.final_amount_uah = Decimal(self.amount).quantize(Decimal('0.01'))
            elif self.exchange_rate:
                self.final_amount_uah = (self.amount * self.exchange_rate).quantize(Decimal('0.01'))
        if self.is_subscription and not self.subscription_status:
            self.subscription_status = self.SubscriptionStatus.PENDING_CARD
        super().save(*args, **kwargs)

    def mark_first_open(self):
        if not self.first_opened_at:
            self.first_opened_at = timezone.now()
            if self.duration_minutes and self.duration_minutes > 0:
                self.expires_at = self.first_opened_at + timezone.timedelta(minutes=self.duration_minutes)
            if self.status == self.Status.NEW:
                self.status = self.Status.PENDING
            self.save(update_fields=['first_opened_at', 'expires_at', 'status'])

    def is_expired(self) -> bool:
        if self.duration_minutes and self.expires_at:
            return timezone.now() > self.expires_at
        return False

    def deactivate(self):
        self.status = self.Status.DEACTIVATED
        self.save(update_fields=['status'])

    def mark_paid(self):
        if self.status == self.Status.PAID:
            return
        self.status = self.Status.PAID
        self.payment_processed_at = timezone.now()
        self.save(update_fields=['status', 'payment_processed_at'])


    def acquiring_available(self) -> bool:
        """Чи показувати й приймати оплату карткою для цього посилання."""
        if not self.use_acquiring or not self.recipient_id:
            return False
        return self.recipient.acquiring_allowed()

    def payment_purpose(self) -> str:
        """Призначення платежу. Для ТОВ додає «Без ПДВ», якщо його ще немає."""
        text = (self.description or '').strip()
        recipient = self.recipient if self.recipient_id else None
        if recipient is not None and recipient.is_tov and text:
            if 'без пдв' not in text.lower():
                text = f'{text.rstrip(",. ")}, Без ПДВ'
        return text

    def clean(self):
        super().clean()
        errors = {}
        recipient = self.recipient if self.recipient_id else None
        allowed = bool(recipient and recipient.acquiring_allowed())
        if self.use_acquiring and not allowed:
            errors['use_acquiring'] = _(
                'Оплата карткою доступна лише для отримувача ФОП Дмитренко. '
                'Для цього отримувача залиште лише переказ на рахунок.'
            )
        if self.is_subscription and not allowed:
            errors['is_subscription'] = _(
                'Підписка з оплатою карткою доступна лише для отримувача ФОП Дмитренко.'
            )
        if errors:
            raise ValidationError(errors)


class PaymentLinkFile(models.Model):
    class FileType(models.TextChoices):
        CONTRACT = 'contract', _('Договір')
        INVOICE = 'invoice', _('Рахунок')
        OTHER = 'other', _('Інший документ')

    payment_link = models.ForeignKey(
        PaymentLink,
        on_delete=models.CASCADE,
        related_name='attached_files',
        verbose_name=_('Платіжне посилання'),
    )
    file = models.FileField(upload_to='payment_files/', verbose_name=_('Файл'))
    file_type = models.CharField(
        max_length=20,
        choices=FileType.choices,
        default=FileType.CONTRACT,
        verbose_name=_('Тип'),
    )
    name = models.CharField(
        max_length=255,
        blank=True,
        default='',
        verbose_name=_('Назва (необов\'язково)'),
        help_text=_('Якщо не заповнено — показується тип файлу'),
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['file_type', 'uploaded_at']
        verbose_name = _('Файл посилання')
        verbose_name_plural = _('Файли посилання')

    def display_name(self) -> str:
        return self.name or self.get_file_type_display()

    def filename(self) -> str:
        return os.path.basename(self.file.name)

    def __str__(self):
        return f'{self.display_name()} — {self.filename()}'


class SubscriptionCharge(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', _('Виконується')
        SUCCESS = 'success', _('Успішно')
        FAILED = 'failed', _('Помилка')

    source_payment = models.ForeignKey(
        PaymentLink,
        on_delete=models.CASCADE,
        related_name='subscription_charges',
        verbose_name=_('Підписка'),
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name=_('Статус'),
    )
    amount_uah = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        verbose_name=_('Сума UAH'),
    )
    monobank_invoice_id = models.CharField(
        max_length=128,
        blank=True,
        default='',
        verbose_name=_('Invoice ID Monobank'),
    )
    error_message = models.TextField(
        blank=True,
        default='',
        verbose_name=_('Помилка'),
    )
    charged_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_('Дата списання'),
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = _('Списання по підписці')
        verbose_name_plural = _('Списання по підписках')

    def __str__(self):
        return f'{self.source_payment.client_name} — {self.amount_uah} UAH — {self.get_status_display()}'


from .invoice_models import Invoice, InvoiceItem, InvoiceSequence  # noqa: E402,F401

