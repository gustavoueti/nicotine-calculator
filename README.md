# Calculadora de Equivalência de Nicotina

Aplicação web que converte o consumo de nicotina entre três formas — tabaco
enrolado, cigarro industrializado e vape (pod de 10.000 puffs) — usando a
nicotina bruta (mg) como unidade comum.

## Stack

- **Backend:** Python 3.12 + Flask, rodando no Google App Engine (standard).
- **Frontend:** HTML + CSS + JavaScript vanilla (sem framework, sem build step).
- **Hospedagem:** App Engine standard, escala a zero — dentro do free tier
  para tráfego baixo.

## Estrutura

```
nicotina-app/
├── main.py            # servidor Flask: rotas de página + API /api/calcular
├── calculo.py         # lógica de conversão e parâmetros (fonte: MD de contexto)
├── app.yaml           # configuração do App Engine
├── pyproject.toml     # dependências (uv)
├── uv.lock            # lockfile reproduzível (versionado)
├── requirements.txt   # gerado a partir do uv.lock — App Engine usa esse
├── deploy.sh          # regenera requirements.txt e faz o deploy
├── .python-version    # pin do Python (3.12)
├── .gcloudignore      # arquivos excluídos do deploy
└── static/
    ├── index.html       # calculadora
    ├── metodologia.html # documentação dos cálculos
    ├── style.css
    └── app.js
```

## Rodar localmente

Dependências gerenciadas com [uv](https://docs.astral.sh/uv/).

```bash
uv sync                 # instala dependências em .venv
uv run python main.py   # sobe em http://127.0.0.1:8080
```

Para adicionar/remover deps: `uv add <pacote>` / `uv remove <pacote>`. Em
seguida, regere o `requirements.txt` antes de deployar (o `deploy.sh` já faz
isso).

## Deploy no Google App Engine

Pré-requisitos: ter o [gcloud CLI](https://cloud.google.com/sdk/docs/install)
instalado e um projeto GCP criado.

```bash
# 1. autenticar
gcloud auth login

# 2. selecionar o projeto
gcloud config set project SEU_PROJECT_ID

# 3. (apenas na primeira vez) criar o app do App Engine na região desejada
gcloud app create --region=southamerica-east1

# 4. deploy (regenera requirements.txt a partir do uv.lock e roda gcloud app deploy)
./deploy.sh

# 5. abrir no navegador
gcloud app browse
```

A região `southamerica-east1` (São Paulo) é a mais próxima. O `deploy.sh`
aceita flags extras do `gcloud app deploy`, ex.: `./deploy.sh --quiet` para CI.

> App Engine standard só lê `requirements.txt` — `pyproject.toml`/`uv.lock`
> são ignorados pela infra. Por isso o `deploy.sh` sempre regenera o
> `requirements.txt` antes do deploy.

## API

`POST /api/calcular`

Origem cigarro (enrolado ou industrializado):
```json
{ "origem": "enrolado", "quantidade": 1, "frequencia": "dia" }
```
`frequencia`: `"dia"`, `"semana"` ou `"mes"`.

Origem vape:
```json
{ "origem": "vape", "total_puffs": 10000, "dias": 10 }
```

A resposta traz a nicotina bruta (dia/mês) e o equivalente nas outras
categorias. Veja `/metodologia` para os parâmetros e fórmulas.
