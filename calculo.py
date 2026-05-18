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


# ---------------------------------------------------------------------------
# Classificação de risco (baseada em mg de nicotina/dia)
# Faixas inspiradas na escala de dependência de Fagerström (cigarros/dia)
# convertidas para mg de nicotina: 10/20/30 cig industrializados = 100/200/300 mg.
# Conteúdo bilíngue (pt/en) — o backend devolve as duas versões para o front.
# ---------------------------------------------------------------------------
FAIXAS_RISCO = [
    {"id": "baixo",      "nivel": 1, "max_mg_dia": 100,            "labels": {"pt": "Baixo",      "en": "Low"}},
    {"id": "moderado",   "nivel": 2, "max_mg_dia": 200,            "labels": {"pt": "Moderado",   "en": "Moderate"}},
    {"id": "alto",       "nivel": 3, "max_mg_dia": 300,            "labels": {"pt": "Alto",       "en": "High"}},
    {"id": "muito_alto", "nivel": 4, "max_mg_dia": float("inf"),   "labels": {"pt": "Muito alto", "en": "Very high"}},
]

INDICADORES_NICOTINA = [
    {
        "id": "dependencia",
        "labels": {"pt": "Dependência", "en": "Dependency"},
        "descricoes": {
            "baixo":      {"pt": "Já dá pra falar em dependência — a nicotina é uma das substâncias mais adictivas conhecidas, e o cérebro se acostuma rápido.",
                           "en": "Dependency already shows up here — nicotine is one of the most addictive substances known, and the brain adapts fast."},
            "moderado":   {"pt": "Dependência consolidada. Tentar parar costuma vir com irritabilidade, ansiedade e dificuldade de concentração nos primeiros dias.",
                           "en": "Established dependency. Trying to quit usually brings irritability, anxiety and trouble focusing in the first days."},
            "alto":       {"pt": "Dependência forte. Parar sem apoio (medicação, terapia, reposição de nicotina) costuma falhar por causa da intensidade da abstinência.",
                           "en": "Strong dependency. Quitting without support (medication, therapy, nicotine replacement) tends to fail because withdrawal is intense."},
            "muito_alto": {"pt": "Dependência severa. O corpo conta com a nicotina pra funcionar normalmente — a abstinência é fisicamente desconfortável.",
                           "en": "Severe dependency. The body relies on nicotine to function normally — withdrawal becomes physically uncomfortable."},
        },
    },
    {
        "id": "cardiovascular",
        "labels": {"pt": "Cardiovascular", "en": "Cardiovascular"},
        "descricoes": {
            "baixo":      {"pt": "A nicotina acelera o coração e aperta os vasos sanguíneos. Mesmo em pouca quantidade, o efeito acontece toda vez que você consome.",
                           "en": "Nicotine speeds up the heart and constricts blood vessels. Even at low doses, the effect kicks in every time you consume."},
            "moderado":   {"pt": "Vasoconstrição constante ao longo do dia: o coração trabalha mais o tempo todo. A pressão arterial tende a ficar mais alta.",
                           "en": "Constant vasoconstriction throughout the day: the heart works harder all the time. Blood pressure tends to creep up."},
            "alto":       {"pt": "Risco coronariano sobe bastante a longo prazo. Combinado a outros fatores (pressão, colesterol), o efeito é multiplicado.",
                           "en": "Long-term coronary risk goes up significantly. Combined with other factors (pressure, cholesterol), the effect compounds."},
            "muito_alto": {"pt": "Risco coronariano alto. A nicotina contribui para arritmias e aumenta a chance de eventos cardíacos isolada ou em conjunto com outros fatores.",
                           "en": "High coronary risk. Nicotine contributes to arrhythmias and raises the chance of cardiac events, alone or with other factors."},
        },
    },
    {
        "id": "cerebrovascular",
        "labels": {"pt": "Cerebrovascular", "en": "Cerebrovascular"},
        "descricoes": {
            "baixo":      {"pt": "Exposição leve, mas suficiente pra começar a alterar a circulação cerebral ao longo do tempo.",
                           "en": "Light exposure, but enough to start altering cerebral circulation over time."},
            "moderado":   {"pt": "O risco de AVC isquêmico começa a subir de forma mensurável com exposição contínua nesse nível.",
                           "en": "Ischemic stroke risk starts measurably rising with continued exposure at this level."},
            "alto":       {"pt": "Risco cerebrovascular elevado. A nicotina contribui pra disfunção endotelial — o forro interno dos vasos fica menos saudável.",
                           "en": "Elevated cerebrovascular risk. Nicotine contributes to endothelial dysfunction — the inner lining of vessels gets less healthy."},
            "muito_alto": {"pt": "Risco cerebrovascular significativo, especialmente se houver outros fatores de risco (hipertensão, idade, diabetes).",
                           "en": "Significant cerebrovascular risk, especially with other risk factors (hypertension, age, diabetes)."},
        },
    },
    {
        "id": "saude_oral",
        "labels": {"pt": "Saúde oral", "en": "Oral health"},
        "descricoes": {
            "baixo":      {"pt": "Pouca exposição, mas a nicotina já interfere na cicatrização da gengiva e na microbiota da boca.",
                           "en": "Low exposure, but nicotine already interferes with gum healing and the oral microbiome."},
            "moderado":   {"pt": "Boca seca, mau hálito e maior risco de doença periodontal são bem comuns. Manchas nos dentes também aparecem.",
                           "en": "Dry mouth, bad breath and higher periodontal disease risk are common. Teeth staining shows up too."},
            "alto":       {"pt": "Doença periodontal vira frequente. Mucosa oral fica mais frágil e a cicatrização de qualquer coisa na boca demora.",
                           "en": "Periodontal disease becomes frequent. Oral mucosa gets more fragile and any healing in the mouth takes longer."},
            "muito_alto": {"pt": "Alto risco de doença periodontal severa e perda dentária a longo prazo. A boca é uma das regiões mais expostas e que mais sofre.",
                           "en": "High risk of severe periodontal disease and tooth loss in the long run. The mouth is one of the most exposed and most affected regions."},
        },
    },
    {
        "id": "abstinencia",
        "labels": {"pt": "Abstinência", "en": "Withdrawal"},
        "descricoes": {
            "baixo":      {"pt": "Sair agora é o cenário mais fácil — os sintomas costumam ser leves e passam em poucos dias.",
                           "en": "Quitting now is the easiest scenario — symptoms tend to be mild and pass within a few days."},
            "moderado":   {"pt": "Os sintomas de abstinência são reais nas primeiras 72 horas — tratáveis, mas é a fase em que muita gente recai.",
                           "en": "Withdrawal symptoms are real in the first 72 hours — manageable, but this is the phase when many people relapse."},
            "alto":       {"pt": "Abstinência intensa nos primeiros dias: insônia, fome aumentada, irritabilidade forte. Apoio profissional faz diferença real aqui.",
                           "en": "Intense withdrawal in the first days: insomnia, increased appetite, strong irritability. Professional support makes a real difference here."},
            "muito_alto": {"pt": "Abstinência forte e quase sempre exige apoio profissional e reposição de nicotina pra ter chance real de sucesso.",
                           "en": "Strong withdrawal that almost always requires professional support and nicotine replacement for a real shot at success."},
        },
    },
]

INDICADORES_COMBUSTAO = [
    {
        "id": "cancer",
        "labels": {"pt": "Câncer", "en": "Cancer"},
        "descricoes": {
            "baixo":      {"pt": "Risco já acima de quem nunca fumou. O dano é cumulativo: cada cigarro deposita compostos que o corpo precisa metabolizar.",
                           "en": "Risk already above never-smokers. Damage is cumulative: every cigarette deposits compounds the body has to metabolize."},
            "moderado":   {"pt": "Risco substancialmente elevado para câncer de pulmão, garganta, bexiga e outros. O risco escala com o número de anos.",
                           "en": "Substantially elevated risk for lung, throat, bladder and other cancers. Risk scales with the number of years."},
            "alto":       {"pt": "Risco significativamente elevado para múltiplos cânceres. O tabagismo é o principal fator de risco modificável pra câncer de pulmão.",
                           "en": "Significantly elevated risk for multiple cancers. Smoking is the leading modifiable risk factor for lung cancer."},
            "muito_alto": {"pt": "Risco muito alto — particularmente câncer de pulmão e de cabeça/pescoço. Estatisticamente, é a faixa mais associada a desfechos graves.",
                           "en": "Very high risk — particularly lung and head/neck cancers. Statistically the band most associated with severe outcomes."},
        },
    },
    {
        "id": "pulmonar",
        "labels": {"pt": "Pulmonar (DPOC, bronquite)", "en": "Lung (COPD, bronchitis)"},
        "descricoes": {
            "baixo":      {"pt": "Pequenos danos nos cílios do epitélio respiratório já acontecem. Difícil notar agora, mas vão se somando.",
                           "en": "Small damage to respiratory cilia is already happening. Hard to notice now, but it adds up."},
            "moderado":   {"pt": "Tosse matinal e produção de muco se tornam comuns. O 'cansaço pra subir escada' começa a aparecer mais cedo do que deveria.",
                           "en": "Morning cough and mucus production become common. 'Getting winded on stairs' starts to show up earlier than it should."},
            "alto":       {"pt": "DPOC instalada é uma trajetória provável a longo prazo. Função pulmonar cai mais rápido do que com a idade sozinha.",
                           "en": "Established COPD is a likely long-term trajectory. Lung function drops faster than with aging alone."},
            "muito_alto": {"pt": "DPOC severa é altamente provável após anos de exposição nesse nível. Comprometimento respiratório significativo é esperado.",
                           "en": "Severe COPD is highly likely after years of exposure at this level. Significant respiratory impairment is expected."},
        },
    },
    {
        "id": "inflamacao",
        "labels": {"pt": "Inflamação sistêmica", "en": "Systemic inflammation"},
        "descricoes": {
            "baixo":      {"pt": "Marcadores inflamatórios já ficam elevados em relação a não-fumantes — afeta cicatrização e imunidade.",
                           "en": "Inflammatory markers already run higher than in non-smokers — it affects healing and immunity."},
            "moderado":   {"pt": "Inflamação crônica de baixo grau no organismo — relacionada a uma porção de doenças que aparecem só décadas depois.",
                           "en": "Chronic low-grade inflammation across the body — linked to many diseases that only show up decades later."},
            "alto":       {"pt": "Inflamação sistêmica significativa. Cicatrização piora, infecções são mais frequentes, recuperação de qualquer coisa demora mais.",
                           "en": "Significant systemic inflammation. Healing gets worse, infections are more frequent, recovery from anything takes longer."},
            "muito_alto": {"pt": "Inflamação crônica intensa, impactando praticamente todos os sistemas. A combinação com a nicotina amplifica o desgaste cardiovascular.",
                           "en": "Intense chronic inflammation, impacting practically all systems. Combined with nicotine, it amplifies cardiovascular wear."},
        },
    },
]


def _classificar_risco(nicotina_mg_dia: float, origem: str) -> dict:
    """Retorna a faixa de risco e os indicadores correspondentes nas duas línguas."""
    faixa = next(f for f in FAIXAS_RISCO if nicotina_mg_dia < f["max_mg_dia"])
    fid = faixa["id"]
    tem_combustao = origem in ("enrolado", "industrializado")

    def render(indicadores, lang):
        return [
            {"label": ind["labels"][lang], "descricao": ind["descricoes"][fid][lang]}
            for ind in indicadores
        ]

    return {
        "faixa_id": fid,
        "nivel": faixa["nivel"],
        "labels_faixa": faixa["labels"],
        "nicotina_mg_dia": round(nicotina_mg_dia, 2),
        "indicadores_nicotina": {
            "pt": render(INDICADORES_NICOTINA, "pt"),
            "en": render(INDICADORES_NICOTINA, "en"),
        },
        "indicadores_combustao": (
            {
                "pt": render(INDICADORES_COMBUSTAO, "pt"),
                "en": render(INDICADORES_COMBUSTAO, "en"),
            }
            if tem_combustao
            else None
        ),
    }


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
        "perfil_risco": _classificar_risco(nicotina_mg_dia, origem),
        "parametros_usados": {
            "nicotina_por_cigarro_enrolado_mg": PARAMS["nicotina_por_cigarro_enrolado_mg"],
            "nicotina_por_cigarro_industrial_mg": PARAMS["nicotina_por_cigarro_industrial_mg"],
            "concentracao_vape_mg_ml": PARAMS["concentracao_padrao_mg_ml"],
            "volume_pod_ml": PARAMS["volume_pod_ml"],
            "total_puffs_pod": PARAMS["total_puffs_pod"],
            "nicotina_por_puff_mg": PARAMS["nicotina_por_puff_mg"],
        },
    }
