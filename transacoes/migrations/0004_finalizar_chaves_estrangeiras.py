import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('transacoes', '0003_migrar_dados_transacoes'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='transacao',
            name='categoria_texto',
        ),
        migrations.AlterField(
            model_name='transacao',
            name='categoria',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='transacoes', to='transacoes.categoria'),
        ),
        migrations.AlterField(
            model_name='transacao',
            name='conta',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='transacoes', to='transacoes.conta'),
        ),
    ]
