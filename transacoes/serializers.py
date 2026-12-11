import re

from rest_framework import serializers
from rest_framework.validators import UniqueTogetherValidator, UniqueValidator

from .models import Categoria, Conta, Orcamento, Transacao


def mensagens_chave_estrangeira(nome, artigo='a'):
    """Mensagens de erro claras para campos de chave estrangeira."""
    return {
        'required': f'Informe {artigo} {nome}.',
        'null': f'{artigo.upper()} {nome} não pode ser nula.',
        'does_not_exist': (
            f'{nome.capitalize()} com id {{pk_value}} não existe.'
        ),
        'incorrect_type': (
            f'O id d{artigo} {nome} deve ser um número inteiro.'
        ),
    }


class CategoriaSerializer(serializers.ModelSerializer):

    class Meta:
        model = Categoria
        fields = ['id', 'nome', 'descricao', 'cor', 'ativa', 'criada_em']
        read_only_fields = ['id', 'criada_em']
        extra_kwargs = {
            'nome': {
                'validators': [
                    UniqueValidator(
                        queryset=Categoria.objects.all(),
                        message='Já existe uma categoria com este nome.',
                    )
                ],
            },
        }

    def validate_nome(self, value):
        value = value.strip()
        if len(value) < 3:
            raise serializers.ValidationError(
                'O nome da categoria deve ter pelo menos 3 caracteres.'
            )
        return value

    def validate_cor(self, value):
        if re.fullmatch(r'#[0-9A-Fa-f]{6}', value) is None:
            raise serializers.ValidationError(
                'Informe a cor em hexadecimal. Exemplo: #FF8800.'
            )
        return value


class ContaSerializer(serializers.ModelSerializer):

    class Meta:
        model = Conta
        fields = ['id', 'nome', 'tipo', 'banco', 'saldo_inicial', 'ativa']
        read_only_fields = ['id']
        extra_kwargs = {
            'nome': {
                'validators': [
                    UniqueValidator(
                        queryset=Conta.objects.all(),
                        message='Já existe uma conta com este nome.',
                    )
                ],
            },
        }

    def validate_nome(self, value):
        value = value.strip()
        if len(value) < 3:
            raise serializers.ValidationError(
                'O nome da conta deve ter pelo menos 3 caracteres.'
            )
        return value


class OrcamentoSerializer(serializers.ModelSerializer):
    categoria_nome = serializers.CharField(
        source='categoria.nome', read_only=True
    )

    class Meta:
        model = Orcamento
        fields = [
            'id',
            'categoria',
            'categoria_nome',
            'mes',
            'valor_limite',
            'observacao',
            'ativo',
        ]
        read_only_fields = ['id', 'categoria_nome']
        extra_kwargs = {
            'categoria': {
                'error_messages': mensagens_chave_estrangeira('categoria'),
            },
            'mes': {
                'error_messages': {
                    'invalid': 'Informe uma data válida no formato AAAA-MM-DD.',
                    'required': 'Informe o mês do orçamento.',
                },
            },
        }
        validators = [
            UniqueTogetherValidator(
                queryset=Orcamento.objects.all(),
                fields=['categoria', 'mes'],
                message='Já existe um orçamento para esta categoria neste mês.',
            )
        ]

    def validate_mes(self, value):
        if value.day != 1:
            raise serializers.ValidationError(
                'Informe o primeiro dia do mês. Exemplo: 2026-11-01.'
            )
        return value

    def validate_valor_limite(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                'O valor limite deve ser maior que zero.'
            )
        return value


class TransacaoSerializer(serializers.ModelSerializer):
    categoria_nome = serializers.CharField(
        source='categoria.nome', read_only=True
    )
    conta_nome = serializers.CharField(source='conta.nome', read_only=True)

    class Meta:
        model = Transacao

        fields = [
            'id',
            'descricao',
            'valor',
            'tipo',
            'categoria',
            'categoria_nome',
            'conta',
            'conta_nome',
            'data',
            'pago',
        ]

        read_only_fields = ['id', 'categoria_nome', 'conta_nome']

        extra_kwargs = {
            'data': {
                'error_messages': {
                    'invalid': 'Informe uma data válida no formato AAAA-MM-DD.',
                    'required': 'Informe a data da transação.',
                    'null': 'A data da transação não pode ser nula.',
                },
            },
            'categoria': {
                'error_messages': mensagens_chave_estrangeira('categoria'),
            },
            'conta': {
                'error_messages': mensagens_chave_estrangeira('conta'),
            },
        }

    def validate_valor(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "O valor deve ser maior que zero."
            )
        return value

    def validate_descricao(self, value):
        if len(value.strip()) < 3:
            raise serializers.ValidationError(
                "A descrição deve ter pelo menos 3 caracteres."
            )
        return value
