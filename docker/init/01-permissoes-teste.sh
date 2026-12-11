#!/bin/bash
# Roda uma única vez, na criação do volume do MySQL.
#
# O usuário da aplicação (MYSQL_USER) NÃO é root e só enxerga o banco
# MYSQL_DATABASE. Para o "python manage.py test" funcionar, o Django precisa
# criar um banco temporário chamado test_<MYSQL_DATABASE>; por isso liberamos
# apenas bancos com prefixo "test_" para esse usuário.
set -e

mysql -uroot -p"${MYSQL_ROOT_PASSWORD}" <<SQL
GRANT ALL PRIVILEGES ON \`test\_%\`.* TO '${MYSQL_USER}'@'%';
FLUSH PRIVILEGES;
SQL
