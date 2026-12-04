import re

from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from django.db.models import Sum

from .models import Transacao
from .serializers import TransacaoSerializer

#As views são responsáveis por receber e processar as requisições da API.
class TransacaoViewSet(viewsets.ModelViewSet):
    serializer_class = TransacaoSerializer

    def get_queryset(self):
        queryset = Transacao.objects.all()

        tipo = self.request.query_params.get('tipo')
        categoria = self.request.query_params.get('categoria')
        mes = self.request.query_params.get('mes')

        if tipo:
            queryset = queryset.filter(tipo=tipo)

        if categoria:
            queryset = queryset.filter(categoria__icontains=categoria)

        if mes is not None:
            try:
                if re.fullmatch(r'[0-9]{4}-[0-9]{2}', mes) is None:
                    raise ValueError

                partes = mes.split('-')
                ano = int(partes[0])
                numero_mes = int(partes[1])

                if ano < 1 or numero_mes < 1 or numero_mes > 12:
                    raise ValueError

            except ValueError:
                raise ValidationError({
                    'mes': 'Informe o mês no formato AAAA-MM. Exemplo: 2026-11.'
                })

            queryset = queryset.filter(
                data__year=ano,
                data__month=numero_mes
            )

        return queryset

    @action(detail=False, methods=['get'])
    def saldo(self, request):
        receitas = Transacao.objects.filter(
            tipo='receita'
        ).aggregate(total=Sum('valor'))['total'] or 0

        despesas = Transacao.objects.filter(
            tipo='despesa'
        ).aggregate(total=Sum('valor'))['total'] or 0

        saldo = receitas - despesas

        return Response({
            'total_receitas': receitas,
            'total_despesas': despesas,
            'saldo': saldo
        }, status=status.HTTP_200_OK)


@api_view(['GET'])
def listar_despesas(request):
    despesas = Transacao.objects.filter(tipo='despesa')
    serializer = TransacaoSerializer(despesas, many=True)
    return Response(serializer.data)
