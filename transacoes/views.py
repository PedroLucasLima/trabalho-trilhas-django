import re
from datetime import date
from decimal import Decimal

from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from django.db.models import Count, Q, Sum

from .models import Categoria, Conta, Orcamento, Transacao
from .serializers import (
    CategoriaSerializer,
    ContaSerializer,
    OrcamentoSerializer,
    TransacaoSerializer,
)


# --------------------------------------------------------------------------
# Funções auxiliares para ler filtros da query string
# --------------------------------------------------------------------------

def ler_mes(valor):
    """Converte 'AAAA-MM' em (ano, mes). Levanta 400 se o formato for inválido."""
    try:
        if re.fullmatch(r'[0-9]{4}-[0-9]{2}', valor) is None:
            raise ValueError

        ano, numero_mes = (int(parte) for parte in valor.split('-'))

        if ano < 1 or numero_mes < 1 or numero_mes > 12:
            raise ValueError
    except ValueError:
        raise ValidationError({
            'mes': 'Informe o mês no formato AAAA-MM. Exemplo: 2026-11.'
        })

    return ano, numero_mes


def ler_id(valor, campo):
    """Converte o id recebido na query string. Levanta 400 se não for número."""
    if not valor.isdigit():
        raise ValidationError({
            campo: f'Informe o id numérico da {campo}. Exemplo: ?{campo}=1.'
        })
    return int(valor)


def dinheiro(valor):
    """Formata valores monetários como texto com 2 casas ('138.40').

    Igual ao que os serializers já devolvem, evitando erros de float.
    """
    return f'{Decimal(valor):.2f}'


def filtrar_por_mes(queryset, mes):
    ano, numero_mes = ler_mes(mes)
    return queryset.filter(data__year=ano, data__month=numero_mes)


def filtrar_transacoes(queryset, parametros):
    """Aplica e valida os filtros aceitos pela listagem e pelo saldo geral."""
    tipo = parametros.get('tipo')
    categoria = parametros.get('categoria')
    conta = parametros.get('conta')
    mes = parametros.get('mes')

    tipos_validos = dict(Transacao.TIPOS)
    if tipo is not None:
        if tipo not in tipos_validos:
            opcoes = ', '.join(tipos_validos.keys())
            raise ValidationError({
                'tipo': f'Valor inválido. Escolha uma das opções: {opcoes}.'
            })
        queryset = queryset.filter(tipo=tipo)

    if categoria:
        queryset = queryset.filter(
            categoria_id=ler_id(categoria, 'categoria')
        )

    if conta:
        queryset = queryset.filter(conta_id=ler_id(conta, 'conta'))

    if mes is not None:
        queryset = filtrar_por_mes(queryset, mes)

    return queryset


# --------------------------------------------------------------------------
# As views são responsáveis por receber e processar as requisições da API.
# --------------------------------------------------------------------------

class CategoriaViewSet(viewsets.ModelViewSet):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer


class ContaViewSet(viewsets.ModelViewSet):
    queryset = Conta.objects.all()
    serializer_class = ContaSerializer

    @action(detail=True, methods=['get'])
    def saldo(self, request, pk=None):
        """Saldo atual da conta: saldo inicial + receitas - despesas."""
        conta = self.get_object()

        totais = conta.transacoes.aggregate(
            receitas=Sum('valor', filter=Q(tipo='receita')),
            despesas=Sum('valor', filter=Q(tipo='despesa')),
        )
        receitas = totais['receitas'] or 0
        despesas = totais['despesas'] or 0

        return Response({
            'conta': conta.nome,
            'saldo_inicial': dinheiro(conta.saldo_inicial),
            'total_receitas': dinheiro(receitas),
            'total_despesas': dinheiro(despesas),
            'saldo_atual': dinheiro(conta.saldo_inicial + receitas - despesas),
        }, status=status.HTTP_200_OK)


class OrcamentoViewSet(viewsets.ModelViewSet):
    serializer_class = OrcamentoSerializer

    def get_queryset(self):
        queryset = Orcamento.objects.select_related('categoria')

        categoria = self.request.query_params.get('categoria')
        mes = self.request.query_params.get('mes')

        if categoria:
            queryset = queryset.filter(
                categoria_id=ler_id(categoria, 'categoria')
            )

        if mes is not None:
            ano, numero_mes = ler_mes(mes)
            queryset = queryset.filter(mes__year=ano, mes__month=numero_mes)

        return queryset


class TransacaoViewSet(viewsets.ModelViewSet):
    serializer_class = TransacaoSerializer

    def get_queryset(self):
        queryset = Transacao.objects.select_related('categoria', 'conta')

        # Query params filtram a listagem, mas não devem transformar uma
        # consulta por ID em 404 nem impedir PATCH/PUT/DELETE do registro.
        if self.action != 'list':
            return queryset

        return filtrar_transacoes(queryset, self.request.query_params)

    @action(detail=False, methods=['get'])
    def saldo(self, request):
        # O saldo usa exatamente os mesmos filtros e validações da listagem.
        queryset = filtrar_transacoes(
            Transacao.objects.all(), request.query_params
        )

        totais = queryset.aggregate(
            receitas=Sum('valor', filter=Q(tipo='receita')),
            despesas=Sum('valor', filter=Q(tipo='despesa')),
        )
        receitas = totais['receitas'] or 0
        despesas = totais['despesas'] or 0

        return Response({
            'total_receitas': dinheiro(receitas),
            'total_despesas': dinheiro(despesas),
            'saldo': dinheiro(receitas - despesas),
        }, status=status.HTTP_200_OK)


@api_view(['GET'])
def listar_despesas(request):
    despesas = Transacao.objects.select_related(
        'categoria', 'conta'
    ).filter(tipo='despesa')
    serializer = TransacaoSerializer(despesas, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def resumo_por_categoria(request):
    """Relatório por categoria (consulta agregada com annotate).

    Parâmetro opcional: ?mes=AAAA-MM. Quando informado, também compara o total
    gasto com o orçamento cadastrado para a categoria naquele mês.
    """
    mes = request.query_params.get('mes')

    filtro_mes = Q()
    orcamentos = {}

    if mes is not None:
        ano, numero_mes = ler_mes(mes)
        filtro_mes = Q(
            transacoes__data__year=ano, transacoes__data__month=numero_mes
        )
        orcamentos = {
            orcamento.categoria_id: orcamento.valor_limite
            for orcamento in Orcamento.objects.filter(
                mes=date(ano, numero_mes, 1), ativo=True
            )
        }

    categorias = Categoria.objects.annotate(
        quantidade=Count('transacoes', filter=filtro_mes),
        total_receitas=Sum(
            'transacoes__valor',
            filter=filtro_mes & Q(transacoes__tipo='receita'),
        ),
        total_despesas=Sum(
            'transacoes__valor',
            filter=filtro_mes & Q(transacoes__tipo='despesa'),
        ),
    ).order_by('-total_despesas', 'nome')

    resultado = []
    for categoria in categorias:
        receitas = categoria.total_receitas or 0
        despesas = categoria.total_despesas or 0

        item = {
            'categoria': categoria.id,
            'categoria_nome': categoria.nome,
            'quantidade_transacoes': categoria.quantidade,
            'total_receitas': dinheiro(receitas),
            'total_despesas': dinheiro(despesas),
        }

        if mes is not None:
            limite = orcamentos.get(categoria.id)
            item['orcamento_limite'] = (
                dinheiro(limite) if limite is not None else None
            )
            item['orcamento_estourado'] = (
                despesas > limite if limite is not None else None
            )

        resultado.append(item)

    return Response({'mes': mes, 'categorias': resultado})
