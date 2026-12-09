# Loja Admin — Automação de Testes (QA)

Trabalho final do curso de QA do **Instituto Joga Junto**.

O projeto audita o MVP de um painel administrativo de catálogo de produtos (a "Loja Admin"). O objetivo é encontrar e documentar os defeitos do sistema, classificá-los por criticidade e entregar uma automação de testes de **API** e **Web (E2E)** que reproduz cada um deles.

## O desafio

A empresa precisa decidir se o MVP pode ir para produção. A auditoria concluiu que **não pode (No-Go)**. Esta automação reúne as provas dessa decisão.

O sistema em teste tem duas partes:

| Parte | Endereço |
|---|---|
| Front-end (React) | https://qalojafinal.jogajuntoinstituto.org |
| API (Node/Express) | https://apipf.jogajuntoinstituto.org |
| Documentação da API (Swagger) | https://apipf.jogajuntoinstituto.org/swagger |

Funcionalidades cobertas pelos casos de teste (CTs):

- **UC01 — Login e autenticação** (CT01.01 a CT01.08)
- **UC02 — Cadastro de produtos** (CT02.01 a CT02.05)
- **UC03 — Listagem, busca e filtro de produtos** (CT03.01 a CT03.05)

## Principais defeitos encontrados

| Criticidade | Defeito | Onde a automação mostra |
|---|---|---|
| Crítico | O front envia o token sem o prefixo `Bearer`. A API responde 403, então a tela de produtos nunca lista nem cadastra nada. | Web CT02.01, CT03.01, CT03.03, CT03.04 |
| Crítico | `DELETE /{id}` sem token responde `200 "Produto deletado com sucesso!"` | API CT01.07 |
| Moderado | Login com senha errada ou e-mail inexistente responde `200` (esperado 401), e a tela não mostra nenhuma mensagem | API e Web CT01.02 e CT01.03 |
| Moderado | Login com campos vazios responde `200` (esperado 400) | API CT01.04 |
| Moderado | A API aceita produto com nome, descrição ou categoria vazios, preço e frete negativos e arquivo `.txt` no lugar da imagem | API CT02.02 a CT02.05 |
| Moderado | Preço ou frete em texto, ou produto sem imagem, respondem `500 "Erro ao fazer login"` (esperado 400) | API CT02.03 a CT02.05 |
| Moderado | Os botões "Entrar com o Google" e "Entrar com o Facebook" não têm integração | Web CT01.05 |
| Baixo | Requisição sem token responde 403 (esperado 401); token inválido volta na própria resposta | API CT01.07 e CT01.08 |
| Baixo | Não existe consulta de produto por ID (`GET /{id}` responde 404) | API CT03.02 |

### Por que alguns testes falham de propósito

Quando um teste documenta um bug, o `assert` verifica o **comportamento esperado** (por exemplo, status 401), e não o comportamento atual do sistema. Por isso o teste falha, e a mensagem da falha mostra o que o sistema realmente respondeu. **A falha é a evidência do bug.**

O resultado "FAILED" ao final da execução é, portanto, esperado.

## Tecnologias e dependências

| Ferramenta | Uso |
|---|---|
| [Python](https://www.python.org/) 3.15 | Linguagem dos testes |
| `unittest` (biblioteca padrão) | Estrutura dos testes e execução |
| [`selenium`](https://pypi.org/project/selenium/) 4.54.0 | Testes Web E2E no Google Chrome |
| [`requests`](https://pypi.org/project/requests/) 2.34.2 | Testes de API |
| Google Chrome | Navegador dos testes Web. O Selenium baixa o ChromeDriver sozinho (Selenium Manager). |

As versões das bibliotecas estão em [requirements.txt](requirements.txt).

## Estrutura do projeto

```
├── config.py              # URLs do sistema, leitura do .env e configurações
├── massa.py               # Massa de dados dinâmica: cria usuários e produtos para cada teste
├── requirements.txt       # Dependências
├── .env.example           # Modelo do arquivo de credenciais
├── arquivos/              # Arquivos usados no upload (imagem válida e um .txt)
├── pages/                 # Page Objects da parte Web
│   ├── login_page.py      #   tela de login
│   └── produtos_page.py   #   tela de produtos (listagem, busca, filtro, cadastro)
└── tests/
    ├── api/               # Testes de API (requests)
    │   ├── test_ct01_login.py
    │   ├── test_ct02_cadastro.py
    │   └── test_ct03_listagem.py
    └── web/               # Testes Web E2E (Selenium)
        ├── test_ct01_login.py
        ├── test_ct02_cadastro.py
        └── test_ct03_listagem.py
```

### Padrões usados

- **Page Object Model:** cada tela tem uma classe em `pages/`, com os localizadores como constantes e os métodos de ação (`fazer_login`, `buscar`, `filtrar_por_categoria`...). Os testes não usam seletores diretamente.
- **Massa de dados dinâmica:** cada teste de cadastro e listagem cria pela API um usuário novo (`qa_<id aleatório>@teste.com`) e os próprios produtos. No final, apaga **somente** os produtos desse usuário. O ambiente é compartilhado com outras equipes, então os testes nunca mexem em dados de terceiros.
- **Nome do teste = ID do caso de teste:** `test_ct01_02_login_senha_incorreta` corresponde ao CT01.02 da planilha de testes.
- **API:** todo teste valida o status, a mensagem, a regra de negócio e o contrato (campos e tipos), sempre com `timeout=10`.

## Como rodar

### 1. Pré-requisitos

- Python 3.15 instalado
- Google Chrome instalado
- Um usuário cadastrado na loja (para os testes de login do CT01)

### 2. Baixar o projeto e instalar as dependências

```bash
git clone https://github.com/Caiolemoss/finalprojectqa.git
cd finalprojectqa
py -m pip install -r requirements.txt
```

> No Linux ou no macOS, troque `py` por `python3` em todos os comandos.

### 3. Configurar as credenciais

Copie o arquivo `.env.example` para `.env` e preencha com o e-mail e a senha do seu usuário da loja:

```
LOJA_EMAIL=seu_email@exemplo.com
LOJA_SENHA=sua_senha
PAUSA_FINAL=0
```

- O `.env` está no `.gitignore` e nunca vai para o GitHub.
- Uma variável definida no terminal tem prioridade sobre o `.env`.
- `PAUSA_FINAL` é o número de segundos que o navegador fica aberto no fim de cada teste Web. Use, por exemplo, `5` para acompanhar a tela ou gravar um vídeo.
- Só os testes do CT01 usam essas credenciais. Os demais criam um usuário próprio.

### 4. Executar os testes

Todos os comandos são executados na **pasta raiz** do projeto.

```bash
# Todos os testes (API + Web)
py -m unittest discover -v

# Só os testes de API
py -m unittest discover -s tests/api -t . -v

# Só os testes Web
py -m unittest discover -s tests/web -t . -v

# Um arquivo
py -m unittest tests.api.test_ct02_cadastro -v

# Um único teste
py -m unittest tests.web.test_ct03_listagem.TestCT03Listagem.test_ct03_01_listagem_igual_a_api -v
```

Os testes Web abrem o Chrome em uma janela visível, um teste de cada vez.

## Casos de teste automatizados

Legenda: ✅ passa · ❌ falha de propósito (bug encontrado). Situação na última execução, em dezembro de 2026.

### UC01 — Login e autenticação

| CT | Descrição | API | Web |
|---|---|---|---|
| CT01.01 | Login com credenciais válidas | ✅ | ✅ |
| CT01.02 | Login com senha incorreta | ❌ responde 200 | ❌ sem mensagem na tela |
| CT01.03 | Login com e-mail não cadastrado | ❌ responde 200 | ❌ sem mensagem na tela |
| CT01.04 | Login com campos vazios | ❌ responde 200 | ✅ |
| CT01.05 | Login com Google e Facebook | — | ❌ sem integração (4 testes) |
| CT01.06 | Geração e validação do token | ✅ | — |
| CT01.07 | Acesso sem token (listar e excluir) | ❌ 403 e exclusão sem autenticação | — |
| CT01.08 | Acesso com token inválido | ❌ 403 e token devolvido na resposta | — |

### UC02 — Cadastro de produtos

| CT | Descrição | API | Web |
|---|---|---|---|
| CT02.01 | Cadastro válido e persistência | ✅ | ❌ token sem `Bearer` |
| CT02.02 | Campos obrigatórios vazios | ❌ produto salvo vazio (3 testes) | ✅ |
| CT02.03 | Preço inválido | ❌ negativo aceito; texto gera 500 | ❌ sem validação |
| CT02.04 | Frete inválido | ❌ negativo aceito; texto gera 500 | ❌ sem validação |
| CT02.05 | Upload de imagem | ✅ PNG · ❌ `.txt` aceito · ❌ sem imagem gera 500 | ✅ |

### UC03 — Listagem, busca e filtro

| CT | Descrição | API | Web |
|---|---|---|---|
| CT03.01 | Listagem igual à API e só do usuário logado | ✅ (2 testes) | ❌ tela não lista os produtos |
| CT03.02 | Consulta de produto por ID | ❌ rota não existe (404) | — |
| CT03.03 | Busca por nome | — (busca só existe na tela) | ❌ sem listagem |
| CT03.04 | Filtro por categoria | — (filtro só existe na tela) | ❌ sem listagem |
| CT03.05 | Catálogo vazio | ✅ | ✅ |

### Fora do escopo da automação

A API não tem rotas para editar produto, consultar por ID nem gerenciar administradores (só `/register` e `/login`). A falta dessas funcionalidades foi registrada como achado da auditoria, e os casos de teste correspondentes foram documentados manualmente na planilha de testes.

## Autores

**Caio Lemos, Giacomo Pagliari, Maria Steffanie e Gustavo Emidio**: automação de testes de API e Web em curso de QA pelo instituto Joga Junto e Ilhabela Tech.

Trabalho desenvolvido em equipe no curso de QA do Instituto Joga Junto. Os testes manuais, a planilha de bugs, o plano de testes e a apresentação foram produzidos pela equipe.
