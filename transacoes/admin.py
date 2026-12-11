from django.contrib import admin

from .models import Categoria, Conta, Orcamento, Transacao


class TransacaoInline(admin.TabularInline):
    """Mostra as transações dentro da página da categoria/conta (somente leitura)."""
    model = Transacao
    extra = 0
    can_delete = False
    show_change_link = True
    fields = ('descricao', 'valor', 'tipo', 'data', 'pago')
    readonly_fields = fields

    def has_add_permission(self, request, obj=None):
        return False


class OrcamentoInline(admin.TabularInline):
    model = Orcamento
    extra = 0


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nome', 'descricao', 'cor', 'ativa', 'criada_em')
    list_filter = ('ativa',)
    search_fields = ('nome', 'descricao')
    inlines = [OrcamentoInline, TransacaoInline]


@admin.register(Conta)
class ContaAdmin(admin.ModelAdmin):
    list_display = ('nome', 'tipo', 'banco', 'saldo_inicial', 'ativa')
    list_filter = ('tipo', 'ativa')
    search_fields = ('nome', 'banco')
    inlines = [TransacaoInline]


@admin.register(Orcamento)
class OrcamentoAdmin(admin.ModelAdmin):
    list_display = ('categoria', 'mes', 'valor_limite', 'ativo')
    list_filter = ('ativo', 'mes', 'categoria')
    search_fields = ('categoria__nome', 'observacao')


@admin.register(Transacao)
class TransacaoAdmin(admin.ModelAdmin):
    list_display = (
        'descricao',
        'valor',
        'tipo',
        'categoria',
        'conta',
        'data',
        'pago',
    )

    list_filter = ('tipo', 'categoria', 'conta', 'pago')

    search_fields = ('descricao', 'categoria__nome', 'conta__nome')
