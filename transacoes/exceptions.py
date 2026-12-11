from django.db.models import ProtectedError, RestrictedError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler


def tratar_excecao(exc, context):
    """Handler de erros da API.

    Quando alguém tenta apagar um registro que ainda é usado por outro
    (relação PROTECT/RESTRICT), o banco recusa a exclusão. Sem este tratamento
    o Django devolveria 500; aqui devolvemos 409 com uma mensagem clara.
    """
    if isinstance(exc, (ProtectedError, RestrictedError)):
        objetos = getattr(exc, 'protected_objects', None) or getattr(
            exc, 'restricted_objects', []
        )
        total = len(objetos)
        nome = (
            str(next(iter(objetos))._meta.verbose_name_plural).lower()
            if total else 'registros'
        )
        return Response(
            {
                'detail': (
                    'Não é possível apagar este registro porque ele está em '
                    f'uso por {total} {nome}. '
                    'Remova ou altere esses registros antes de apagá-lo.'
                )
            },
            status=status.HTTP_409_CONFLICT,
        )

    return exception_handler(exc, context)
