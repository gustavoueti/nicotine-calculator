```
 ██████  ██    ██ ██ ████████     ███████ ███    ███  ██████  ██   ██ ██ ███    ██  ██████
██    ██ ██    ██ ██    ██        ██      ████  ████ ██    ██ ██  ██  ██ ████   ██ ██
██    ██ ██    ██ ██    ██        ███████ ██ ████ ██ ██    ██ █████   ██ ██ ██  ██ ██   ███
██ ▄▄ ██ ██    ██ ██    ██             ██ ██  ██  ██ ██    ██ ██  ██  ██ ██  ██ ██ ██    ██
 ██████   ██████  ██    ██        ███████ ██      ██  ██████  ██   ██ ██ ██   ████  ██████
    ▀▀
```

<h1 align="center">QUIT SMOKING</h1>

---

# Nicotine Equivalence Calculator

A small web app that answers a single question: **"What are you smoking?"**

You pick one of three categories — rolling tobacco, factory cigarettes, or
vape — tell it how much you consume, and it shows the equivalent in the
other two, by day and by month.

## How it works

Every input is converted to a common currency: **raw nicotine in mg/day**.
That number is then re-expressed in each other category. The flow is always:

```
user input  →  raw nicotine (mg/day)  →  equivalent in the other categories
```

The numbers represent total nicotine **contained in the product**, not the
amount absorbed by the body. This is a comparison estimate — not a health
risk equivalence. Vape carries a different set of substances (formaldehyde,
acrolein, metals) that the equivalence does not capture.

## Stack

- **Backend:** Python 3.12 + Flask
- **Frontend:** vanilla HTML, CSS and JavaScript (no framework, no build step)
- **Hosting:** Google App Engine standard (scales to zero, fits the free tier)
- **Dependencies:** managed with [uv](https://docs.astral.sh/uv/)

## Run locally

```bash
uv sync                 # install dependencies into .venv
uv run python main.py   # serves http://127.0.0.1:8080
```

To add or remove dependencies: `uv add <pkg>` / `uv remove <pkg>`.

## Deploy

Requires the [gcloud CLI](https://cloud.google.com/sdk/docs/install) and a
GCP project.

```bash
gcloud auth login
gcloud config set project YOUR_PROJECT_ID
gcloud app create --region=southamerica-east1   # first time only

./deploy.sh
```

`deploy.sh` regenerates `requirements.txt` from `uv.lock` (App Engine
standard only reads `requirements.txt`) and then runs `gcloud app deploy`.

Open `/metodologia` in the running app to see all parameters, formulas and
their sources.

---

<h1 align="center">PARE DE FUMAR</h1>

---

# Calculadora de Equivalência de Nicotina

Uma aplicação web pequena que responde a uma única pergunta: **"O que você
está fumando?"**

Você escolhe uma das três categorias — tabaco enrolado, cigarro
industrializado ou vape — informa quanto consome, e o app mostra o
equivalente nas outras duas, por dia e por mês.

## Como funciona

Toda entrada é convertida para uma moeda comum: **nicotina bruta em mg/dia**.
Esse número é então reexpresso nas outras categorias. O fluxo é sempre:

```
entrada do usuário  →  nicotina bruta (mg/dia)  →  equivalente nas outras categorias
```

Os valores representam a nicotina total **contida no produto**, não a
quantidade absorvida pelo corpo. É uma estimativa comparativa — não uma
equivalência de risco à saúde. O vape carrega um conjunto distinto de
substâncias (formaldeído, acroleína, metais) que a equivalência não captura.

## Stack

- **Backend:** Python 3.12 + Flask
- **Frontend:** HTML, CSS e JavaScript puros (sem framework, sem build step)
- **Hospedagem:** Google App Engine standard (escala a zero, cabe no free tier)
- **Dependências:** gerenciadas com [uv](https://docs.astral.sh/uv/)

## Rodar localmente

```bash
uv sync                 # instala dependências em .venv
uv run python main.py   # sobe em http://127.0.0.1:8080
```

Para adicionar ou remover deps: `uv add <pacote>` / `uv remove <pacote>`.

## Deploy

Precisa do [gcloud CLI](https://cloud.google.com/sdk/docs/install) instalado
e um projeto GCP criado.

```bash
gcloud auth login
gcloud config set project SEU_PROJECT_ID
gcloud app create --region=southamerica-east1   # apenas na primeira vez

./deploy.sh
```

O `deploy.sh` regenera o `requirements.txt` a partir do `uv.lock` (App Engine
standard só lê `requirements.txt`) e roda `gcloud app deploy`.

Acesse `/metodologia` no app rodando para ver todos os parâmetros, fórmulas
e suas fontes.
