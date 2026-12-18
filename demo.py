"""Inicia a Loja Ponto Certo em modo demonstração, sem precisar do MySQL.

Desenvolvido por Rodrigo Mateus, com auxílio do Professor Possidônio
da Firjan/Senai Maracanã.
"""

import os
import threading
import webbrowser

import uvicorn

os.environ["MODO_DEMO"] = "1"


def abrir_navegador():
    webbrowser.open("http://127.0.0.1:8000/app/")


if __name__ == "__main__":
    print("Iniciando Loja Ponto Certo em modo demonstração...")
    print("Interface web: http://127.0.0.1:8000/app/")
    print("Documentação da API: http://127.0.0.1:8000/docs")
    print("Pressione Ctrl+C para encerrar.")
    threading.Timer(1.2, abrir_navegador).start()
    uvicorn.run("api.main:app", host="127.0.0.1", port=8000)
