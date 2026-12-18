"""API REST da Loja Ponto Certo com FastAPI e MySQL.

Desenvolvido por Rodrigo Mateus, com auxílio do Professor Possidônio
da Firjan/Senai Maracanã.
"""

from decimal import Decimal
import logging
import os
from pathlib import Path
from typing import Literal, Optional

from fastapi import Depends, FastAPI, HTTPException, Query, Request, status
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
import mysql.connector
from pydantic import BaseModel, Field, field_validator

from categoria import Categoria
from estoque_service import EstoqueService, criar_estoque_demo
from produto import Produto
from repositorio import RepositorioEstoque
from repositorio_mysql import RepositorioMySQL

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("loja_ponto_certo")

LIMITE_ESTOQUE_BAIXO = 5
MODO_DEMO = os.getenv("MODO_DEMO", "").strip().lower() in {"1", "true", "sim", "yes"}

app = FastAPI(
    title="Loja Ponto Certo",
    description=(
        "API de cadastro de produtos, categorias e controle de estoque. "
        "Desenvolvido por Rodrigo Mateus, com auxílio do Professor Possidônio "
        "da Firjan/Senai Maracanã."
    ),
    version="2.0.0",
)


class ProdutoDados(BaseModel):
    nome: str
    preco: Decimal = Field(gt=0)
    quantidade: int = Field(ge=0)
    categoria_codigo: int = Field(gt=0)

    @field_validator("nome")
    @classmethod
    def validar_nome(cls, valor: str) -> str:
        nome = valor.strip()
        if len(nome) < 2:
            raise ValueError("Nome precisa de pelo menos 2 caracteres")
        return nome


class ProdutoAtualizacao(ProdutoDados):
    pass


class ProdutoEntrada(ProdutoDados):
    codigo: int = Field(gt=0)


class ProdutoResposta(BaseModel):
    codigo: int
    nome: str
    preco: float
    quantidade: int
    categoria: str
    categoria_codigo: int
    estoque_baixo: bool
    valor_total: float


class MovimentacaoEntrada(BaseModel):
    tipo: Literal["entrada", "saida"]
    quantidade: int = Field(gt=0)


class CategoriaDados(BaseModel):
    nome: str

    @field_validator("nome")
    @classmethod
    def validar_nome(cls, valor: str) -> str:
        nome = valor.strip()
        if len(nome) < 2:
            raise ValueError("Nome da categoria precisa de pelo menos 2 caracteres")
        return nome


class CategoriaEntrada(CategoriaDados):
    codigo: int = Field(gt=0)


class CategoriaResposta(BaseModel):
    codigo: int
    nome: str


class ResumoEstoqueResposta(BaseModel):
    total_produtos: int
    total_unidades: int
    valor_total: float
    produtos_estoque_baixo: int


_repositorio_padrao: RepositorioEstoque = (
    criar_estoque_demo() if MODO_DEMO else RepositorioMySQL()
)


def obter_repositorio() -> RepositorioEstoque:
    return _repositorio_padrao


@app.exception_handler(mysql.connector.Error)
async def tratar_erro_mysql(request: Request, erro: mysql.connector.Error):
    logger.error("Erro no MySQL ao acessar %s: %s", request.url.path, erro)
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={
            "detail": (
                "Banco de dados indisponível no momento. "
                "Verifique se o MySQL está rodando e configurado corretamente."
            )
        },
    )


@app.exception_handler(RuntimeError)
async def tratar_erro_configuracao(request: Request, erro: RuntimeError):
    logger.error("Erro de configuração em %s: %s", request.url.path, erro)
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={"detail": str(erro)},
    )


def produto_para_dict(produto: Produto) -> dict:
    return {
        "codigo": produto.codigo,
        "nome": produto.nome,
        "preco": float(produto.preco),
        "quantidade": produto.quantidade,
        "categoria": produto.categoria.nome,
        "categoria_codigo": produto.categoria.codigo,
        "estoque_baixo": produto.estoque_baixo(LIMITE_ESTOQUE_BAIXO),
        "valor_total": float(produto.valor_total()),
    }


def categoria_para_dict(categoria: Categoria) -> dict:
    return {
        "codigo": categoria.codigo,
        "nome": categoria.nome,
    }


@app.get("/", include_in_schema=False)
def inicio():
    return RedirectResponse(url="/app/")


@app.get("/api")
def status_api():
    return {
        "mensagem": "Loja Ponto Certo online",
        "modo": "demo" if MODO_DEMO else "mysql",
        "interface": "/app/",
        "documentacao": "/docs",
    }


@app.get("/saude")
def verificar_saude(estoque: RepositorioEstoque = Depends(obter_repositorio)):
    modo_atual = "demo" if isinstance(estoque, EstoqueService) else "mysql"
    try:
        estoque.verificar_conexao()
    except (mysql.connector.Error, RuntimeError) as erro:
        logger.warning("Verificação de saúde falhou no banco: %s", erro)
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "erro",
                "sistema": "Ponto Certo",
                "banco": "indisponivel",
                "modo": modo_atual,
            },
        )
    return {
        "status": "ok",
        "sistema": "Ponto Certo",
        "banco": "memoria" if modo_atual == "demo" else "conectado",
        "modo": modo_atual,
    }


@app.post("/demo/resetar")
def resetar_demo():
    global _repositorio_padrao
    if not MODO_DEMO:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="A restauração de exemplo só fica disponível no modo demonstração.",
        )
    _repositorio_padrao = criar_estoque_demo()
    return {"mensagem": "Dados de demonstração restaurados com sucesso."}


@app.get("/sobre")
def sobre():
    return {
        "loja": "Loja Ponto Certo",
        "versao": "2.0",
        "desenvolvedor": "Rodrigo Mateus",
        "auxilio": "Professor Possidônio",
        "instituicao": "Firjan/Senai Maracanã",
        "curso": "Qualificação Profissional em Programação Back-End (180 horas)",
        "descricao": (
            "Desenvolvido por Rodrigo Mateus, com auxílio do Professor "
            "Possidônio da Firjan/Senai Maracanã, durante o Curso de "
            "Qualificação Profissional em Programação Back-End (180 horas)."
        ),
    }


@app.get("/produtos", response_model=list[ProdutoResposta])
def listar_produtos(
    busca: Optional[str] = Query(default=None, description="Busca por nome ou código"),
    categoria_codigo: Optional[int] = Query(default=None, gt=0),
    apenas_estoque_baixo: bool = Query(default=False),
    estoque: RepositorioEstoque = Depends(obter_repositorio),
):
    produtos = estoque.listar(
        busca=busca,
        categoria_codigo=categoria_codigo,
        apenas_estoque_baixo=apenas_estoque_baixo,
        limite_estoque_baixo=LIMITE_ESTOQUE_BAIXO,
    )
    return [produto_para_dict(produto) for produto in produtos]


@app.post(
    "/produtos",
    status_code=status.HTTP_201_CREATED,
    response_model=ProdutoResposta,
)
def cadastrar_produto(
    dados: ProdutoEntrada,
    estoque: RepositorioEstoque = Depends(obter_repositorio),
):
    try:
        categoria = estoque.buscar_categoria(dados.categoria_codigo)
    except ValueError as erro:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Categoria inválida",
        ) from erro

    if estoque.nome_ja_existe(dados.nome):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Nome já cadastrado",
        )

    try:
        novo = Produto(
            dados.nome,
            dados.preco,
            dados.quantidade,
            dados.codigo,
            categoria,
        )
    except ValueError as erro:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(erro),
        ) from erro

    try:
        estoque.cadastrar(novo)
    except ValueError as erro:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(erro),
        ) from erro

    return produto_para_dict(novo)


@app.get("/produtos/{codigo}", response_model=ProdutoResposta)
def buscar_produto(
    codigo: int,
    estoque: RepositorioEstoque = Depends(obter_repositorio),
):
    try:
        produto = estoque.buscar(codigo)
    except ValueError as erro:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(erro),
        ) from erro
    return produto_para_dict(produto)


@app.put("/produtos/{codigo}", response_model=ProdutoResposta)
def atualizar_produto(
    codigo: int,
    dados: ProdutoAtualizacao,
    estoque: RepositorioEstoque = Depends(obter_repositorio),
):
    try:
        estoque.buscar(codigo)
    except ValueError as erro:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(erro),
        ) from erro

    try:
        categoria = estoque.buscar_categoria(dados.categoria_codigo)
    except ValueError as erro:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Categoria inválida",
        ) from erro

    if estoque.nome_ja_existe(dados.nome, ignorar_codigo=codigo):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Nome já cadastrado",
        )

    try:
        atualizado = Produto(
            dados.nome,
            dados.preco,
            dados.quantidade,
            codigo,
            categoria,
        )
    except ValueError as erro:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(erro),
        ) from erro

    try:
        estoque.atualizar(atualizado)
    except ValueError as erro:
        codigo_http = (
            status.HTTP_404_NOT_FOUND
            if "não encontrado" in str(erro).lower()
            else status.HTTP_409_CONFLICT
        )
        raise HTTPException(status_code=codigo_http, detail=str(erro)) from erro

    return produto_para_dict(atualizado)


@app.post("/produtos/{codigo}/movimentacao", response_model=ProdutoResposta)
def movimentar_estoque(
    codigo: int,
    dados: MovimentacaoEntrada,
    estoque: RepositorioEstoque = Depends(obter_repositorio),
):
    try:
        produto = estoque.movimentar_estoque(
            codigo,
            dados.tipo,
            dados.quantidade,
        )
    except ValueError as erro:
        mensagem = str(erro)
        codigo_http = (
            status.HTTP_404_NOT_FOUND
            if "não encontrado" in mensagem.lower()
            else status.HTTP_400_BAD_REQUEST
        )
        raise HTTPException(status_code=codigo_http, detail=mensagem) from erro

    return produto_para_dict(produto)


@app.delete(
    "/produtos/{codigo}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def excluir_produto(
    codigo: int,
    estoque: RepositorioEstoque = Depends(obter_repositorio),
):
    try:
        estoque.remover(codigo)
    except ValueError as erro:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(erro),
        ) from erro


@app.get("/categorias", response_model=list[CategoriaResposta])
def listar_categorias(
    estoque: RepositorioEstoque = Depends(obter_repositorio),
):
    return [categoria_para_dict(c) for c in estoque.listar_categorias()]


@app.post(
    "/categorias",
    status_code=status.HTTP_201_CREATED,
    response_model=CategoriaResposta,
)
def cadastrar_categoria(
    dados: CategoriaEntrada,
    estoque: RepositorioEstoque = Depends(obter_repositorio),
):
    try:
        nova = Categoria(dados.codigo, dados.nome)
    except ValueError as erro:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(erro),
        ) from erro

    try:
        estoque.cadastrar_categoria(nova)
    except ValueError as erro:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(erro),
        ) from erro

    return categoria_para_dict(nova)


@app.put("/categorias/{codigo}", response_model=CategoriaResposta)
def atualizar_categoria(
    codigo: int,
    dados: CategoriaDados,
    estoque: RepositorioEstoque = Depends(obter_repositorio),
):
    try:
        atualizada = Categoria(codigo, dados.nome)
    except ValueError as erro:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(erro),
        ) from erro

    try:
        estoque.atualizar_categoria(atualizada)
    except ValueError as erro:
        mensagem = str(erro)
        codigo_http = (
            status.HTTP_404_NOT_FOUND
            if "não encontrada" in mensagem.lower()
            else status.HTTP_409_CONFLICT
        )
        raise HTTPException(status_code=codigo_http, detail=mensagem) from erro

    return categoria_para_dict(atualizada)


@app.delete(
    "/categorias/{codigo}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def excluir_categoria(
    codigo: int,
    estoque: RepositorioEstoque = Depends(obter_repositorio),
):
    try:
        estoque.remover_categoria(codigo)
    except ValueError as erro:
        mensagem = str(erro)
        codigo_http = (
            status.HTTP_404_NOT_FOUND
            if "não encontrada" in mensagem.lower()
            else status.HTTP_409_CONFLICT
        )
        raise HTTPException(status_code=codigo_http, detail=mensagem) from erro


@app.get("/resumo", response_model=ResumoEstoqueResposta)
def resumo_estoque(
    estoque: RepositorioEstoque = Depends(obter_repositorio),
):
    produtos = estoque.listar()
    valor_total = sum((p.valor_total() for p in produtos), Decimal("0.00"))
    estoque_baixo = sum(
        1 for p in produtos if p.estoque_baixo(LIMITE_ESTOQUE_BAIXO)
    )
    return {
        "total_produtos": len(produtos),
        "total_unidades": sum(p.quantidade for p in produtos),
        "valor_total": float(valor_total),
        "produtos_estoque_baixo": estoque_baixo,
    }


# Disponibilizar a pasta frontend na URL /app/
PASTA_FRONTEND = Path(__file__).resolve().parent.parent / "frontend"
app.mount(
    "/app",
    StaticFiles(directory=str(PASTA_FRONTEND), html=True),
    name="frontend",
)
