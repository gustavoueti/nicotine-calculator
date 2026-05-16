"""
Lógica de conversão de consumo de nicotina entre as três categorias:
tabaco enrolado, cigarro industrializado e vape (pod 10.000 puffs).

A "moeda comum" de todos os cálculos é a NICOTINA BRUTA em mg/dia.
Tudo é convertido para mg/dia, e a partir daí re-expresso nas outras
unidades. Os parâmetros vêm do arquivo de contexto compilado pelo usuário.
"""

# ---------------------------------------------------------------------------
# Parâmetros padrão (fonte: contexto_calculos_nicotina.md)
# ---------------------------------------------------------------------------
PARAMS = {
    # Cigarro enrolado (RYO) - seda 1/4, filtro longo, ~0,54 g de tabaco
    "nicotina_por_cigarro_enrolado_mg": 8.0,
    "tabaco_por_cigarro_enrolado_g": 0.54,
    "gramas_por_pacote_tabaco": 20.0,            # pacote de tabaco padrão

    # Cigarro industrializado - média CDC
    "nicotina_por_cigarro_industrial_mg": 10.0,
    "cigarros_por_maco": 20,

    # Pod de vape descartável de 10.000 puffs
    "volume_pod_ml": 20.0,
    "concentracao_padrao_mg_ml": 20.0,           # fixo, conforme definido
    "total_puffs_pod": 10000,
}

# Derivados
PARAMS["nicotina_total_pod_mg"] = (
    PARAMS["volume_pod_ml"] * PARAMS["concentracao_padrao_mg_ml"]
)  # 400 mg
PARAMS["nicotina_por_puff_mg"] = (
    PARAMS["nicotina_total_pod_mg"] / PARAMS["total_puffs_pod"]
)  # 0,04 mg

# Fator de conversão de frequência -> base diária
FREQ_PARA_DIA = {
    "dia": 1.0,
    "semana": 1.0 / 7.0,
    "mes": 1.0 / 30.0,
}

DIAS_NO_MES = 30.0

# Limites de validação
MAX_CIGARROS_DIA = 60
MAX_PUFFS = 100000
MAX_DIAS_VAPE = 365


class ErroDeValidacao(Exception):
    """Erro de entrada inválida do usuário."""
    pass


# ---------------------------------------------------------------------------
# Conversões a partir da nicotina bruta diária (mg/dia)
# ---------------------------------------------------------------------------
def _equivalencias(nicotina_mg_dia: float) -> dict:
    """Dado o consumo em mg de nicotina bruta por dia, devolve o equivalente
    em todas as categorias, por dia e por mês."""
    nicotina_mg_mes = nicotina_mg_dia * DIAS_NO_MES

    cig_enrolado_dia = nicotina_mg_dia / PARAMS["nicotina_por_cigarro_enrolado_mg"]
    tabaco_g_dia = cig_enrolado_dia * PARAMS["tabaco_por_cigarro_enrolado_g"]
    pacotes_dia = tabaco_g_dia / PARAMS["gramas_por_pacote_tabaco"]
    cig_industrial_dia = nicotina_mg_dia / PARAMS["nicotina_por_cigarro_industrial_mg"]
    macos_dia = cig_industrial_dia / PARAMS["cigarros_por_maco"]
    pods_dia = nicotina_mg_dia / PARAMS["nicotina_total_pod_mg"]
    puffs_dia = nicotina_mg_dia / PARAMS["nicotina_por_puff_mg"]

    return {
        "nicotina_bruta": {
            "dia": round(nicotina_mg_dia, 2),
            "mes": round(nicotina_mg_mes, 2),
        },
        "enrolado": {
            "dia": round(cig_enrolado_dia, 2),
            "mes": round(cig_enrolado_dia * DIAS_NO_MES, 2),
            "tabaco_g_dia": round(tabaco_g_dia, 2),
            "tabaco_g_mes": round(tabaco_g_dia * DIAS_NO_MES, 2),
            "pacotes_mes": round(pacotes_dia * DIAS_NO_MES, 2),
        },
        "industrializado": {
            "cigarros_dia": round(cig_industrial_dia, 2),
            "cigarros_mes": round(cig_industrial_dia * DIAS_NO_MES, 2),
            "macos_dia": round(macos_dia, 2),
            "macos_mes": round(macos_dia * DIAS_NO_MES, 2),
        },
        "vape": {
            "pods_dia": round(pods_dia, 3),
            "pods_mes": round(pods_dia * DIAS_NO_MES, 2),
            "puffs_dia": round(puffs_dia, 1),
            "puffs_mes": round(puffs_dia * DIAS_NO_MES, 1),
        },
    }


# ---------------------------------------------------------------------------
# Pontos de entrada por categoria de origem
# ---------------------------------------------------------------------------
def calcular_enrolado(quantidade: float, frequencia: str) -> dict:
    """Origem: cigarros enrolados. quantidade na frequência informada."""
    if frequencia not in FREQ_PARA_DIA:
        raise ErroDeValidacao("Frequência inválida. Use 'dia', 'semana' ou 'mes'.")
    if quantidade <= 0:
        raise ErroDeValidacao("A quantidade precisa ser maior que zero.")

    qtd_dia = quantidade * FREQ_PARA_DIA[frequencia]
    if qtd_dia > MAX_CIGARROS_DIA:
        raise ErroDeValidacao(
            f"Valor muito alto: equivale a mais de {MAX_CIGARROS_DIA} cigarros por dia."
        )

    nicotina_mg_dia = qtd_dia * PARAMS["nicotina_por_cigarro_enrolado_mg"]
    return _montar_resposta("enrolado", nicotina_mg_dia)


def calcular_industrializado(quantidade: float, frequencia: str) -> dict:
    """Origem: cigarros industrializados."""
    if frequencia not in FREQ_PARA_DIA:
        raise ErroDeValidacao("Frequência inválida. Use 'dia', 'semana' ou 'mes'.")
    if quantidade <= 0:
        raise ErroDeValidacao("A quantidade precisa ser maior que zero.")

    qtd_dia = quantidade * FREQ_PARA_DIA[frequencia]
    if qtd_dia > MAX_CIGARROS_DIA:
        raise ErroDeValidacao(
            f"Valor muito alto: equivale a mais de {MAX_CIGARROS_DIA} cigarros por dia."
        )

    nicotina_mg_dia = qtd_dia * PARAMS["nicotina_por_cigarro_industrial_mg"]
    return _montar_resposta("industrializado", nicotina_mg_dia)


def calcular_vape(total_puffs: float, dias: float) -> dict:
    """Origem: vape. O usuário informa quantos puffs o vape dele tem e em
    quantos dias ele consome tudo. Concentração fixa em 20 mg/mL."""
    if total_puffs <= 0:
        raise ErroDeValidacao("A quantidade de puffs precisa ser maior que zero.")
    if dias <= 0:
        raise ErroDeValidacao("O número de dias precisa ser maior que zero.")
    if total_puffs > MAX_PUFFS:
        raise ErroDeValidacao(f"Valor de puffs muito alto (máx. {MAX_PUFFS}).")
    if dias > MAX_DIAS_VAPE:
        raise ErroDeValidacao(f"Número de dias muito alto (máx. {MAX_DIAS_VAPE}).")

    puffs_dia = total_puffs / dias
    nicotina_mg_dia = puffs_dia * PARAMS["nicotina_por_puff_mg"]

    if nicotina_mg_dia / PARAMS["nicotina_por_cigarro_enrolado_mg"] > MAX_CIGARROS_DIA:
        raise ErroDeValidacao(
            "Consumo muito alto para uma estimativa realista."
        )

    return _montar_resposta("vape", nicotina_mg_dia)


def _montar_resposta(origem: str, nicotina_mg_dia: float) -> dict:
    """Empacota o resultado com a origem identificada e os parâmetros usados."""
    return {
        "origem": origem,
        "resultados": _equivalencias(nicotina_mg_dia),
        "parametros_usados": {
            "nicotina_por_cigarro_enrolado_mg": PARAMS["nicotina_por_cigarro_enrolado_mg"],
            "nicotina_por_cigarro_industrial_mg": PARAMS["nicotina_por_cigarro_industrial_mg"],
            "concentracao_vape_mg_ml": PARAMS["concentracao_padrao_mg_ml"],
            "volume_pod_ml": PARAMS["volume_pod_ml"],
            "total_puffs_pod": PARAMS["total_puffs_pod"],
            "nicotina_por_puff_mg": PARAMS["nicotina_por_puff_mg"],
        },
    }
