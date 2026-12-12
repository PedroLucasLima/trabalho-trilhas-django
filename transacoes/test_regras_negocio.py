from datetime import date
from decimal import Decimal

from django.db.models import ProtectedError
from django.test import TestCase

from .models import Categoria, Conta, Transacao


class ExclusaoProtegidaTest(TestCase):
    """Regras de exclusão: PROTECT em Categoria e Conta com transações."""

    def setUp(self):
        self.categoria = Categoria.objects.create(nome='Alimentação')
        self.conta = Conta.objects.create(nome='Conta Corrente')
        Transacao.objects.create(
            descricao='Mercado',
            valor=Decimal('50.00'),
            tipo='despesa',
            categoria=self.categoria,
            conta=self.conta,
            data=date(2026, 11, 10),
        )

    def test_nao_exclui_categoria_com_transacao(self):
        with self.assertRaises(ProtectedError):
            self.categoria.delete()

        # A categoria continua no banco.
        self.assertTrue(
            Categoria.objects.filter(pk=self.categoria.pk).exists()
        )

    def test_nao_exclui_conta_com_transacao(self):
        with self.assertRaises(ProtectedError):
            self.conta.delete()

        self.assertTrue(Conta.objects.filter(pk=self.conta.pk).exists())

    def test_exclui_categoria_sem_transacoes(self):
        categoria_livre = Categoria.objects.create(nome='Lazer')

        categoria_livre.delete()

        self.assertFalse(
            Categoria.objects.filter(pk=categoria_livre.pk).exists()
        )
