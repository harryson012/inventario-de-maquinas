"""Aparência do relatório: estilo (CSS), ícones e o código das abas.

Visual de peças de montar, o mesmo do Harry Blocks: barra amarela no topo,
bordas grossas, sombras sólidas, vermelho e amarelo.
"""

ESTILO = """
:root { --tinta:#1b1d2e; --amarelo:#ffc928; --vermelho:#e8322a; --laranja:#ff8a00; --verde:#19b36b;
  --fundo:#fff7e3; --superficie:#fff; --superficie-2:#fff1cc; --texto:#1b1d2e; --texto-2:#34374f; --mudo:#6e6a7c;
  --titulo:"Segoe UI Black","Segoe UI Variable Display","Arial Black",system-ui,sans-serif; }
html[data-modo=escuro] { --tinta:#05060c; --vermelho:#e23b32; --fundo:#1c1615; --superficie:#2a2120;
  --superficie-2:#382c2a; --texto:#f7f1e6; --texto-2:#e2d8cc; --mudo:#b5a89e; color-scheme:dark; }
* { box-sizing:border-box; }
body { margin:0; min-height:100vh; font:14px/1.45 "Segoe UI Variable Text","Segoe UI",system-ui,sans-serif;
  color:var(--texto); background:var(--fundo) radial-gradient(color-mix(in srgb,var(--texto) 9%,transparent) 1.2px,transparent 1.3px) 0 0/22px 22px; }
h1,h2,h3 { margin:0; font-family:var(--titulo); font-weight:900; text-transform:uppercase; letter-spacing:-.01em; }
button,input { font:inherit; color:inherit; } button { cursor:pointer; }
:focus-visible { outline:3px solid var(--laranja); outline-offset:2px; }
.ic { width:18px; height:18px; flex:none; fill:none; stroke:currentColor; stroke-width:2.2; stroke-linecap:round; stroke-linejoin:round; }

.nav { position:sticky; top:0; z-index:5; display:flex; align-items:center; gap:18px; padding:12px 26px 14px;
  background:var(--amarelo); color:#1b1d2e; border-bottom:3px solid var(--tinta); }
.marca { display:flex; align-items:center; gap:10px; }
.marca strong { display:block; font:900 20px/1.1 var(--titulo); text-transform:uppercase; letter-spacing:-.02em; }
.marca span { color:#4e4733; font-weight:600; font-size:12.5px; }
.bloco { width:54px; height:46px; overflow:visible; }
.bloco rect { fill:#e8322a; stroke:#1b1d2e; stroke-width:2.5; }
.bloco text { font:900 17px "Segoe UI Black","Arial Black",sans-serif; fill:#fff; }
.abas { display:flex; gap:8px; margin:0 auto; }
.aba { display:flex; align-items:center; gap:8px; padding:8px 15px; border-radius:12px; border:2.5px solid transparent;
  background:none; font-weight:800; white-space:nowrap; }
.aba:hover { background:rgba(255,255,255,.45); }
.aba[aria-selected=true] { background:#fff; border-color:#1b1d2e; box-shadow:3px 3px 0 #1b1d2e; transform:translate(-1px,-1px); }
.aba b { background:#e8322a; color:#fff; border:2px solid #1b1d2e; border-radius:99px; padding:0 7px; font-size:12px; }
.acoes { display:flex; gap:10px; }
.acao { display:flex; align-items:center; gap:8px; height:40px; padding:0 14px; border:2.5px solid #1b1d2e; border-radius:12px; background:#fff;
  font-weight:800; white-space:nowrap; }
.acao.nova { background:#e8322a; color:#fff; box-shadow:3px 3px 0 #1b1d2e; }
.modo { display:grid; place-items:center; width:40px; height:40px; border-radius:12px; border:2.5px solid #1b1d2e; background:#fff; }

main { max-width:1320px; margin:0 auto; padding:28px 36px 20px; }
.vista[hidden] { display:none; }
.vista > * + * { margin-top:22px; }
.vista-topo h1 { font-size:30px; } .vista-topo p { margin:4px 0 0; color:var(--texto-2); max-width:75ch; }
.cartao { background:var(--superficie); border:2.5px solid var(--tinta); border-radius:14px; box-shadow:4px 4px 0 var(--tinta); padding:20px; }
.cartao h3 { font-size:14px; letter-spacing:.02em; margin-bottom:14px; }

.destaque { position:relative; display:flex; align-items:center; justify-content:space-between; gap:28px; padding:32px 36px;
  background:var(--vermelho); color:#fff; border:3px solid var(--tinta); border-radius:14px; box-shadow:6px 6px 0 var(--tinta); }
.destaque .sobre { font-weight:700; font-size:13px; }
.destaque h1 { font-size:clamp(28px,4vw,42px); line-height:1.1; margin:4px 0 8px; overflow-wrap:anywhere; }
.selo { flex:none; text-align:center; background:var(--amarelo); color:#1b1d2e; border:3px solid var(--tinta); border-radius:14px;
  box-shadow:4px 4px 0 var(--tinta); padding:14px 24px; transform:rotate(-2deg); font-weight:700; }
.selo b { display:block; font:900 44px/1 var(--titulo); }

.numeros { display:grid; grid-template-columns:repeat(4,1fr); gap:18px; }
.numero { display:grid; grid-template-columns:auto 1fr; column-gap:14px; align-items:center; padding:16px 18px; text-align:left; }
.numero .caixa { grid-row:span 2; display:grid; place-items:center; width:46px; height:46px; border-radius:12px; border:2.5px solid var(--tinta); }
.numero strong { font:900 26px/1.1 var(--titulo); } .numero > span:last-child { color:var(--texto-2); }
.c-verm { background:var(--vermelho); color:#fff; } .c-lar { background:var(--laranja); color:#1b1d2e; }
.c-verd { background:var(--verde); color:#1b1d2e; } .c-ama { background:var(--amarelo); color:#1b1d2e; }

.duas { display:grid; grid-template-columns:1.25fr 1fr; gap:22px; align-items:start; }
.lista { list-style:none; margin:0; padding:0; display:grid; gap:10px; }
.lista li { display:flex; gap:12px; align-items:center; padding:10px 14px; border:2px solid var(--tinta); border-radius:10px;
  background:var(--superficie-2); font-weight:600; overflow-wrap:anywhere; }
.lista .ponto { width:14px; height:14px; border-radius:4px; border:2px solid var(--tinta); flex:none; }
dl { margin:0; display:grid; grid-template-columns:auto 1fr; gap:9px 18px; }
dt { color:var(--mudo); font-weight:600; } dd { margin:0; font-weight:600; overflow-wrap:anywhere; }

.barra { height:16px; border:2px solid var(--tinta); border-radius:99px; background:var(--superficie-2); overflow:hidden; }
.barra i { display:block; height:100%; border-right:2px solid var(--tinta); }
.ok { background:var(--verde); } .atencao { background:var(--amarelo); } .critico { background:var(--vermelho); }
.discos { display:grid; grid-template-columns:repeat(auto-fill,minmax(320px,1fr)); gap:20px; }
.disco-topo { display:flex; justify-content:space-between; align-items:baseline; margin-bottom:12px; }
.disco-topo strong { font:900 24px/1 var(--titulo); } .disco p { margin:10px 0 0; color:var(--texto-2); }

.etiqueta { display:inline-block; padding:2px 10px; border:2px solid var(--tinta); border-radius:99px; font-weight:800; font-size:12px;
  white-space:nowrap; background:var(--superficie); color:var(--texto); }
.s-problema { background:var(--vermelho); color:#fff; } .s-desatualizado { background:var(--laranja); color:#1b1d2e; }
.s-conferir { background:var(--superficie-2); }
.s-antigo { background:var(--amarelo); color:#1b1d2e; } .s-ok { background:var(--verde); color:#1b1d2e; }

.aviso { display:flex; gap:14px; align-items:center; padding:14px 18px; border:2.5px solid var(--tinta); border-radius:14px;
  box-shadow:4px 4px 0 var(--tinta); background:var(--superficie); font-weight:600; }
.aviso .ic { width:26px; height:26px; } .aviso.bom { background:var(--verde); color:#1b1d2e; } .aviso.duvida { background:var(--amarelo); color:#1b1d2e; }
.pecas { display:grid; grid-template-columns:repeat(auto-fill,minmax(360px,1fr)); gap:18px; }
.peca { padding:16px 18px; } .peca.s-t-problema { border-top:9px solid var(--vermelho); } .peca.s-t-desatualizado { border-top:9px solid var(--laranja); }
.peca h2 { font:800 16px/1.3 "Segoe UI",system-ui,sans-serif; text-transform:none; margin:8px 0 10px; letter-spacing:0; overflow-wrap:anywhere; }
.peca h2 small { display:block; color:var(--mudo); font-weight:600; font-size:12.5px; }
.troca { display:flex; align-items:center; gap:10px; }
.troca div { flex:1; min-width:0; padding:8px 12px; border:2px solid var(--tinta); border-radius:10px; background:var(--superficie-2); overflow-wrap:anywhere; }
.troca div:last-child { background:var(--verde); color:#1b1d2e; } .troca small { display:block; } .troca b { font-size:15px; }
.peca p { margin:0 0 10px; color:var(--texto-2); }
.passos { margin:0; padding-left:20px; display:grid; gap:6px; }
.btn { display:inline-flex; align-items:center; gap:8px; margin-top:14px; padding:9px 16px; background:var(--vermelho); color:#fff; text-decoration:none;
  border:2.5px solid var(--tinta); border-radius:10px; box-shadow:3px 3px 0 var(--tinta); font-weight:800; }
.btn:hover { transform:translate(-1px,-1px); box-shadow:4px 4px 0 var(--tinta); } .btn:active { transform:translate(2px,2px); box-shadow:1px 1px 0 var(--tinta); }

.ferramentas { display:flex; flex-wrap:wrap; gap:10px; align-items:center; }
.busca { flex:1 1 260px; max-width:380px; padding:9px 14px; border:2px solid var(--tinta); border-radius:10px; background:var(--superficie); }
.chip { padding:6px 14px; border:2px solid var(--tinta); border-radius:99px; background:var(--superficie); font-weight:700; }
.chip[aria-pressed=true] { background:var(--vermelho); color:#fff; }
.tabela { padding:0; overflow:auto; } table { width:100%; border-collapse:collapse; }
th { text-align:left; background:var(--amarelo); color:#1b1d2e; font-weight:900; padding:11px 16px; border-bottom:2.5px solid var(--tinta); }
td { padding:10px 16px; border-bottom:2px solid color-mix(in srgb,var(--texto) 13%,transparent); overflow-wrap:anywhere; }
tr:last-child td { border-bottom:0; } td small { color:var(--mudo); display:block; }
td a { color:inherit; font-weight:700; }
td.fixo { white-space:nowrap; }
.nada { padding:18px; margin:0; color:var(--texto-2); font-weight:600; }
dialog { width:min(620px,calc(100vw - 32px)); max-height:calc(100vh - 40px); overflow:auto; padding:24px; color:var(--texto); background:var(--superficie);
  border:3px solid var(--tinta); border-radius:14px; box-shadow:8px 8px 0 var(--tinta); }
dialog::backdrop { background:rgba(10,10,20,.55); }
dialog h2 { font-size:20px; margin-bottom:10px; } dialog p, dialog ul { margin:0 0 14px; } dialog label { font-weight:800; display:block; margin-bottom:6px; }
dialog textarea { width:100%; min-height:96px; padding:10px 12px; font:inherit; color:inherit; background:var(--superficie-2); border:2px solid var(--tinta); border-radius:10px; resize:vertical; }
dialog img { display:block; width:100%; max-height:230px; object-fit:cover; object-position:top; border:2px solid var(--tinta); border-radius:10px; margin:14px 0 6px; }
.botoes { display:flex; justify-content:flex-end; gap:12px; margin-top:6px; } .btn.claro { background:var(--superficie); color:var(--texto); }
.btn:disabled { opacity:.5; pointer-events:none; }
[hidden] { display:none !important; }
footer { max-width:1320px; margin:0 auto; padding:6px 36px 30px; color:var(--mudo); font-size:12.5px; }

@media (max-width:1240px) { .acao span { display:none; } .acao { padding:0 10px; } }
@media (max-width:1080px) { .aba span { display:none; } .numeros { grid-template-columns:1fr 1fr; } .duas { grid-template-columns:1fr; } }
@media (max-width:640px) { .nav { padding:10px 14px; gap:10px; flex-wrap:wrap; } main { padding:18px 16px; } .abas { order:3; margin:0; } .aba { padding:8px 11px; }
  .acoes { margin-left:auto; } .destaque { flex-direction:column; align-items:flex-start; padding:24px 22px; } .numeros,.pecas,.discos { grid-template-columns:1fr; }
  .troca { gap:6px; } .troca div { padding:8px; } .troca b { font-size:13px; } }
@media print { .abas,.acoes,.ferramentas,.btn { display:none; } .nav { position:static; } .vista[hidden] { display:block; } .vista { margin-bottom:26px; } }
"""

SCRIPT = """
(function () {
  var raiz = document.documentElement, abas = [].slice.call(document.querySelectorAll('.aba'));
  function abrir(nome) {
    if (!document.getElementById('v-' + nome)) nome = 'painel';
    abas.forEach(function (a) { a.setAttribute('aria-selected', String(a.dataset.vista === nome)); });
    document.querySelectorAll('.vista').forEach(function (v) { v.hidden = v.id !== 'v-' + nome; });
    window.scrollTo(0, 0);
  }
  document.querySelectorAll('[data-vista]').forEach(function (a) {
    a.addEventListener('click', function () { location.hash = a.dataset.vista; });
  });
  window.addEventListener('hashchange', function () { abrir(location.hash.slice(1)); });
  abrir(location.hash.slice(1));

  document.querySelector('.modo').addEventListener('click', function () {
    raiz.dataset.modo = raiz.dataset.modo === 'escuro' ? 'claro' : 'escuro';
    try { localStorage.setItem('modo', raiz.dataset.modo); } catch (e) {}
  });

  document.querySelectorAll('.filtravel').forEach(function (area) {
    var busca = area.querySelector('.busca'), chips = [].slice.call(area.querySelectorAll('.chip')), nada = area.querySelector('.nada');
    function filtrar() {
      var termo = busca.value.toLowerCase(), chip = area.querySelector('.chip[aria-pressed=true]');
      var situacao = chip ? chip.dataset.situacao : '', visiveis = 0;
      area.querySelectorAll('tbody tr').forEach(function (l) {
        var ok = l.textContent.toLowerCase().indexOf(termo) >= 0 && (!situacao || l.dataset.situacao === situacao);
        l.hidden = !ok; if (ok) visiveis++;
      });
      nada.hidden = visiveis > 0;
    }
    busca.addEventListener('input', filtrar);
    chips.forEach(function (c) { c.addEventListener('click', function () {
      chips.forEach(function (o) { o.setAttribute('aria-pressed', String(o === c)); }); filtrar();
    }); });
  });
})();
"""

SCRIPT_BOTOES = """
(function () {
  var ligado = location.protocol === 'http:', base = location.pathname, el = function (i) { return document.getElementById(i); };
  var PAGINA = 'https://github.com/harryson012/inventario-de-maquinas/releases/latest';
  function chamar(acao, dados) {
    return fetch(base + acao, { method: 'POST', body: JSON.stringify(dados || {}) }).then(
      function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.erro || 'erro'); return j; }); },
      function () { throw new Error('o programa foi fechado. Abra o InventarioDeMaquinas.exe de novo.'); });
  }
  function fechado(caixa, texto) { caixa.textContent = texto; }
  document.querySelectorAll('[data-fechar]').forEach(function (b) { b.addEventListener('click', function () { b.closest('dialog').close(); }); });

  // Atualizar
  var bAtu = el('b-atualizar'), tAtu = el('t-atualizar'), instalar = el('instalar'), nova = '';
  function mostrarVersao(v) {
    nova = v.nova ? v.versao : '';
    if (nova) { bAtu.classList.add('nova'); bAtu.querySelector('span').textContent = 'Atualizar para ' + nova; bAtu.title = 'Atualizar para ' + nova; }
  }
  if (ligado) chamar('versao').then(mostrarVersao, function () {});
  bAtu.addEventListener('click', function () {
    el('d-atualizar').showModal(); instalar.hidden = true;
    if (!ligado) { tAtu.innerHTML = 'Este é um relatório salvo. Para atualizar, abra o programa ou baixe em <a href="' + PAGINA + '" target="_blank" rel="noopener">GitHub</a>.'; return; }
    fechado(tAtu, 'Procurando versão nova...');
    chamar('versao').then(function (v) {
      mostrarVersao(v);
      if (!nova) return fechado(tAtu, 'Você já está na versão mais nova.');
      fechado(tAtu, 'A versão ' + nova + ' está disponível. O programa baixa, instala e abre de novo sozinho.'); instalar.hidden = false;
    }).catch(function (e) { fechado(tAtu, 'Não deu para procurar: ' + e.message); });
  });
  function acompanhar() {
    chamar('progresso').then(function (s) {
      el('barra-atualizar').firstChild.style.width = s.pct + '%';
      if (s.fase === 'baixando') { fechado(tAtu, 'Baixando: ' + s.pct + '%'); return setTimeout(acompanhar, 400); }
      el('barra-atualizar').hidden = true;
      if (s.fase === 'pronto') return fechado(tAtu, 'Versão ' + s.mensagem + ' instalada. O programa vai abrir de novo em outra janela. Pode fechar esta.');
      if (s.fase === 'em-dia') return fechado(tAtu, 'Você já está na versão mais nova.');
      fechado(tAtu, 'Não deu para atualizar: ' + s.mensagem); instalar.hidden = false;
    }).catch(function (e) { el('barra-atualizar').hidden = true; fechado(tAtu, 'Não deu para acompanhar: ' + e.message); });
  }
  instalar.addEventListener('click', function () {
    instalar.hidden = true; el('barra-atualizar').hidden = false; fechado(tAtu, 'Começando...');
    chamar('atualizar').then(acompanhar, function (e) { el('barra-atualizar').hidden = true; fechado(tAtu, 'Não deu para atualizar: ' + e.message); });
  });

  // Enviar relatório
  var enviar = el('enviar'), tRel = el('t-relatorio'), foto = el('foto');
  el('b-relatorio').addEventListener('click', function () {
    el('d-relatorio').showModal(); foto.hidden = true; el('form-relatorio').hidden = !ligado; enviar.hidden = !ligado;
    if (!ligado) return fechado(tRel, 'Este é um relatório salvo. Para enviar um problema, abra o programa e use este botão por lá.');
    enviar.disabled = true; fechado(tRel, 'Tirando o print...');
    var aba = document.querySelector('.aba[aria-selected=true]').dataset.vista;
    chamar('print', { vista: aba }).then(function () {
      foto.src = base + 'print.png?' + Date.now(); foto.hidden = false; fechado(tRel, 'Este é o print que vai junto:');
    }).catch(function (e) { fechado(tRel, 'O relatório vai sem print: ' + e.message); }).then(function () { enviar.disabled = false; });
  });
  enviar.addEventListener('click', function () {
    enviar.disabled = true;
    chamar('relatorio', { descricao: el('descricao').value }).then(function (r) {
      el('form-relatorio').hidden = true; foto.hidden = true; enviar.hidden = true;
      fechado(tRel, r.copiado ? 'O GitHub abriu no navegador e o print já está copiado. Clique abaixo de "Print", aperte Ctrl+V, espere a imagem carregar e clique em Create.'
        : 'O GitHub abriu no navegador com o texto pronto, mas não deu para copiar o print. Clique em Create para enviar.');
    }).catch(function (e) { enviar.disabled = false; fechado(tRel, 'Não deu para enviar: ' + e.message); });
  });

  var novidades = el('d-novidades'); if (novidades && ligado) novidades.showModal();
})();
"""

# Roda antes de a página aparecer, para não piscar no modo errado.
SCRIPT_MODO = """
(function () { var m; try { m = localStorage.getItem('modo'); } catch (e) {}
document.documentElement.dataset.modo = m || (matchMedia('(prefers-color-scheme: dark)').matches ? 'escuro' : 'claro'); })();
"""

LOGO = ("<svg viewBox='0 0 48 40' class='bloco' aria-hidden='true'><rect x='6' y='2' width='12' height='7' rx='2.5'/>"
        "<rect x='30' y='2' width='12' height='7' rx='2.5'/><rect x='1' y='7' width='46' height='31' rx='6'/>"
        "<text x='24' y='29' text-anchor='middle'>PC</text></svg>")

_ICONES = {
    "painel": "<rect x='3' y='3' width='8' height='8' rx='2'/><rect x='13' y='3' width='8' height='8' rx='2'/><rect x='3' y='13' width='8' height='8' rx='2'/><rect x='13' y='13' width='8' height='8' rx='2'/>",
    "drivers": "<rect x='6' y='6' width='12' height='12' rx='2'/><path d='M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4'/>",
    "discos": "<rect x='3' y='13' width='18' height='7' rx='2'/><path d='M5 13l2-8h10l2 8M7 16.5h.01'/>",
    "programas": "<rect x='3' y='4' width='18' height='16' rx='2'/><path d='M3 9h18M7 6.5h.01'/>",
    "alerta": "<path d='M12 3l10 18H2zM12 10v5M12 18h.01'/>",
    "atualizar": "<path d='M12 20V5M5 12l7-7 7 7'/>",
    "memoria": "<rect x='2' y='7' width='20' height='10' rx='2'/><path d='M7 7v5M12 7v5M17 7v5M6 17v3M18 17v3'/>",
    "certo": "<path d='M4 13l5 5L20 6'/>",
    "enviar": "<path d='M4 5h16v12H9l-5 4z'/><path d='M12 8v3M12 14h.01'/>",
    "seta": "<path d='M4 12h15M13 6l6 6-6 6'/>",
    "modo": "<circle cx='12' cy='12' r='9'/><path d='M12 3v18a9 9 0 0 0 0-18z' fill='currentColor'/>",
}


def icone(nome):
    return f"<svg class='ic' viewBox='0 0 24 24' aria-hidden='true'>{_ICONES[nome]}</svg>"
