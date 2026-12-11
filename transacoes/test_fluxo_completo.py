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