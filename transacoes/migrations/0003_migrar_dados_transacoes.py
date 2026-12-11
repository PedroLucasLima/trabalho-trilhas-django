from django.db import migrations

NOME_CATEGORIA_VAZIA = 'Sem categoria'
NOME_CONTA_PADRAO = 'Conta principal'


def converter_texto_em_categoria(apps, schema_editor):
    """Transforma o texto livre de categoria da Entrega 1 em registros reais."""
    Transacao = apps.get_model('transacoes', 'Transacao')
    Categoria = apps.get_model('transacoes', 'Categoria')
    Conta = apps.get_model('transacoes', 'Conta')

    if not Transacao.objects.exists():
        return

    conta, _ = Conta.objects.get_or_create(
        nome=NOME_CONTA_PADRAO,
        defaults={'tipo': 'corrente'},
    )

    # O MySQL compara nomes sem diferenciar maiúsculas/minúsculas (collation
    # utf8mb4_unicode_ci), então "Mercado" e "mercado" viram a mesma categoria.
    cache = {}
    for transacao in Transacao.objects.all():
        nome = (transacao.categoria_texto or '').strip() or NOME_CATEGORIA_VAZIA
        chave = nome.casefold()
        if chave not in cache:
            cache[chave], _ = Categoria.objects.get_or_create(nome=nome)
        transacao.categoria = cache[chave]
        transacao.conta = conta
        transacao.save(update_fields=['categoria', 'conta'])


class Migration(migrations.Migration):

    dependencies = [
        ('transacoes', '0002_categoria_conta_orcamento'),
    ]

    operations = [
        # Sem volta: o texto antigo é descartado na 0004.
        migrations.RunPython(converter_texto_em_categoria, migrations.RunPython.noop),
    ]
