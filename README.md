# Tienda de juegos de mesa

**[Entrar a la tienda en línea](https://benjamincastroley.pythonanywhere.com/)**

Puedes consultar el catálogo sin iniciar sesión. Para comprar y ver tus pedidos, regístrate o entra con tu cuenta.

**Benjamín Castro · INACAP · TI3041 Programación Back End · Taller final**

La tienda permite consultar juegos, registrarse y comprar desde el sitio o la API REST. Cada cuenta puede consultar su historial y sus comprobantes. El personal administra el catálogo y puede actualizar precio, stock y disponibilidad mediante la API.

| Acceso | Dirección |
|---|---|
| Sitio público | [https://benjamincastroley.pythonanywhere.com/](https://benjamincastroley.pythonanywhere.com/) |
| Sitio local | [http://127.0.0.1:8000/](http://127.0.0.1:8000/) |
| Administración | [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/) |

## Ejecución local en Windows

Entorno probado con Python 3.13.6, Django 6.1.3, Django REST Framework 3.18.3, Simple JWT 5.5.1 y SQLite. Las versiones de las dependencias están en `requirements.txt`.

Abre PowerShell en la carpeta que contiene `manage.py`. Conserva `media/` y la base de desarrollo para ver el catálogo con sus imágenes. Guarda un respaldo privado de la base antes de aplicar migraciones.

### Primera instalación

```powershell
python -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
& $py manage.py migrate
& $py manage.py check
```

### Iniciar el servidor

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py manage.py runserver
```

Abre el [catálogo](http://127.0.0.1:8000/) y deja la terminal abierta. Para detener el servidor presiona Ctrl+C. Con la configuración local predeterminada, Django usa `db.sqlite3` y `media/` en la raíz. Si partes de una base vacía, las migraciones crean las tablas. Para cargar categorías y juegos desde el panel, crea primero una cuenta administrativa con `& $py manage.py createsuperuser`.

## Recorrido por el sitio

1. [Crea una cuenta](http://127.0.0.1:8000/cuentas/registro/) con usuario, nombre, correo único y contraseña confirmada.
2. Abre un juego desde el catálogo. Si seleccionas **Comprar** sin sesión, el sitio te lleva al [inicio de sesión](http://127.0.0.1:8000/cuentas/entrar/) y luego vuelve al juego elegido.
3. Ingresa teléfono y cantidad. El servidor obtiene el nombre y el correo de la cuenta, comprueba la disponibilidad y admite entre 1 y 5 unidades sin superar el stock.
4. Revisa el comprobante y [Mis pedidos](http://127.0.0.1:8000/mis-pedidos/). Los pedidos aparecen del más reciente al más antiguo. Para cerrar la sesión usa **Salir**.

## Cuentas de demostración

| Usuario | Grupo requerido | Staff | Superusuario | Estado de la copia revisada | contraseña |
|---|---|---|---|---|---|
| `admin` | Ninguno | Sí | Sí | Cuenta y rol presentes | Inacap.2026 |
| `bodega` | Bodega | Sí | No | Pertenece al grupo. Falta activar staff | Inacap.2026 |
| `cliente1` | Ninguno | No | No | Pendiente de crear con dos pedidos propios como mínimo | Inacap.2026 |
| `cliente2` | Ninguno | No | No | Pendiente de crear con dos pedidos propios como mínimo | Inacap.2026 |