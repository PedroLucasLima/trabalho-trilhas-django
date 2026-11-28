
from django.db import models


class Transacao(models.Model):

    TIPOS = [
        ('receita', 'Receita'),
        ('despesa', 'Despesa'),
    ]

    descricao = models.CharField(max_length=150)
    valor = models.DecimalField(max_digits=10, decimal_places=2)
    tipo = models.CharField(max_length=10, choices=TIPOS)
    categoria = models.CharField(max_length=100)
    data = models.DateField()
    pago = models.BooleanField(default=False)

    def __str__(self):
        return self.descricao

    class Meta:
        ordering = ['-data']
        verbose_name = 'Transação'
        verbose_name_plural = 'Transações'
