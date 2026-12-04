
from rest_framework import serializers
from .models import Transacao


class TransacaoSerializer(serializers.ModelSerializer):

    class Meta:
        model = Transacao

        fields = [
            'id',
            'descricao',
            'valor',
            'tipo',
            'categoria',
            'data',
            'pago',
        ]

        read_only_fields = ['id']

        extra_kwargs = {
            'data': {
                'error_messages': {
                    'invalid': 'Informe uma data válida no formato AAAA-MM-DD.',
                    'required': 'Informe a data da transação.',
                    'null': 'A data da transação não pode ser nula.',
                },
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

    def validate_categoria(self, value):
        if len(value.strip()) < 3:
            raise serializers.ValidationError(
                "A categoria deve ter pelo menos 3 caracteres."
            )
        return value
