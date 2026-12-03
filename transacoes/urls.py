# Rotas da API de transações e despesas
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import TransacaoViewSet, listar_despesas

router = DefaultRouter()
router.register(r'transacoes', TransacaoViewSet, basename='transacao')

urlpatterns = [
    path('', include(router.urls)),
    path('despesas/', listar_despesas),
]
