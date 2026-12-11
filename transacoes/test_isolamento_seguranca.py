from decimal import Decimal
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase
from transacoes.models import Categoria, Conta


class IsolamentoSegurancaTestCase(APITestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(username="usuario_a", password="123")
        self.user_b = User.objects.create_user(username="usuario_b", password="123")
        self.cat_a = Categoria.objects.create(
            usuario=self.user_a, nome="Investimentos", tipo="receita"
        )
        self.conta_a = Conta.objects.create(
            usuario=self.user_a, nome="Conta A", tipo="corrente", saldo_inicial=Decimal("500.00")
        )

    def test_usuario_nao_acessa_categoria_de_outro_usuario(self):
        self.client.force_authenticate(user=self.user_b)
        response = self.client.get(f"/api/categorias/{self.cat_a.id}/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

def test_usuario_nao_acessa_conta_de_outro_usuario(self):
        self.client.force_authenticate(user=self.user_b)
        response = self.client.get(f"/api/contas/{self.conta_a.id}/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        def test_bloqueia_acesso_sem_autenticacao_novos_endpoints(self):
        self.client.force_authenticate(user=None)
        self.assertEqual(self.client.get("/api/categorias/").status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(self.client.get("/api/contas/").status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(self.client.get("/api/orcamentos/").status_code, status.HTTP_401_UNAUTHORIZED)