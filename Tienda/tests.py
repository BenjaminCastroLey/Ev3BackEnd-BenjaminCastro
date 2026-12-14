from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken

from .models import Juego, Pedido, categoria
from .services import crear_pedido


class Taller(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.u = User.objects.create_user(
            "ana", "ana@example.com", "Prueba!123xyz", first_name="Ana"
        )
        cls.otro = User.objects.create_user("otro", "otro@example.com")
        cls.staff = User.objects.create_user("personal", is_staff=True)
        cls.cat = categoria.objects.create(
            Nombre="Mesa", Descripcion="Dos jugadores"
        )
        cls.j = Juego.objects.create(
            Categoria_id=cls.cat,
            Nombre="Mada",
            Valor=1000,
            Stock=5,
            EdadRequerida=8,
            CantidadJugadores=2,
            ImagenCaja="ImagenCaja/Mada.jpg",
        )

    def setUp(self):
        self.api = APIClient()
        self.url = f"/api/juegos/{self.j.pk}/"
        self.datos = dict(
            juego_id=self.j.pk,
            telefono="123456789",
            cantidad=2,
        )

    def autenticar(self, usuario):
        self.api.credentials(
            HTTP_AUTHORIZATION=f"Bearer {AccessToken.for_user(usuario)}"
        )

    def test_registro(self):
        datos = dict(
            username="eva",
            first_name="Eva",
            email="EVA@example.com",
            password1="Tienda!54321xyz",
            password2="Tienda!54321xyz",
        )
        url = "/cuentas/registro/"
        self.assertEqual(self.client.post(url, datos).status_code, 302)
        self.assertTrue(
            User.objects.get(username="eva").check_password(datos["password1"])
        )

        for correo in ("eva@EXAMPLE.com", ""):
            respuesta = self.client.post(
                url,
                dict(datos, username="otra", email=correo),
            )
            self.assertEqual(respuesta.status_code, 200)
            self.assertFalse(User.objects.filter(username="otra").exists())

    def test_web(self):
        self.assertContains(self.client.get("/"), "Registrarse")
        self.assertContains(self.client.get(f"/juegos/{self.j.pk}/"), "Mada")

        url = f"/comprar/{self.j.pk}/"
        self.assertRedirects(
            self.client.get(url),
            "/cuentas/entrar/?next=" + url,
        )

        r = self.client.post(
            "/cuentas/entrar/",
            dict(username="ana", password="Prueba!123xyz", next=url),
        )
        self.assertRedirects(r, url)

        self.assertContains(self.client.get("/"), "Hola, Ana")
        self.assertEqual(self.client.post("/cuentas/salir/").status_code, 302)
        self.assertEqual(self.client.get("/mis-pedidos/").status_code, 302)

    def test_compra_web(self):
        self.client.force_login(self.u)
        r = self.client.post(
            f"/comprar/{self.j.pk}/",
            dict(self.datos, Nombre="Falso"),
        )

        p = Pedido.objects.get()
        self.assertEqual((p.usuario, p.Nombre, p.Correo), (
            self.u,
            "Ana",
            self.u.email,
        ))
        self.assertContains(self.client.get(r.url), p.CodigoIdentificacion)
        self.assertContains(self.client.get(r.url), "Usuario:</strong> ana")
        self.assertContains(
            self.client.get("/mis-pedidos/"),
            p.CodigoIdentificacion,
        )

        self.client.force_login(self.otro)
        self.assertEqual(self.client.get(r.url).status_code, 404)
        self.assertNotContains(
            self.client.get("/mis-pedidos/"),
            p.CodigoIdentificacion,
        )

    def test_admin_usuario(self):
        from django.urls import reverse

        crear_pedido(usuario=self.u, **self.datos)
        self.staff.is_superuser = True
        self.staff.save()
        self.client.force_login(self.staff)

        r = self.client.get(reverse("admin:Tienda_pedido_changelist"))
        self.assertContains(r, ">ana<")

    def test_limites_web(self):
        url = f"/comprar/{self.j.pk}/"
        self.assertEqual(self.client.post(url, self.datos).status_code, 302)

        self.client.force_login(self.u)
        for cantidad in (-1, 0, 6):
            self.client.post(url, dict(self.datos, cantidad=cantidad))

        self.j.refresh_from_db()
        self.assertEqual(self.j.Stock, 5)
        self.assertFalse(Pedido.objects.exists())
        self.assertEqual(
            self.client.get("/comprar/9999/").status_code,
            404,
        )

    def test_catalogo(self):
        self.assertEqual(
            self.api.get("/api/categorias/").status_code,
            200,
        )

        url = f"/api/juegos/?categoria={self.cat.pk}&buscar=mad"
        datos = self.api.get(url).json()
        self.assertEqual(len(datos), 1)
        self.assertEqual(datos[0]["categoria"], "Mesa")
        self.assertTrue(datos[0]["imagen"].startswith("http://testserver/"))

        self.assertEqual(self.api.get(url + "x").json(), [])
        self.assertEqual(
            self.api.get("/api/juegos/999/").status_code,
            404,
        )

    def test_tokens(self):
        r = self.api.post(
            "/api/token/",
            dict(username="ana", password="Prueba!123xyz"),
        )
        t = AccessToken(r.data["access"])

        self.assertLessEqual(t["exp"] - t["iat"], 1800)
        self.assertEqual(
            self.api.post(
                "/api/token/refresh/",
                {"refresh": r.data["refresh"]},
            ).status_code,
            200,
        )
        self.assertEqual(
            self.api.get("/api/pedidos/").status_code,
            401,
        )

        t["exp"] = 1
        self.api.credentials(
            HTTP_AUTHORIZATION=f"Bearer {t}"
        )
        self.assertEqual(
            self.api.get("/api/pedidos/").status_code,
            401,
        )

    def test_privacidad(self):
        self.autenticar(self.u)

        r = self.api.post(
            "/api/pedidos/",
            dict(
                self.datos,
                usuario=self.otro.pk,
                total=1,
            ),
        )
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()["usuario"], "ana")

        p = Pedido.objects.get()
        self.assertEqual((p.usuario, p.total), (self.u, 2000))

        self.j.refresh_from_db()
        self.assertEqual(self.j.Stock, 3)

        Juego.objects.filter(pk=self.j.pk).update(Valor=50)
        p.refresh_from_db()
        self.assertEqual(p.total, 2000)

        url = f"/api/pedidos/{p.pk}/"
        self.assertEqual(self.api.get(url).status_code, 200)
        self.assertEqual(self.api.patch(url, {}).status_code, 405)

        self.autenticar(self.otro)
        self.assertEqual(self.api.get(url).status_code, 404)
        self.assertEqual(self.api.get("/api/pedidos/").json(), [])

    def test_stock(self):
        self.autenticar(self.u)

        for n in (-1, 0, 6, 5, 1):
            r = self.api.post(
                "/api/pedidos/",
                dict(self.datos, cantidad=n),
            )
            self.assertEqual(r.status_code, 201 if n == 5 else 400)

        self.assertTrue(self.api.get(self.url).json()["agotado"])
        self.assertEqual(Pedido.objects.count(), 1)

    def test_rollback(self):
        with patch.object(Pedido, "save", side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                crear_pedido(usuario=self.u, **self.datos)

        self.j.refresh_from_db()
        self.assertEqual(self.j.Stock, 5)

    def test_staff(self):
        self.assertEqual(
            self.api.patch(self.url, {"stock": 2}).status_code,
            401,
        )

        self.autenticar(self.u)
        self.assertEqual(
            self.api.patch(self.url, {"stock": 2}).status_code,
            403,
        )

        self.autenticar(self.staff)
        self.assertEqual(
            self.api.patch(self.url, {"stock": -1}).status_code,
            400,
        )
        self.assertEqual(
            self.api.patch(
                self.url,
                {"disponible": False},
                format="json",
            ).status_code,
            200,
        )
        self.assertEqual(self.api.get(self.url).status_code, 200)

        self.autenticar(self.u)
        self.assertEqual(self.api.get(self.url).status_code, 404)
        self.assertEqual(
            self.api.post("/api/pedidos/", self.datos).status_code,
            400,
        )

        self.autenticar(self.staff)
        self.assertEqual(
            self.api.patch(
                self.url,
                {"precio": 1200, "stock": 10},
                format="json",
            ).status_code,
            200,
        )

    def test_metodos(self):
        urls = (
            "/api/categorias/",
            "/api/juegos/",
            self.url,
            "/api/pedidos/",
            "/api/pedidos/1/",
        )

        for url in urls:
            self.assertEqual(self.api.delete(url).status_code, 405)

        self.autenticar(self.staff)
        self.assertEqual(self.api.put(self.url, {}).status_code, 405)
        self.assertEqual(self.api.delete(self.url).status_code, 405)
