from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("Tienda", "0006_alter_pedido_correo"),
        ("auth", "0012_alter_user_first_name_max_length"),
    ]
    operations = [
        migrations.RunSQL(
            "CREATE UNIQUE INDEX tienda_email_unico ON auth_user (LOWER(TRIM(email))) "
            "WHERE TRIM(email) <> '';",
            "DROP INDEX tienda_email_unico;",
        )
    ]