from datetime import date
from decimal import Decimal

from django.db import IntegrityError, transaction
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Categoria, Conta, Orcamento, Transacao


class BaseTestCase(APITestCase):
    """Cria alguns dados comuns usados pelos testes."""

    def setUp(self):
        self.alimentacao = Categoria.objects.create(nome='Alimentação')
        self.salario = Categoria.objects.create(nome='Salário')
        self.conta = Conta.objects.create(
            nome='Conta Corrente', saldo_inicial=Decimal('100.00')
        )

    def criar_transacao(self, **extra):
        dados = {
            'descricao': 'Mercado',
            'valor': Decimal('50.00'),
            'tipo': 'despesa',
            'categoria': self.alimentacao,
            'conta': self.conta,
            'data': date(2026, 11, 10),
        }
        dados.update(extra)
        return Transacao.objects.create(**dados)

    def payload_transacao(self, **extra):
        dados = {
            'descricao': 'Mercado',
            'valor': '50.00',
            'tipo': 'despesa',
            'categoria': self.alimentacao.id,
            'conta': self.conta.id,
            'data': '2026-11-10',
            'pago': True,
        }
        dados.update(extra)
        return dados


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------

class ModelsTest(BaseTestCase):

    def test_str_dos_models(self):
        self.assertEqual(str(self.alimentacao), 'Alimentação')
        self.assertEqual(str(self.conta), 'Conta Corrente')
        orcamento = Orcamento.objects.create(
            categoria=self.alimentacao,
            mes=date(2026, 11, 1),
            valor_limite=Decimal('500.00'),
        )
        self.assertEqual(str(orcamento), 'Alimentação - 11/2026')
        self.assertEqual(str(self.criar_transacao()), 'Mercado')

    def test_nome_da_categoria_e_unico(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Categoria.objects.create(nome='Alimentação')

    def test_nome_da_conta_e_unico(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Conta.objects.create(nome='Conta Corrente')

    def test_orcamento_unico_por_categoria_e_mes(self):
        Orcamento.objects.create(
            categoria=self.alimentacao,
            mes=date(2026, 11, 1),
            valor_limite=Decimal('500.00'),
        )
        with self.assertRaises(IntegrityError), transaction.atomic():
            Orcamento.objects.create(
                categoria=self.alimentacao,
                mes=date(2026, 11, 1),
                valor_limite=Decimal('300.00'),
            )

    def test_orcamento_valor_limite_precisa_ser_positivo_no_banco(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Orcamento.objects.create(
                categoria=self.alimentacao,
                mes=date(2026, 11, 1),
                valor_limite=Decimal('0.00'),
            )

    def test_protect_impede_apagar_categoria_em_uso(self):
        from django.db.models import ProtectedError

        self.criar_transacao()
        with self.assertRaises(ProtectedError):
            self.alimentacao.delete()

    def test_cascade_apaga_orcamentos_junto_com_a_categoria(self):
        Orcamento.objects.create(
            categoria=self.salario,
            mes=date(2026, 11, 1),
            valor_limite=Decimal('100.00'),
        )
        self.salario.delete()
        self.assertEqual(Orcamento.objects.count(), 0)

    def test_related_names(self):
        self.criar_transacao()
        self.assertEqual(self.alimentacao.transacoes.count(), 1)
        self.assertEqual(self.conta.transacoes.count(), 1)
        self.assertEqual(self.alimentacao.orcamentos.count(), 0)


# ---------------------------------------------------------------------------
# API de transações (Entrega 1 + relacionamentos da Entrega 2)
# ---------------------------------------------------------------------------

class TransacaoAPITest(BaseTestCase):

    def test_listar(self):
        self.criar_transacao()
        resposta = self.client.get('/api/transacoes/')
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resposta.data), 1)

    def test_criar_devolve_as_chaves_estrangeiras(self):
        resposta = self.client.post(
            '/api/transacoes/', self.payload_transacao(), format='json'
        )
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resposta.data['categoria'], self.alimentacao.id)
        self.assertEqual(resposta.data['categoria_nome'], 'Alimentação')
        self.assertEqual(resposta.data['conta'], self.conta.id)
        self.assertEqual(resposta.data['conta_nome'], 'Conta Corrente')

    def test_categoria_inexistente_devolve_400(self):
        resposta = self.client.post(
            '/api/transacoes/',
            self.payload_transacao(categoria=9999),
            format='json',
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('9999', str(resposta.data['categoria'][0]))
        self.assertIn('não existe', str(resposta.data['categoria'][0]))

    def test_conta_inexistente_devolve_400(self):
        resposta = self.client.post(
            '/api/transacoes/',
            self.payload_transacao(conta=9999),
            format='json',
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('não existe', str(resposta.data['conta'][0]))

    def test_categoria_e_conta_sao_obrigatorias(self):
        dados = self.payload_transacao()
        del dados['categoria']
        del dados['conta']
        resposta = self.client.post('/api/transacoes/', dados, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('categoria', resposta.data)
        self.assertIn('conta', resposta.data)

    def test_categoria_com_tipo_errado_devolve_400(self):
        resposta = self.client.post(
            '/api/transacoes/',
            self.payload_transacao(categoria='abc'),
            format='json',
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('número inteiro', str(resposta.data['categoria'][0]))

    def test_valor_deve_ser_maior_que_zero(self):
        resposta = self.client.post(
            '/api/transacoes/',
            self.payload_transacao(valor='0'),
            format='json',
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('valor', resposta.data)

    def test_descricao_precisa_de_3_caracteres(self):
        resposta = self.client.post(
            '/api/transacoes/',
            self.payload_transacao(descricao='ab'),
            format='json',
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('descricao', resposta.data)

    def test_data_invalida_devolve_400(self):
        resposta = self.client.post(
            '/api/transacoes/',
            self.payload_transacao(data='10/11/2026'),
            format='json',
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('data', resposta.data)

    def test_consultar_atualizar_e_apagar(self):
        transacao = self.criar_transacao()
        url = f'/api/transacoes/{transacao.id}/'

        self.assertEqual(self.client.get(url).status_code, 200)

        resposta = self.client.patch(url, {'pago': True}, format='json')
        self.assertEqual(resposta.status_code, 200)
        self.assertTrue(resposta.data['pago'])

        resposta = self.client.put(
            url, self.payload_transacao(descricao='Feira'), format='json'
        )
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.data['descricao'], 'Feira')

        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(Transacao.objects.count(), 0)

    def test_filtros_na_query_nao_afetam_consulta_por_id(self):
        transacao = self.criar_transacao(tipo='despesa')
        url = f'/api/transacoes/{transacao.id}/?tipo=receita&categoria=9999'
        resposta = self.client.get(url)
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data['id'], transacao.id)

    def test_transacao_inexistente_devolve_404(self):
        self.assertEqual(self.client.get('/api/transacoes/9999/').status_code, 404)

    def test_metodo_nao_permitido_devolve_405(self):
        self.assertEqual(self.client.put('/api/transacoes/').status_code, 405)
        self.assertEqual(self.client.delete('/api/transacoes/').status_code, 405)
        self.assertEqual(self.client.post('/api/transacoes/saldo/').status_code, 405)

    # ---- filtros ----

    def test_filtro_por_categoria_usa_o_id(self):
        self.criar_transacao()
        self.criar_transacao(
            descricao='Pagamento', tipo='receita', categoria=self.salario
        )
        resposta = self.client.get(
            f'/api/transacoes/?categoria={self.alimentacao.id}'
        )
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(len(resposta.data), 1)
        self.assertEqual(resposta.data[0]['categoria'], self.alimentacao.id)

    def test_filtro_por_categoria_invalida_devolve_400(self):
        resposta = self.client.get('/api/transacoes/?categoria=abc')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('categoria', resposta.data)

    def test_filtro_por_conta(self):
        outra = Conta.objects.create(nome='Carteira', tipo='carteira')
        self.criar_transacao()
        self.criar_transacao(descricao='Lanche', conta=outra)
        resposta = self.client.get(f'/api/transacoes/?conta={outra.id}')
        self.assertEqual(len(resposta.data), 1)
        self.assertEqual(resposta.data[0]['conta'], outra.id)

    def test_filtro_por_tipo(self):
        self.criar_transacao()
        self.criar_transacao(
            descricao='Pagamento', tipo='receita', categoria=self.salario
        )
        resposta = self.client.get('/api/transacoes/?tipo=receita')
        self.assertEqual(len(resposta.data), 1)
        self.assertEqual(resposta.data[0]['tipo'], 'receita')

    def test_filtro_por_tipo_invalido_devolve_400(self):
        resposta = self.client.get('/api/transacoes/?tipo=entrada')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('tipo', resposta.data)

    def test_filtro_por_mes(self):
        self.criar_transacao()
        self.criar_transacao(descricao='Outubro', data=date(2026, 10, 5))
        resposta = self.client.get('/api/transacoes/?mes=2026-11')
        self.assertEqual(len(resposta.data), 1)

    def test_filtro_por_mes_invalido_devolve_400(self):
        for valor in ('2026-13', '11-2026', 'novembro', ''):
            resposta = self.client.get(f'/api/transacoes/?mes={valor}')
            self.assertEqual(resposta.status_code, 400, valor)

    # ---- ações extras ----

    def test_saldo(self):
        self.criar_transacao(valor=Decimal('200.00'))
        self.criar_transacao(
            descricao='Pagamento',
            tipo='receita',
            valor=Decimal('1000.00'),
            categoria=self.salario,
        )
        resposta = self.client.get('/api/transacoes/saldo/')
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(Decimal(str(resposta.data['total_receitas'])), 1000)
        self.assertEqual(Decimal(str(resposta.data['total_despesas'])), 200)
        self.assertEqual(Decimal(str(resposta.data['saldo'])), 800)

    def test_saldo_respeita_os_filtros_da_query(self):
        self.criar_transacao(
            valor=Decimal('120.00'), data=date(2026, 11, 10)
        )
        self.criar_transacao(
            descricao='Outra despesa',
            valor=Decimal('900.00'),
            data=date(2026, 10, 5),
        )
        self.criar_transacao(
            descricao='Pagamento',
            tipo='receita',
            valor=Decimal('300.00'),
            categoria=self.salario,
            data=date(2026, 11, 12),
        )

        resposta = self.client.get(
            f'/api/transacoes/saldo/?mes=2026-11&categoria={self.alimentacao.id}'
        )
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(Decimal(str(resposta.data['total_receitas'])), 0)
        self.assertEqual(Decimal(str(resposta.data['total_despesas'])), 120)
        self.assertEqual(Decimal(str(resposta.data['saldo'])), -120)

    def test_saldo_rejeita_tipo_invalido(self):
        resposta = self.client.get('/api/transacoes/saldo/?tipo=entrada')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('tipo', resposta.data)

    def test_listar_despesas(self):
        self.criar_transacao()
        self.criar_transacao(
            descricao='Pagamento', tipo='receita', categoria=self.salario
        )
        resposta = self.client.get('/api/despesas/')
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(len(resposta.data), 1)


# ---------------------------------------------------------------------------
# API das novas entidades
# ---------------------------------------------------------------------------

class CategoriaAPITest(BaseTestCase):

    def test_crud(self):
        resposta = self.client.post(
            '/api/categorias/',
            {'nome': 'Transporte', 'descricao': 'Ônibus e app', 'cor': '#FF8800'},
            format='json',
        )
        self.assertEqual(resposta.status_code, 201)
        url = f"/api/categorias/{resposta.data['id']}/"

        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(
            self.client.patch(url, {'ativa': False}, format='json').status_code,
            200,
        )
        self.assertEqual(self.client.delete(url).status_code, 204)

    def test_nome_duplicado_devolve_400(self):
        resposta = self.client.post(
            '/api/categorias/', {'nome': 'Alimentação'}, format='json'
        )
        self.assertEqual(resposta.status_code, 400)
        self.assertIn('Já existe', str(resposta.data['nome'][0]))

    def test_cor_invalida_devolve_400(self):
        resposta = self.client.post(
            '/api/categorias/',
            {'nome': 'Lazer', 'cor': 'vermelho'},
            format='json',
        )
        self.assertEqual(resposta.status_code, 400)
        self.assertIn('cor', resposta.data)

    def test_apagar_categoria_em_uso_devolve_409(self):
        self.criar_transacao()
        resposta = self.client.delete(f'/api/categorias/{self.alimentacao.id}/')
        self.assertEqual(resposta.status_code, status.HTTP_409_CONFLICT)
        self.assertIn('em uso', resposta.data['detail'])
        self.assertTrue(Categoria.objects.filter(pk=self.alimentacao.id).exists())

    def test_apagar_categoria_sem_uso_devolve_204(self):
        resposta = self.client.delete(f'/api/categorias/{self.salario.id}/')
        self.assertEqual(resposta.status_code, 204)

    def test_categoria_inexistente_devolve_404(self):
        self.assertEqual(self.client.get('/api/categorias/9999/').status_code, 404)


class ContaAPITest(BaseTestCase):

    def test_crud(self):
        resposta = self.client.post(
            '/api/contas/',
            {
                'nome': 'Poupança Caixa',
                'tipo': 'poupanca',
                'banco': 'Caixa',
                'saldo_inicial': '500.00',
            },
            format='json',
        )
        self.assertEqual(resposta.status_code, 201)
        url = f"/api/contas/{resposta.data['id']}/"
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.delete(url).status_code, 204)

    def test_tipo_invalido_devolve_400(self):
        resposta = self.client.post(
            '/api/contas/', {'nome': 'Conta X', 'tipo': 'invalido'}, format='json'
        )
        self.assertEqual(resposta.status_code, 400)

    def test_apagar_conta_em_uso_devolve_409(self):
        self.criar_transacao()
        resposta = self.client.delete(f'/api/contas/{self.conta.id}/')
        self.assertEqual(resposta.status_code, status.HTTP_409_CONFLICT)
        self.assertIn('em uso', resposta.data['detail'])

    def test_saldo_da_conta(self):
        self.criar_transacao(valor=Decimal('30.00'))
        self.criar_transacao(
            descricao='Pagamento',
            tipo='receita',
            valor=Decimal('200.00'),
            categoria=self.salario,
        )
        resposta = self.client.get(f'/api/contas/{self.conta.id}/saldo/')
        self.assertEqual(resposta.status_code, 200)
        # 100 (inicial) + 200 (receita) - 30 (despesa)
        self.assertEqual(Decimal(str(resposta.data['saldo_atual'])), 270)


class OrcamentoAPITest(BaseTestCase):

    def payload(self, **extra):
        dados = {
            'categoria': self.alimentacao.id,
            'mes': '2026-11-01',
            'valor_limite': '600.00',
        }
        dados.update(extra)
        return dados

    def test_criar_e_listar(self):
        resposta = self.client.post('/api/orcamentos/', self.payload(), format='json')
        self.assertEqual(resposta.status_code, 201)
        self.assertEqual(resposta.data['categoria_nome'], 'Alimentação')
        self.assertEqual(len(self.client.get('/api/orcamentos/').data), 1)

    def test_categoria_inexistente_devolve_400(self):
        resposta = self.client.post(
            '/api/orcamentos/', self.payload(categoria=9999), format='json'
        )
        self.assertEqual(resposta.status_code, 400)
        self.assertIn('não existe', str(resposta.data['categoria'][0]))

    def test_mes_precisa_ser_dia_1(self):
        resposta = self.client.post(
            '/api/orcamentos/', self.payload(mes='2026-11-15'), format='json'
        )
        self.assertEqual(resposta.status_code, 400)
        self.assertIn('mes', resposta.data)

    def test_valor_limite_precisa_ser_positivo(self):
        resposta = self.client.post(
            '/api/orcamentos/', self.payload(valor_limite='-5'), format='json'
        )
        self.assertEqual(resposta.status_code, 400)
        self.assertIn('valor_limite', resposta.data)

    def test_orcamento_duplicado_devolve_400(self):
        self.client.post('/api/orcamentos/', self.payload(), format='json')
        resposta = self.client.post('/api/orcamentos/', self.payload(), format='json')
        self.assertEqual(resposta.status_code, 400)
        self.assertIn('Já existe um orçamento', str(resposta.data))

    def test_filtros(self):
        Orcamento.objects.create(
            categoria=self.alimentacao, mes=date(2026, 11, 1),
            valor_limite=Decimal('600'),
        )
        Orcamento.objects.create(
            categoria=self.salario, mes=date(2026, 10, 1),
            valor_limite=Decimal('100'),
        )
        por_categoria = self.client.get(
            f'/api/orcamentos/?categoria={self.salario.id}'
        )
        self.assertEqual(len(por_categoria.data), 1)
        por_mes = self.client.get('/api/orcamentos/?mes=2026-11')
        self.assertEqual(len(por_mes.data), 1)
        self.assertEqual(self.client.get('/api/orcamentos/?mes=xx').status_code, 400)


class ResumoAPITest(BaseTestCase):

    def test_resumo_por_categoria(self):
        self.criar_transacao(valor=Decimal('120.00'))
        self.criar_transacao(descricao='Feira', valor=Decimal('30.00'))
        self.criar_transacao(
            descricao='Pagamento', tipo='receita',
            valor=Decimal('900.00'), categoria=self.salario,
        )
        resposta = self.client.get('/api/resumo/')
        self.assertEqual(resposta.status_code, 200)

        por_nome = {c['categoria_nome']: c for c in resposta.data['categorias']}
        alimentacao = por_nome['Alimentação']
        self.assertEqual(alimentacao['quantidade_transacoes'], 2)
        self.assertEqual(Decimal(str(alimentacao['total_despesas'])), 150)
        self.assertEqual(Decimal(str(por_nome['Salário']['total_receitas'])), 900)

    def test_resumo_do_mes_compara_com_o_orcamento(self):
        Orcamento.objects.create(
            categoria=self.alimentacao, mes=date(2026, 11, 1),
            valor_limite=Decimal('100.00'),
        )
        self.criar_transacao(valor=Decimal('150.00'))
        self.criar_transacao(
            descricao='Outubro', valor=Decimal('999.00'), data=date(2026, 10, 3)
        )
        resposta = self.client.get('/api/resumo/?mes=2026-11')
        self.assertEqual(resposta.status_code, 200)

        por_nome = {c['categoria_nome']: c for c in resposta.data['categorias']}
        alimentacao = por_nome['Alimentação']
        self.assertEqual(Decimal(str(alimentacao['total_despesas'])), 150)
        self.assertTrue(alimentacao['orcamento_estourado'])
        self.assertIsNone(por_nome['Salário']['orcamento_limite'])

    def test_resumo_com_mes_invalido_devolve_400(self):
        self.assertEqual(self.client.get('/api/resumo/?mes=abc').status_code, 400)
