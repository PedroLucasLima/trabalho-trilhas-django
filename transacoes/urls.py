# Rotas da API de finanças pessoais
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    CategoriaViewSet,
    ContaViewSet,
    OrcamentoViewSet,
    TransacaoViewSet,
    listar_despesas,
    resumo_por_categoria,
)

router = DefaultRouter()
router.register(r'transacoes', TransacaoViewSet, basename='transacao')
router.register(r'categorias', CategoriaViewSet, basename='categoria')
router.register(r'contas', ContaViewSet, basename='conta')
router.register(r'orcamentos', OrcamentoViewSet, basename='orcamento')

urlpatterns = [
    path('', include(router.urls)),
    path('despesas/', listar_despesas),
    path('resumo/', resumo_por_categoria),
]
