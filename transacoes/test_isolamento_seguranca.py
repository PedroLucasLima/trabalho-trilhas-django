from decimal import Decimal
from rest_framework import status
from rest_framework.test import APITestCase
from transacoes.models import Categoria, Conta


class IntegridadeSegurancaTestCase(APITestCase):
    def setUp(self):
        self.categoria = Categoria.objects.create(
            nome="Investimentos", descricao="Aplicacoes financeiras", cor="#00AA55"
        )
        self.conta = Conta.objects.create(
            nome="Conta Principal", tipo="corrente", banco="Banco do Brasil", saldo_inicial=Decimal("500.00")
        )

    def test_nao_permite_categoria_com_nome_duplicado(self):
        response = self.client.post(
            "/api/categorias/",
            {"nome": "Investimentos", "descricao": "Duplicada"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_nao_permite_conta_com_nome_duplicado(self):
        response = self.client.post(
            "/api/contas/",
            {"nome": "Conta Principal", "tipo": "corrente", "saldo_inicial": "100.00"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_nao_permite_orcamento_com_valor_limite_zero_ou_negativo(self):
        response = self.client.post(
            "/api/orcamentos/",
            {
                "categoria": self.categoria.id,
                "mes": "2026-12-01",
                "valor_limite": "0.00",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)