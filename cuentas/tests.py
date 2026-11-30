from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class PruebasCuentas(TestCase):
    def test_pagina_registro_carga(self):
        respuesta = self.client.get(reverse("registro"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, "registration/signup.html")

    def test_registro_crea_usuario_e_inicia_sesion(self):
        respuesta = self.client.post(
            reverse("registro"),
            {
                "username": "nuevousuario",
                "password1": "ClaveSegura2026!",
                "password2": "ClaveSegura2026!",
            },
        )
        self.assertRedirects(respuesta, reverse("inicio"))
        self.assertTrue(get_user_model().objects.filter(username="nuevousuario").exists())
        self.assertIn("_auth_user_id", self.client.session)
