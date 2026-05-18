'use strict';

// ---------- Estado ----------
let categoria = null;
let lang = (localStorage.getItem('nicostack_lang') === 'en') ? 'en' : 'pt';
let lastDados = null;        // guarda a última resposta para re-render ao trocar de idioma

const CONFIG = {
  enrolado:        { form: 'formCigarro' },
  industrializado: { form: 'formCigarro' },
  vape:            { form: 'formVape' },
};

// ---------- Dicionário i18n ----------
const I18N = {
  pt: {
    nav_calc: 'Calculadora',
    nav_method: 'Metodologia',
    lang_label: 'Idioma',
    kicker_intro: 'Equivalência de nicotina bruta',
    h1_title: 'O que você<br>está fumando?',
    intro_sub: 'Escolha o que você consome, informe a quantidade e veja o equivalente nas outras formas — por dia e por mês.',
    cat_enrolado: 'Tabaco enrolado',
    cat_enrolado_desc: 'Cigarros que você enrola à mão',
    cat_industrial: 'Cigarro industrializado',
    cat_industrial_desc: 'Cigarro de maço, comprado pronto',
    cat_vape: 'Vape',
    cat_vape_desc: 'Pod descartável, contado em puffs',
    trocar: 'trocar categoria',
    lbl_quantos: 'Quantos cigarros você fuma?',
    lbl_periodo: 'Nesse período',
    freq_dia: 'Por dia',
    freq_semana: 'Por semana',
    freq_mes: 'Por mês',
    lbl_vape_puffs: 'Quantos puffs tem o seu vape?',
    lbl_vape_dias: 'Em quantos dias você consome tudo?',
    vape_hint: 'Concentração assumida: 20 mg/mL (padrão mais comum no Brasil).',
    btn_calc: 'Calcular equivalência',
    ver_metodologia: 'Ver metodologia →',
    disclaimer: 'Os valores representam <strong>nicotina bruta</strong> (total contida no produto), não a quantidade absorvida pelo corpo. São estimativas com fins comparativos — não há nível seguro de consumo de nicotina. <a href="/metodologia" data-i18n="ver_metodologia">Ver metodologia →</a>',
    footer: 'Estimativas com fins informativos · não substitui orientação médica',

    voce_consome: 'Você consome: ',
    result_kicker: function (nome) { return 'Seu consumo de ' + nome + ' equivale a:'; },
    rotulo_por_dia: 'Por dia',
    rotulo_por_mes: 'Por mês',
    rotulo_pacotes_mes: 'Pacotes/mês',
    rotulo_macos_mes: 'Maços/mês',
    rotulo_pods_mes: 'Pods/mês',
    nome_enrolado: 'tabaco enrolado',
    nome_industrial: 'cigarro industrializado',
    nome_vape: 'vape',
    card_enrolado: '🚬 Tabaco enrolado',
    card_industrial: '📦 Cigarro industrializado',
    card_vape: '💨 Vape (10.000 puffs)',
    unidade_cigarros: 'cigarros',
    unidade_pacotes: 'pacotes de 20g',
    unidade_macos: 'maços',
    unidade_puffs: 'puffs',
    unidade_pods: 'pods de 10k',
    unidade_mg: 'mg',
    nic_bruta_note: function (dia, mes) {
      return '⚗️ Equivale a <strong>' + dia + ' mg</strong> de nicotina bruta por dia · <strong>' + mes + ' mg</strong> por mês';
    },

    risco_titulo: 'Indicadores de risco para a sua saúde',
    risco_faixa_label: 'Faixa de risco',
    risco_nicotina_titulo: 'Risco associado à nicotina',
    risco_combustao_titulo: 'Risco adicional da combustão',
    risco_combustao_desc: 'Estes riscos vêm dos produtos da combustão (alcatrão, monóxido de carbono, compostos cancerígenos) — não da nicotina em si.',
    risco_disclaimer: 'A categorização é uma estimativa baseada em mg de nicotina/dia, inspirada na escala de dependência de Fagerström. Não substitui avaliação médica.',
    erro_conexao: 'Erro de conexão. Tente novamente.',
    erro_default: 'Não foi possível calcular.',
  },
  en: {
    nav_calc: 'Calculator',
    nav_method: 'Methodology',
    lang_label: 'Language',
    kicker_intro: 'Raw nicotine equivalence',
    h1_title: 'What are<br>you smoking?',
    intro_sub: 'Pick what you consume, enter the amount, and see the equivalent in the other forms — per day and per month.',
    cat_enrolado: 'Rolling tobacco',
    cat_enrolado_desc: 'Cigarettes you roll by hand',
    cat_industrial: 'Factory cigarette',
    cat_industrial_desc: 'Pre-packaged cigarettes',
    cat_vape: 'Vape',
    cat_vape_desc: 'Disposable pod, counted in puffs',
    trocar: 'change category',
    lbl_quantos: 'How many cigarettes do you smoke?',
    lbl_periodo: 'In this period',
    freq_dia: 'Per day',
    freq_semana: 'Per week',
    freq_mes: 'Per month',
    lbl_vape_puffs: 'How many puffs does your vape have?',
    lbl_vape_dias: 'In how many days do you consume it all?',
    vape_hint: 'Assumed concentration: 20 mg/mL (the most common standard in Brazil).',
    btn_calc: 'Calculate equivalence',
    ver_metodologia: 'See methodology →',
    disclaimer: 'The values represent <strong>raw nicotine</strong> (total contained in the product), not the amount absorbed by the body. These are comparison estimates — there is no safe level of nicotine consumption. <a href="/metodologia" data-i18n="ver_metodologia">See methodology →</a>',
    footer: 'Informational estimates · not a substitute for medical advice',

    voce_consome: 'You consume: ',
    result_kicker: function (nome) { return 'Your ' + nome + ' consumption equals:'; },
    rotulo_por_dia: 'Per day',
    rotulo_por_mes: 'Per month',
    rotulo_pacotes_mes: 'Pouches/month',
    rotulo_macos_mes: 'Packs/month',
    rotulo_pods_mes: 'Pods/month',
    nome_enrolado: 'rolling tobacco',
    nome_industrial: 'factory cigarette',
    nome_vape: 'vape',
    card_enrolado: '🚬 Rolling tobacco',
    card_industrial: '📦 Factory cigarette',
    card_vape: '💨 Vape (10,000 puffs)',
    unidade_cigarros: 'cigarettes',
    unidade_pacotes: '20g pouches',
    unidade_macos: 'packs',
    unidade_puffs: 'puffs',
    unidade_pods: '10k pods',
    unidade_mg: 'mg',
    nic_bruta_note: function (dia, mes) {
      return '⚗️ Equals <strong>' + dia + ' mg</strong> of raw nicotine per day · <strong>' + mes + ' mg</strong> per month';
    },

    risco_titulo: 'Health risk indicators for your usage',
    risco_faixa_label: 'Risk band',
    risco_nicotina_titulo: 'Nicotine-related risks',
    risco_combustao_titulo: 'Additional risks from combustion',
    risco_combustao_desc: 'These risks come from combustion byproducts (tar, carbon monoxide, carcinogenic compounds) — not from nicotine itself.',
    risco_disclaimer: 'Categorization is an estimate based on mg of nicotine/day, inspired by the Fagerström dependence scale. Not a substitute for medical assessment.',
    erro_conexao: 'Connection error. Please try again.',
    erro_default: 'Calculation failed.',
  },
};

function t(key) { return I18N[lang][key]; }

// ---------- Aplicar idioma a elementos estáticos ----------
function applyLang() {
  document.documentElement.lang = lang === 'pt' ? 'pt-BR' : 'en-US';

  document.querySelectorAll('[data-i18n]').forEach(function (el) {
    const key = el.dataset.i18n;
    const val = I18N[lang][key];
    if (typeof val === 'string') el.innerHTML = val;
  });

  // Mostra blocos específicos por idioma na metodologia
  document.querySelectorAll('[data-lang]').forEach(function (el) {
    el.hidden = el.dataset.lang !== lang;
  });

  // Se já houver resultado renderizado, re-renderiza com a nova língua
  if (lastDados) renderResultados(lastDados);

  // Atualiza títulos dinâmicos do form, se estiver aberto
  if (categoria) {
    const nome = I18N[lang]['cat_' + (categoria === 'industrializado' ? 'industrial' : categoria === 'enrolado' ? 'enrolado' : 'vape')];
    document.getElementById('formTitle').textContent = t('voce_consome') + nome;
  }
}

// ---------- Dropdown de idioma ----------
const langDropdown = document.getElementById('langDropdown');
if (langDropdown) {
  langDropdown.value = lang;
  langDropdown.addEventListener('change', function (e) {
    lang = e.target.value === 'en' ? 'en' : 'pt';
    localStorage.setItem('nicostack_lang', lang);
    applyLang();
  });
}

// ---------- Seleção de categoria (no-op fora da página da calculadora) ----------
document.querySelectorAll('.card').forEach(function (card) {
  card.addEventListener('click', function () {
    categoria = card.dataset.cat;
    document.querySelectorAll('.card').forEach(function (c) {
      c.classList.toggle('selected', c === card);
    });
    abrirFormulario();
  });
});

function abrirFormulario() {
  const cfg = CONFIG[categoria];
  const nomeCat = I18N[lang]['cat_' + (categoria === 'industrializado' ? 'industrial' : categoria === 'enrolado' ? 'enrolado' : 'vape')];
  document.getElementById('formTitle').textContent = t('voce_consome') + nomeCat;

  document.getElementById('formCigarro').classList.toggle('hidden', cfg.form !== 'formCigarro');
  document.getElementById('formVape').classList.toggle('hidden', cfg.form !== 'formVape');

  document.getElementById('formPanel').classList.remove('hidden');
  document.getElementById('results').classList.add('hidden');
  esconderErro();
  document.getElementById('formPanel').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// ---------- Trocar categoria ----------
const trocarBtn = document.getElementById('trocarBtn');
if (trocarBtn) {
  trocarBtn.addEventListener('click', function () {
    document.getElementById('formPanel').classList.add('hidden');
    document.getElementById('results').classList.add('hidden');
    document.querySelectorAll('.card').forEach(function (c) { c.classList.remove('selected'); });
    categoria = null;
    lastDados = null;
    document.getElementById('cards').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  });
}

// ---------- Calcular ----------
const calcBtn = document.getElementById('calcBtn');
if (calcBtn) calcBtn.addEventListener('click', calcular);

async function calcular() {
  esconderErro();
  if (!categoria) return;

  let payload = { origem: categoria };
  if (categoria === 'vape') {
    payload.total_puffs = document.getElementById('vapePuffs').value;
    payload.dias = document.getElementById('vapeDias').value;
  } else {
    payload.quantidade = document.getElementById('cigQtd').value;
    payload.frequencia = document.getElementById('cigFreq').value;
  }

  try {
    const resp = await fetch('/api/calcular', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    const dados = await resp.json();
    if (!resp.ok) {
      mostrarErro(dados.erro || t('erro_default'));
      return;
    }
    lastDados = dados;
    renderResultados(dados);
  } catch (e) {
    mostrarErro(t('erro_conexao'));
  }
}

// ---------- Renderização dos resultados ----------
function renderResultados(dados) {
  const r = dados.resultados;
  const origem = dados.origem;
  const grid = document.getElementById('resultGrid');
  grid.innerHTML = '';

  const nomeOrigem = I18N[lang]['nome_' + (origem === 'industrializado' ? 'industrial' : origem)];
  document.getElementById('resultKicker').textContent = t('result_kicker')(nomeOrigem);

  if (origem !== 'enrolado') {
    grid.appendChild(cardResultado('equiv', t('card_enrolado'), [
      [t('rotulo_por_dia'),     fmt(r.enrolado.dia),         t('unidade_cigarros')],
      [t('rotulo_por_mes'),     fmt(r.enrolado.mes),         t('unidade_cigarros')],
      [t('rotulo_pacotes_mes'), fmt(r.enrolado.pacotes_mes), t('unidade_pacotes')],
    ]));
  }
  if (origem !== 'industrializado') {
    grid.appendChild(cardResultado('equiv', t('card_industrial'), [
      [t('rotulo_por_dia'),   fmt(r.industrializado.cigarros_dia), t('unidade_cigarros')],
      [t('rotulo_por_mes'),   fmt(r.industrializado.cigarros_mes), t('unidade_cigarros')],
      [t('rotulo_macos_mes'), fmt(r.industrializado.macos_mes),    t('unidade_macos')],
    ]));
  }
  if (origem !== 'vape') {
    grid.appendChild(cardResultado('equiv', t('card_vape'), [
      [t('rotulo_por_dia'),  fmt(r.vape.puffs_dia), t('unidade_puffs')],
      [t('rotulo_por_mes'),  fmt(r.vape.puffs_mes), t('unidade_puffs')],
      [t('rotulo_pods_mes'), fmt(r.vape.pods_mes),  t('unidade_pods')],
    ]));
  }

  const nic = r.nicotina_bruta;
  document.getElementById('nicBrutaNote').innerHTML = t('nic_bruta_note')(fmt(nic.dia), fmt(nic.mes));

  renderRisco(dados.perfil_risco);

  document.getElementById('results').classList.remove('hidden');
  document.getElementById('results').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function renderRisco(perfil) {
  const root = document.getElementById('riskSection');
  if (!perfil) { root.innerHTML = ''; return; }

  const faixaLabel = perfil.labels_faixa[lang];
  const indicadoresNic = perfil.indicadores_nicotina[lang];
  const indicadoresComb = perfil.indicadores_combustao ? perfil.indicadores_combustao[lang] : null;

  let html = '';
  html += '<h2 class="risk-title">' + t('risco_titulo') + '</h2>';
  html += '<div class="risk-badge risk-level-' + perfil.nivel + '">';
  html += '  <span class="risk-badge-label">' + t('risco_faixa_label') + '</span>';
  html += '  <span class="risk-badge-value">' + faixaLabel + '</span>';
  html += '</div>';

  html += '<h3 class="risk-subtitle">' + t('risco_nicotina_titulo') + '</h3>';
  html += renderRiscoTabela(indicadoresNic);

  if (indicadoresComb) {
    html += '<h3 class="risk-subtitle">' + t('risco_combustao_titulo') + '</h3>';
    html += '<p class="risk-section-note">' + t('risco_combustao_desc') + '</p>';
    html += renderRiscoTabela(indicadoresComb);
  }

  html += '<p class="risk-footnote">' + t('risco_disclaimer') + '</p>';
  root.innerHTML = html;
}

function renderRiscoTabela(linhas) {
  let html = '<table class="risk-table"><tbody>';
  linhas.forEach(function (linha) {
    html += '<tr>';
    html += '<th scope="row">' + escapeHtml(linha.label) + '</th>';
    html += '<td>' + escapeHtml(linha.descricao) + '</td>';
    html += '</tr>';
  });
  html += '</tbody></table>';
  return html;
}

function cardResultado(classe, label, linhas) {
  const div = document.createElement('div');
  div.className = 'result-card' + (classe ? ' ' + classe : '');

  const lbl = document.createElement('div');
  lbl.className = 'rc-label';
  lbl.textContent = label;
  div.appendChild(lbl);

  linhas.forEach(function (linha) {
    const row = document.createElement('div');
    row.className = 'rc-row';

    const p = document.createElement('span');
    p.className = 'rc-period';
    p.textContent = linha[0];

    const v = document.createElement('span');
    v.className = 'rc-value';
    v.textContent = linha[1];
    const small = document.createElement('small');
    small.textContent = linha[2];
    v.appendChild(small);

    row.appendChild(p);
    row.appendChild(v);
    div.appendChild(row);
  });
  return div;
}

// ---------- Utilitários ----------
function fmt(n) {
  const locale = lang === 'en' ? 'en-US' : 'pt-BR';
  if (n >= 100) return Math.round(n).toLocaleString(locale);
  if (Number.isInteger(n)) return n.toLocaleString(locale);
  return n.toLocaleString(locale, { minimumFractionDigits: 1, maximumFractionDigits: 2 });
}

function escapeHtml(s) {
  return String(s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function mostrarErro(msg) {
  const el = document.getElementById('errorMsg');
  el.textContent = msg;
  el.classList.remove('hidden');
}

function esconderErro() {
  document.getElementById('errorMsg').classList.add('hidden');
}

// ---------- Inicialização ----------
applyLang();
