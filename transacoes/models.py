from django.db import models


class Categoria(models.Model):
    """Classificação de uma transação (ex.: Alimentação, Salário, Transporte)."""

    nome = models.CharField(max_length=100, unique=True)
    descricao = models.CharField(max_length=255, blank=True)
    cor = models.CharField(
        max_length=7,
        default='#808080',
        help_text='Cor em hexadecimal, ex.: #FF8800',
    )
    ativa = models.BooleanField(default=True)
    criada_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nome

    class Meta:
        ordering = ['nome']
        verbose_name = 'Categoria'
        verbose_name_plural = 'Categorias'


class Conta(models.Model):
    """Onde o dinheiro está guardado (carteira, conta corrente, poupança...)."""

    TIPOS = [
        ('corrente', 'Conta corrente'),
        ('poupanca', 'Poupança'),
        ('carteira', 'Carteira'),
        ('cartao', 'Cartão de crédito'),
    ]

    nome = models.CharField(max_length=100, unique=True)
    tipo = models.CharField(max_length=10, choices=TIPOS, default='corrente')
    banco = models.CharField(max_length=100, blank=True)
    saldo_inicial = models.DecimalField(
        max_digits=12, decimal_places=2, default=0
    )
    ativa = models.BooleanField(default=True)

    def __str__(self):
        return self.nome

    class Meta:
        ordering = ['nome']
        verbose_name = 'Conta'
        verbose_name_plural = 'Contas'


class Orcamento(models.Model):
    """Limite de gastos de uma categoria em um determinado mês."""

    # CASCADE: um orçamento não faz sentido sem a categoria a que pertence.
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.CASCADE,
        related_name='orcamentos',
    )
    mes = models.DateField(
        help_text='Primeiro dia do mês de referência, ex.: 2026-11-01'
    )
    valor_limite = models.DecimalField(max_digits=10, decimal_places=2)
    observacao = models.CharField(max_length=255, blank=True)
    ativo = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.categoria} - {self.mes:%m/%Y}'

    class Meta:
        ordering = ['-mes', 'categoria__nome']
        verbose_name = 'Orçamento'
        verbose_name_plural = 'Orçamentos'
        constraints = [
            # Só pode existir um orçamento por categoria em cada mês.
            models.UniqueConstraint(
                fields=['categoria', 'mes'],
                name='orcamento_unico_por_categoria_e_mes',
            ),
            models.CheckConstraint(
                condition=models.Q(valor_limite__gt=0),
                name='orcamento_valor_limite_positivo',
            ),
        ]


class Transacao(models.Model):

    TIPOS = [
        ('receita', 'Receita'),
        ('despesa', 'Despesa'),
    ]

    descricao = models.CharField(max_length=150)
    valor = models.DecimalField(max_digits=10, decimal_places=2)
    tipo = models.CharField(max_length=10, choices=TIPOS)
    # PROTECT: não deixa apagar uma categoria/conta que ainda tem transações,
    # para não perder o histórico financeiro.
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name='transacoes',
    )
    conta = models.ForeignKey(
        Conta,
        on_delete=models.PROTECT,
        related_name='transacoes',
    )
    data = models.DateField()
    pago = models.BooleanField(default=False)

    def __str__(self):
        return self.descricao

    class Meta:
        ordering = ['-data']
        verbose_name = 'Transação'
        verbose_name_plural = 'Transações'
