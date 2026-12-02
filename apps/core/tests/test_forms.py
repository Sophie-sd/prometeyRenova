"""
Тести для форм зворотного зв'язку
"""
from django.test import TestCase, Client
from django.urls import reverse
import json

from apps.core.models import FormSubmission


class FormValidationTests(TestCase):
    """Тести валідації форм"""

    def setUp(self):
        self.client = Client()
        self.submit_url = reverse('form_submit')

    def test_footer_form_with_valid_data(self):
        """Тест футер форми з корректними даними"""
        data = {
            'form_type': 'footer-consultation',
            'name': 'Іван Петренко',
            'phone': '+380631234567'
        }
        response = self.client.post(self.submit_url, data)
        self.assertEqual(response.status_code, 200)
        json_data = json.loads(response.content)
        self.assertTrue(json_data['success'])

    def test_call_request_form_with_valid_data(self):
        """Тест форми замовити дзвінок з корректними даними"""
        data = {
            'form_type': 'call_request',
            'name': 'Марія Іванівна',
            'phone': '0631234567'
        }
        response = self.client.post(self.submit_url, data)
        self.assertEqual(response.status_code, 200)
        json_data = json.loads(response.content)
        self.assertTrue(json_data['success'])

    def test_contact_form_with_valid_data(self):
        """Тест форми контактів з корректними даними"""
        data = {
            'form_type': 'contact',
            'name': 'Петро Сидоренко',
            'phone': '+380961234567',
            'email': 'petro@example.com',
            'message': 'Мені потрібна консультація'
        }
        response = self.client.post(self.submit_url, data)
        self.assertEqual(response.status_code, 200)
        json_data = json.loads(response.content)
        self.assertTrue(json_data['success'])

    def test_form_with_invalid_name_short(self):
        """Коротке ім'я не блокує заявку"""
        data = {
            'form_type': 'footer-consultation',
            'name': 'А',
            'phone': '+380631234567'
        }
        response = self.client.post(self.submit_url, data)
        self.assertEqual(response.status_code, 200)
        json_data = json.loads(response.content)
        self.assertTrue(json_data['success'])
        self.assertEqual(FormSubmission.objects.get().name, 'А')

    def test_form_with_invalid_name_only_digits(self):
        """Ім'я лише з цифр не блокує заявку"""
        data = {
            'form_type': 'footer-consultation',
            'name': '12345',
            'phone': '+380631234567'
        }
        response = self.client.post(self.submit_url, data)
        self.assertEqual(response.status_code, 200)
        json_data = json.loads(response.content)
        self.assertTrue(json_data['success'])
        self.assertEqual(FormSubmission.objects.get().name, '12345')

    def test_form_without_name_is_accepted(self):
        """Порожнє або відсутнє ім'я не блокує заявку з валідним телефоном"""
        response = self.client.post(self.submit_url, {
            'form_type': 'footer-consultation',
            'phone': '+380631234567',
        })
        self.assertEqual(response.status_code, 200)
        json_data = json.loads(response.content)
        self.assertTrue(json_data['success'])
        self.assertEqual(FormSubmission.objects.get().name, '')
        self.assertEqual(FormSubmission.objects.get().phone, '+380631234567')

        FormSubmission.objects.all().delete()
        response = self.client.post(self.submit_url, {
            'form_type': 'call_request',
            'name': '   ',
            'phone': '0631234567',
        })
        self.assertTrue(json.loads(response.content)['success'])
        self.assertEqual(FormSubmission.objects.get().name, '')
        self.assertEqual(FormSubmission.objects.get().phone, '+380631234567')

    def test_name_is_clipped_to_model_length(self):
        long_name = 'І' * 250
        response = self.client.post(self.submit_url, {
            'form_type': 'contact',
            'name': f'  {long_name}  ',
            'phone': '+380961234567',
        })
        self.assertTrue(json.loads(response.content)['success'])
        saved = FormSubmission.objects.get()
        self.assertEqual(saved.name, 'І' * 200)
        self.assertEqual(len(saved.name), 200)

    def test_form_with_invalid_phone_short(self):
        """Тест форми з дуже коротким номером телефону"""
        data = {
            'form_type': 'footer-consultation',
            'name': 'Іван Петренко',
            'phone': '123'
        }
        response = self.client.post(self.submit_url, data)
        self.assertEqual(response.status_code, 200)
        json_data = json.loads(response.content)
        self.assertFalse(json_data['success'])
        self.assertIn('номер телефону', json_data['message'].lower())

    def test_form_with_international_phone(self):
        """Іноземні номери відхиляються: приймаємо лише +380"""
        data = {
            'form_type': 'footer-consultation',
            'name': 'Іван Петренко',
            'phone': '+44 20 7946 0958'
        }
        response = self.client.post(self.submit_url, data)
        self.assertEqual(response.status_code, 200)
        json_data = json.loads(response.content)
        self.assertFalse(json_data['success'])
        self.assertIn('+380', json_data['message'])

    def test_form_with_local_phone_seven_digits(self):
        """Неповний номер (7 цифр) відхиляється: UA потребує 9 національних цифр"""
        data = {
            'form_type': 'footer-consultation',
            'name': 'Іван Петренко',
            'phone': '555-1234'
        }
        response = self.client.post(self.submit_url, data)
        self.assertEqual(response.status_code, 200)
        json_data = json.loads(response.content)
        self.assertFalse(json_data['success'])

    def test_form_missing_required_fields(self):
        """Тест форми без обов'язкових полів"""
        data = {
            'form_type': 'footer-consultation',
            'name': 'Іван Петренко'
            # Телефон відсутній
        }
        response = self.client.post(self.submit_url, data)
        self.assertEqual(response.status_code, 200)
        json_data = json.loads(response.content)
        self.assertFalse(json_data['success'])
        self.assertIn('номер телефону', json_data['message'].lower())

    def test_form_with_special_chars_in_phone(self):
        """Тест форми з спеціальними символами в телефоні"""
        data = {
            'form_type': 'footer-consultation',
            'name': 'Іван Петренко',
            'phone': '+38 (063) 123-45-67'
        }
        response = self.client.post(self.submit_url, data)
        self.assertEqual(response.status_code, 200)
        json_data = json.loads(response.content)
        self.assertTrue(json_data['success'])

    def test_form_with_cyrillic_name(self):
        """Тест форми з кирилицею в ім'ї"""
        data = {
            'form_type': 'footer-consultation',
            'name': 'Василь',
            'phone': '+380631234567'
        }
        response = self.client.post(self.submit_url, data)
        self.assertEqual(response.status_code, 200)
        json_data = json.loads(response.content)
        self.assertTrue(json_data['success'])

    def test_form_with_mixed_chars_in_name(self):
        """Тест форми з різними типами символів в ім'ї"""
        data = {
            'form_type': 'footer-consultation',
            'name': 'John Джон',
            'phone': '+380631234567'
        }
        response = self.client.post(self.submit_url, data)
        self.assertEqual(response.status_code, 200)
        json_data = json.loads(response.content)
        self.assertTrue(json_data['success'])

    def test_telegram_bot_form_type(self):
        data = {
            'form_type': 'telegram-bot',
            'name': 'Олена Бот',
            'phone': '+380631234567',
            'source_page': 'telegram-bot',
            'bot_task': 'FAQ підтримки',
            'details': 'Потрібен бот для запису',
        }
        response = self.client.post(self.submit_url, data)
        self.assertEqual(response.status_code, 200)
        json_data = json.loads(response.content)
        self.assertTrue(json_data['success'])

    def test_unknown_form_type_does_not_500(self):
        data = {
            'form_type': 'not-a-real-type',
            'name': 'Іван Петренко',
            'phone': '+380631234567',
        }
        response = self.client.post(self.submit_url, data)
        self.assertEqual(response.status_code, 200)
        json_data = json.loads(response.content)
        self.assertFalse(json_data['success'])
