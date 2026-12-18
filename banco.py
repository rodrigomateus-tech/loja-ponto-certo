"""Conexão com o MySQL Server usando variáveis locais e pool de conexões.

Desenvolvido por Rodrigo Mateus, com auxílio do Professor Possidônio
da Firjan/Senai Maracanã.
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from mysql.connector import pooling

RAIZ = Path(__file__).resolve().parent
load_dotenv(RAIZ / ".env")

_pool_conexoes = None


def _obter_configuracao():
    usuario = os.getenv("MYSQL_USER")
    if not usuario:
        raise RuntimeError(
            "Variável MYSQL_USER não configurada. "
            "Verifique o arquivo .env usando o .env.example como base."
        )

    porta_texto = os.getenv("MYSQL_PORT", "3306")
    try:
        porta = int(porta_texto)
    except ValueError as erro:
        raise RuntimeError(f"MYSQL_PORT inválido no .env: {porta_texto}") from erro

    return {
        "host": os.getenv("MYSQL_HOST", "127.0.0.1"),
        "port": porta,
        "user": usuario,
        "password": os.getenv("MYSQL_PASSWORD", ""),
        "database": os.getenv("MYSQL_DATABASE", "loja_ponto_certo"),
        "connection_timeout": 5,
    }


def _obter_pool():
    global _pool_conexoes
    if _pool_conexoes is None:
        config = _obter_configuracao()
        tamanho_pool = int(os.getenv("MYSQL_POOL_SIZE", "5"))
        _pool_conexoes = pooling.MySQLConnectionPool(
            pool_name="ponto_certo_pool",
            pool_size=tamanho_pool,
            pool_reset_session=True,
            **config,
        )
    return _pool_conexoes


def conectar():
    return _obter_pool().get_connection()


def testar_conexao():
    conexao = conectar()
    try:
        cursor = conexao.cursor()
        try:
            cursor.execute("SELECT 1")
            cursor.fetchone()
            return True
        finally:
            cursor.close()
    finally:
        conexao.close()


if __name__ == "__main__":
    conectado = testar_conexao()
    print("MySQL conectado:", conectado)
