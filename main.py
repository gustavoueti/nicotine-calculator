"""
Calculadora de equivalência de nicotina.
Servidor Flask para deploy no Google App Engine (runtime standard).
"""
from flask import Flask, request, jsonify, send_from_directory

import calculo

app = Flask(__name__, static_folder="static", static_url_path="/static")


# ---------------------------------------------------------------------------
# Rotas de páginas
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/metodologia")
def metodologia():
    return send_from_directory("static", "metodologia.html")


# ---------------------------------------------------------------------------
# API de cálculo
# ---------------------------------------------------------------------------
@app.route("/api/calcular", methods=["POST"])
def api_calcular():
    dados = request.get_json(silent=True)
    if not dados:
        return jsonify({"erro": "Corpo da requisição inválido ou ausente."}), 400

    origem = dados.get("origem")

    try:
        if origem == "enrolado":
            resultado = calculo.calcular_enrolado(
                quantidade=_num(dados.get("quantidade"), "quantidade"),
                frequencia=dados.get("frequencia", ""),
            )
        elif origem == "industrializado":
            resultado = calculo.calcular_industrializado(
                quantidade=_num(dados.get("quantidade"), "quantidade"),
                frequencia=dados.get("frequencia", ""),
            )
        elif origem == "vape":
            resultado = calculo.calcular_vape(
                total_puffs=_num(dados.get("total_puffs"), "total de puffs"),
                dias=_num(dados.get("dias"), "dias"),
            )
        else:
            return jsonify({"erro": "Categoria de origem inválida."}), 400

    except calculo.ErroDeValidacao as e:
        return jsonify({"erro": str(e)}), 400
    except Exception:
        return jsonify({"erro": "Erro inesperado ao processar o cálculo."}), 500

    return jsonify(resultado)


def _num(valor, nome_campo):
    """Converte a entrada para float, lançando erro de validação amigável."""
    if valor is None or valor == "":
        raise calculo.ErroDeValidacao(f"Informe o campo '{nome_campo}'.")
    try:
        return float(valor)
    except (TypeError, ValueError):
        raise calculo.ErroDeValidacao(f"O campo '{nome_campo}' precisa ser um número.")


# Health check simples (útil no App Engine)
@app.route("/_ah/warmup")
def warmup():
    return "", 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8080, debug=True)
