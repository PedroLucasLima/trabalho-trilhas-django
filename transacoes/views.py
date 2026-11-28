
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Sum
from rest_framework import status

from .models import Transacao
from .serializers import TransacaoSerializer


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

        if mes:
            queryset = queryset.filter(data__month=mes)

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

from rest_framework.decorators import api_view
from rest_framework.response import Response

@api_view(['GET'])
def listar_despesas(request):
    despesas = Transacao.objects.filter(tipo='despesa')
    serializer = TransacaoSerializer(despesas, many=True)
    return Response(serializer.data)
