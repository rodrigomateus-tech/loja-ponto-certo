# Loja Ponto Certo

Desenvolvido por **Rodrigo Mateus**, com auxílio do **Professor Possidônio** da **Firjan/Senai Maracanã**.

Projeto construído durante o **Curso de Qualificação Profissional em Programação Back-End** (carga horária de **180 horas**), voltado para a construção e manutenção da estrutura de sistemas web e aplicações, passando por lógica de programação, estruturação de banco de dados e desenvolvimento de APIs para criar soluções tecnológicas robustas e eficientes.

Esse sistema nasceu como um exercício de terminal usando apenas listas e dicionários em memória. Ao longo das aulas, fui quebrando a cabeça com validações, conexão com banco de dados, erros de integridade, rotas REST e integração com o navegador até conseguir montar o projeto final que eu queria: uma aplicação completa de controle de estoque com **Python**, **FastAPI**, **MySQL** e interface web própria.

## Como testar a demonstração rapidamente

Você tem duas formas simples de mostrar ou testar o projeto mesmo sem configurar o MySQL:

### Opção 1: Demo direta no navegador (sem instalar nada)

Basta abrir o arquivo `demo.html` diretamente no navegador (ou publicar os arquivos estáticos no GitHub Pages). Ele já vem com categorias e produtos de exemplo salvos no navegador e permite testar cadastro, edição, exclusão, filtros, categorias e movimentação de estoque, além do botão **Restaurar exemplo** no topo.

### Opção 2: Demo rodando com a API FastAPI em memória

No PowerShell, dentro da pasta do projeto:

```powershell
python demo.py
```

Esse comando sobe o servidor FastAPI com dados de demonstração em memória e abre automaticamente a tela em `http://127.0.0.1:8000/app/`.

## O que o sistema faz

- Cadastro, edição, consulta e exclusão de **produtos** (com validação de código e nome únicos).
- Cadastro e exclusão de **categorias** direto no MySQL (impedindo excluir categorias que ainda possuem produtos vinculados).
- **Entrada e saída de estoque** com regra de negócio validando saldo suficiente e atualização segura no banco.
- **Busca e filtros** por nome, código, categoria e produtos com estoque baixo (até 5 unidades).
- **Barra de resumo** no topo da tela mostrando total de produtos, total de unidades, valor total em estoque e alerta de estoque baixo.
- **Cálculo financeiro com `Decimal`** para evitar problemas de arredondamento com `float`.
- **Pool de conexões** com o MySQL, checagem real do banco em `/saude` e tratamento amigável caso o servidor MySQL esteja desligado.
- **Modo terminal (CLI)** atualizado em `main.py`, conectado ao MySQL (com opção de rodar em memória para testes rápidos).
- **Testes automatizados** cobrindo domínio, serviço em memória e rotas da API sem depender do banco ligado.

## Estrutura do projeto

```text
Aula_11_Loja_Ponto_Certo/
├── api/
│   ├── main.py              # API REST em FastAPI e entrega do frontend em /app
│   └── requirements.txt     # Dependências do projeto
├── frontend/
│   ├── index.html           # Interface web da Loja Ponto Certo
│   ├── style.css            # Estilos da aplicação
│   └── app.js               # Comunicação com a API (fetch) e suporte ao modo demo
├── tests/
│   ├── test_dominio.py      # Testes das classes Produto e Categoria
│   ├── test_estoque_service.py # Testes do repositório em memória
│   └── test_api.py          # Testes das rotas FastAPI com TestClient
├── demo.html                # Demonstração pronta para abrir direto no navegador
├── demo.py                  # Sobe a API FastAPI em modo demonstração (sem MySQL)
├── banco.py                 # Configuração do .env e pool de conexões MySQL
├── categoria.py             # Classe de domínio Categoria
├── produto.py               # Classe de domínio Produto (com Decimal e regras de estoque)
├── repositorio.py           # Contrato (Protocol) comum entre memória e MySQL
├── repositorio_mysql.py     # Persistência no MySQL
├── estoque_service.py       # Repositório em memória e carga de exemplo da demo
├── main.py                  # Versão de terminal (CLI)
├── teste_repositorio.py     # Script rápido para testar a conexão com o MySQL
├── schema.sql               # Script SQL para criar o banco e as tabelas
└── .env.example             # Modelo das variáveis de ambiente
```

## Como rodar o projeto completo com MySQL

### 1. Criar e ativar o ambiente virtual

No PowerShell, dentro da pasta do projeto:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r api\requirements.txt
```

### 2. Configurar o banco de dados MySQL

1. Execute o arquivo `schema.sql` no seu MySQL Server (Workbench ou terminal) para criar o banco `loja_ponto_certo`, as tabelas `categorias` e `produtos` e as categorias iniciais.
2. Copie o arquivo `.env.example` para `.env` na raiz do projeto e preencha com o usuário e a senha do seu MySQL local:

```env
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=sua_senha
MYSQL_DATABASE=loja_ponto_certo
MYSQL_POOL_SIZE=5
```

3. Se quiser conferir se a conexão está funcionando antes de subir a API:

```powershell
python banco.py
python teste_repositorio.py
```

### 3. Subir a API e abrir a interface web

Execute a partir da raiz do projeto:

```powershell
uvicorn api.main:app --reload
```

Depois acesse no navegador:

- Interface web: `http://127.0.0.1:8000/` (redireciona automaticamente para `/app/`)
- Documentação automática (Swagger): `http://127.0.0.1:8000/docs`
- Status JSON da API: `http://127.0.0.1:8000/api`
- Verificação de saúde da API e do banco: `http://127.0.0.1:8000/saude`

### 4. Rodar a versão de terminal (opcional)

```powershell
python main.py
```

## Como rodar os testes automatizados

Os testes usam o repositório em memória por injeção de dependência, então funcionam mesmo com o MySQL desligado:

```powershell
python -m unittest discover -s tests -v
```

Se tiver o `pytest` instalado:

```powershell
pytest -v
```

## Principais rotas da API

- `GET /` : redireciona para a interface web em `/app/`.
- `GET /api` : status JSON da API.
- `GET /saude` : verifica se a API e o banco estão respondendo.
- `GET /sobre` : informações do projeto e autoria.
- `GET /resumo` : totais de produtos, unidades, valor em estoque e itens com estoque baixo.
- `GET /produtos` : lista produtos (aceita `busca`, `categoria_codigo` e `apenas_estoque_baixo`).
- `POST /produtos` : cadastra um novo produto.
- `GET /produtos/{codigo}` : consulta um produto específico.
- `PUT /produtos/{codigo}` : atualiza um produto.
- `POST /produtos/{codigo}/movimentacao` : registra `entrada` ou `saida` de estoque.
- `DELETE /produtos/{codigo}` : remove um produto.
- `GET /categorias` : lista categorias cadastradas.
- `POST /categorias` : cadastra uma nova categoria.
- `PUT /categorias/{codigo}` : altera o nome de uma categoria.
- `DELETE /categorias/{codigo}` : remove uma categoria sem produtos vinculados.

## Sobre o aprendizado

Esse projeto representa bem a minha trajetória no curso de Backend da Firjan/Senai Maracanã, com o apoio constante do Professor Possidônio. Entre vários erros de conexão, bugs de validação e ajustes no banco e no frontend, cada etapa serviu para entender na prática como as camadas de um sistema conversam entre si.
