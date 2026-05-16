'use strict';

// Estado: categoria de origem escolhida
let categoria = null;

const CONFIG = {
  enrolado:        { titulo: 'Tabaco enrolado',       form: 'formCigarro' },
  industrializado: { titulo: 'Cigarro industrializado', form: 'formCigarro' },
  vape:            { titulo: 'Vape',                   form: 'formVape' },
};

const NOMES = {
  enrolado: 'tabaco enrolado',
  industrializado: 'cigarro industrializado',
  vape: 'vape',
};

// ---------- Seleção de categoria ----------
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
  document.getElementById('formTitle').textContent = 'Você consome: ' + cfg.titulo;

  // Alterna o bloco de campos correto
  document.getElementById('formCigarro').classList.toggle('hidden', cfg.form !== 'formCigarro');
  document.getElementById('formVape').classList.toggle('hidden', cfg.form !== 'formVape');

  document.getElementById('formPanel').classList.remove('hidden');
  document.getElementById('results').classList.add('hidden');
  esconderErro();

  document.getElementById('formPanel').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// ---------- Trocar categoria ----------
document.getElementById('trocarBtn').addEventListener('click', function () {
  document.getElementById('formPanel').classList.add('hidden');
  document.getElementById('results').classList.add('hidden');
  document.querySelectorAll('.card').forEach(function (c) { c.classList.remove('selected'); });
  categoria = null;
  document.getElementById('cards').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
});

// ---------- Calcular ----------
document.getElementById('calcBtn').addEventListener('click', calcular);

async function calcular() {
  esconderErro();
  if (!categoria) return;

  // Monta o payload conforme a categoria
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
      mostrarErro(dados.erro || 'Não foi possível calcular.');
      return;
    }
    renderResultados(dados);
  } catch (e) {
    mostrarErro('Erro de conexão. Tente novamente.');
  }
}

// ---------- Renderização dos resultados ----------
function renderResultados(dados) {
  const r = dados.resultados;
  const origem = dados.origem;
  const grid = document.getElementById('resultGrid');
  grid.innerHTML = '';

  document.getElementById('resultKicker').textContent =
    'Seu consumo de ' + NOMES[origem] + ' equivale a:';

  // Cards das outras categorias (omite a própria categoria de origem) — são o destaque
  if (origem !== 'enrolado') {
    grid.appendChild(cardResultado('equiv', '🚬 Tabaco enrolado', [
      ['Por dia', fmt(r.enrolado.dia), 'cigarros'],
      ['Por mês', fmt(r.enrolado.mes), 'cigarros'],
      ['Pacotes/mês', fmt(r.enrolado.pacotes_mes), 'pacotes de 20g'],
    ]));
  }

  if (origem !== 'industrializado') {
    grid.appendChild(cardResultado('equiv', '📦 Cigarro industrializado', [
      ['Por dia', fmt(r.industrializado.cigarros_dia), 'cigarros'],
      ['Por mês', fmt(r.industrializado.cigarros_mes), 'cigarros'],
      ['Maços/mês', fmt(r.industrializado.macos_mes), 'maços'],
    ]));
  }

  if (origem !== 'vape') {
    grid.appendChild(cardResultado('equiv', '💨 Vape (10.000 puffs)', [
      ['Por dia', fmt(r.vape.puffs_dia), 'puffs'],
      ['Por mês', fmt(r.vape.puffs_mes), 'puffs'],
      ['Pods/mês', fmt(r.vape.pods_mes), 'pods de 10k'],
    ]));
  }

  // Nicotina bruta vira nota discreta abaixo do destaque
  const nic = r.nicotina_bruta;
  document.getElementById('nicBrutaNote').innerHTML =
    '⚗️ Equivale a <strong>' + fmt(nic.dia) + ' mg</strong> de nicotina bruta por dia · ' +
    '<strong>' + fmt(nic.mes) + ' mg</strong> por mês';

  document.getElementById('results').classList.remove('hidden');
  document.getElementById('results').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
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
  // Formata número com separador BR; mostra decimais só quando relevante
  if (n >= 100) return Math.round(n).toLocaleString('pt-BR');
  if (Number.isInteger(n)) return n.toLocaleString('pt-BR');
  return n.toLocaleString('pt-BR', { minimumFractionDigits: 1, maximumFractionDigits: 2 });
}

function mostrarErro(msg) {
  const el = document.getElementById('errorMsg');
  el.textContent = msg;
  el.classList.remove('hidden');
}

function esconderErro() {
  document.getElementById('errorMsg').classList.add('hidden');
}
