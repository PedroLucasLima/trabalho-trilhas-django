from rest_framework import status
from rest_framework.test import APITestCase

from .models import Categoria, Conta, Orcamento


class FluxoCompletoAPITests(APITestCase):
    def criar_categoria(self):
        return self.client.post(
            '/api/categorias/',
            {
                'nome': 'Alimentacao',
                'descricao': 'Despesas com alimentos',
                'cor': '#FF8800',
                'ativa': True,
            },
            format='json',
        )

    def criar_conta(self):
        return self.client.post(
            '/api/contas/',
            {
                'nome': 'Conta principal',
                'tipo': 'corrente',
                'banco': 'Banco exemplo',
                'saldo_inicial': '1000.00',
                'ativa': True,
            },
            format='json',
        )

    def test_criar_categoria(self):
        resposta = self.criar_categoria()

        self.assertEqual(
            resposta.status_code,
            status.HTTP_201_CREATED,
            resposta.data,
        )
        self.assertTrue(
            Categoria.objects.filter(
                pk=resposta.data['id'],
                nome='Alimentacao',
            ).exists()
        )

    def test_criar_conta(self):
        resposta = self.criar_conta()

        self.assertEqual(
            resposta.status_code,
            status.HTTP_201_CREATED,
            resposta.data,
        )
        self.assertTrue(
            Conta.objects.filter(
                pk=resposta.data['id'],
                nome='Conta principal',
            ).exists()
        )

    def test_criar_orcamento_mensal(self):
        categoria = self.criar_categoria()
        self.assertEqual(
            categoria.status_code,
            status.HTTP_201_CREATED,
            categoria.data,
        )

        resposta = self.client.post(
            '/api/orcamentos/',
            {
                'categoria': categoria.data['id'],
                'mes': '2026-12-01',
                'valor_limite': '800.00',
                'observacao': 'Limite mensal de alimentacao',
                'ativo': True,
            },
            format='json',
        )

        self.assertEqual(
            resposta.status_code,
            status.HTTP_201_CREATED,
            resposta.data,
        )

        orcamento = Orcamento.objects.get(pk=resposta.data['id'])
        self.assertEqual(
            orcamento.categoria_id,
            categoria.data['id'],
        )
        self.assertEqual(orcamento.mes.isoformat(), '2026-12-01')
        