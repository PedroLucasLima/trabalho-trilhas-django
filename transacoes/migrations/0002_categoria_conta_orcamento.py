import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    """Cria as 3 novas tabelas e prepara as chaves estrangeiras em Transacao.

    As FKs entram como NULL por enquanto, porque já podem existir transações da
    Entrega 1. A migration 0003 preenche os dados e a 0004 torna as FKs
    obrigatórias.
    """

    dependencies = [
        ('transacoes', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='Categoria',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nome', models.CharField(max_length=100, unique=True)),
                ('descricao', models.CharField(blank=True, max_length=255)),
                ('cor', models.CharField(default='#808080', help_text='Cor em hexadecimal, ex.: #FF8800', max_length=7)),
                ('ativa', models.BooleanField(default=True)),
                ('criada_em', models.DateTimeField(auto_now_add=True)),
            ],
            options={
                'verbose_name': 'Categoria',
                'verbose_name_plural': 'Categorias',
                'ordering': ['nome'],
            },
        ),
        migrations.CreateModel(
            name='Conta',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nome', models.CharField(max_length=100, unique=True)),
                ('tipo', models.CharField(choices=[('corrente', 'Conta corrente'), ('poupanca', 'Poupança'), ('carteira', 'Carteira'), ('cartao', 'Cartão de crédito')], default='corrente', max_length=10)),
                ('banco', models.CharField(blank=True, max_length=100)),
                ('saldo_inicial', models.DecimalField(decimal_places=2, default=0, max_digits=12)),
                ('ativa', models.BooleanField(default=True)),
            ],
            options={
                'verbose_name': 'Conta',
                'verbose_name_plural': 'Contas',
                'ordering': ['nome'],
            },
        ),
        migrations.CreateModel(
            name='Orcamento',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('mes', models.DateField(help_text='Primeiro dia do mês de referência, ex.: 2026-11-01')),
                ('valor_limite', models.DecimalField(decimal_places=2, max_digits=10)),
                ('observacao', models.CharField(blank=True, max_length=255)),
                ('ativo', models.BooleanField(default=True)),
                ('categoria', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='orcamentos', to='transacoes.categoria')),
            ],
            options={
                'verbose_name': 'Orçamento',
                'verbose_name_plural': 'Orçamentos',
                'ordering': ['-mes', 'categoria__nome'],
            },
        ),
        migrations.AddConstraint(
            model_name='orcamento',
            constraint=models.UniqueConstraint(fields=('categoria', 'mes'), name='orcamento_unico_por_categoria_e_mes'),
        ),
        migrations.AddConstraint(
            model_name='orcamento',
            constraint=models.CheckConstraint(condition=models.Q(('valor_limite__gt', 0)), name='orcamento_valor_limite_positivo'),
        ),
        # O texto antigo da categoria é guardado temporariamente para a 0003.
        migrations.RenameField(
            model_name='transacao',
            old_name='categoria',
            new_name='categoria_texto',
        ),
        migrations.AddField(
            model_name='transacao',
            name='categoria',
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT, related_name='transacoes', to='transacoes.categoria'),
        ),
        migrations.AddField(
            model_name='transacao',
            name='conta',
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT, related_name='transacoes', to='transacoes.conta'),
        ),
    ]
