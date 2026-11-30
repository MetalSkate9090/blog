from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Publicacion


class PruebasBlog(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.usuario = get_user_model().objects.create_user(
            username="usuarioprueba", email="prueba@ejemplo.mx", password="secreto"
        )
        cls.otro_usuario = get_user_model().objects.create_user(
            username="otrousuario", email="otro@ejemplo.mx", password="secreto"
        )
        cls.publicacion = Publicacion.objects.create(
            titulo="Un buen título",
            autor=cls.usuario,
            contenido="Un contenido muy interesante.",
        )

    def test_modelo_publicacion(self):
        self.assertEqual(self.publicacion.titulo, "Un buen título")
        self.assertEqual(self.publicacion.autor.username, "usuarioprueba")
        self.assertEqual(self.publicacion.contenido, "Un contenido muy interesante.")
        self.assertEqual(str(self.publicacion), "Un buen título")
        self.assertEqual(self.publicacion.get_absolute_url(), "/publicacion/1/")

    def test_url_existe_en_ubicacion_correcta_vista_lista(self):
        respuesta = self.client.get("/")
        self.assertEqual(respuesta.status_code, 200)

    def test_url_existe_en_ubicacion_correcta_vista_detalle(self):
        respuesta = self.client.get("/publicacion/1/")
        self.assertEqual(respuesta.status_code, 200)

    def test_vista_lista_sin_sesion(self):
        respuesta = self.client.get(reverse("inicio"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Un contenido muy interesante.")
        self.assertContains(respuesta, "Regístrate")
        self.assertNotContains(respuesta, "Editar")
        self.assertTemplateUsed(respuesta, "inicio.html")

    def test_vista_detalle_botones_autor_y_otro_usuario(self):
        url_detalle = reverse("publicacion_detalle", kwargs={"pk": self.publicacion.pk})

        # Sin sesión: no ve botones
        resp_anonimo = self.client.get(url_detalle)
        self.assertEqual(resp_anonimo.status_code, 200)
        self.assertNotContains(resp_anonimo, "Editar")
        self.assertNotContains(resp_anonimo, "Eliminar")

        # Otro usuario: no ve botones
        self.client.force_login(self.otro_usuario)
        resp_otro = self.client.get(url_detalle)
        self.assertNotContains(resp_otro, "Editar")
        self.assertNotContains(resp_otro, "Eliminar")

        # Autor: sí ve ambos botones
        self.client.force_login(self.usuario)
        resp_autor = self.client.get(url_detalle)
        self.assertContains(resp_autor, "Editar")
        self.assertContains(resp_autor, "Eliminar")
        self.assertContains(resp_autor, "Volver al inicio")
        self.assertTemplateUsed(resp_autor, "publicacion_detalle.html")

    def test_vista_detalle_no_existe(self):
        sin_respuesta = self.client.get("/publicacion/100000/")
        self.assertEqual(sin_respuesta.status_code, 404)

    def test_vista_crear_publicacion_sin_sesion_redirige(self):
        respuesta = self.client.get(reverse("publicacion_nueva"))
        self.assertRedirects(respuesta, f"{reverse('login')}?next={reverse('publicacion_nueva')}")

    def test_vista_crear_publicacion(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.post(
            reverse("publicacion_nueva"),
            {"titulo": "Nuevo título", "contenido": "Nuevo texto"},
        )
        self.assertEqual(respuesta.status_code, 302)
        publicacion = Publicacion.objects.get(titulo="Nuevo título")
        self.assertRedirects(respuesta, publicacion.get_absolute_url())
        self.assertEqual(publicacion.contenido, "Nuevo texto")
        self.assertEqual(publicacion.autor, self.usuario)

    def test_vista_crear_publicacion_sin_titulo(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.post(
            reverse("publicacion_nueva"),
            {"titulo": "", "contenido": "Nuevo texto"},
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Este campo es obligatorio.")
        self.assertEqual(Publicacion.objects.count(), 1)

    def test_vista_editar_publicacion_sin_sesion_redirige(self):
        url_editar = reverse("publicacion_editar", kwargs={"pk": self.publicacion.pk})
        respuesta = self.client.get(url_editar)
        self.assertRedirects(respuesta, f"{reverse('login')}?next={url_editar}")

    def test_vista_editar_publicacion(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.post(
            reverse("publicacion_editar", kwargs={"pk": self.publicacion.pk}),
            {"titulo": "Título actualizado", "contenido": "Texto actualizado"},
        )
        self.assertEqual(respuesta.status_code, 302)
        self.publicacion.refresh_from_db()
        self.assertEqual(self.publicacion.titulo, "Título actualizado")
        self.assertEqual(self.publicacion.contenido, "Texto actualizado")

    def test_vista_eliminar_publicacion_sin_sesion_redirige(self):
        url_eliminar = reverse("publicacion_eliminar", kwargs={"pk": self.publicacion.pk})
        respuesta_get = self.client.get(url_eliminar)
        self.assertRedirects(respuesta_get, f"{reverse('login')}?next={url_eliminar}")

        respuesta_post = self.client.post(url_eliminar)
        self.assertRedirects(respuesta_post, f"{reverse('login')}?next={url_eliminar}")
        self.assertTrue(Publicacion.objects.filter(pk=self.publicacion.pk).exists())

    def test_vista_eliminar_publicacion_get_no_borra(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.get(
            reverse("publicacion_eliminar", kwargs={"pk": self.publicacion.pk})
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, "publicacion_eliminar.html")
        self.assertTrue(Publicacion.objects.filter(pk=self.publicacion.pk).exists())

    def test_vista_eliminar_publicacion(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.post(
            reverse("publicacion_eliminar", kwargs={"pk": self.publicacion.pk})
        )
        self.assertRedirects(respuesta, reverse("inicio"))
        self.assertFalse(Publicacion.objects.filter(pk=self.publicacion.pk).exists())
