"""Aparência do relatório: estilo (CSS), ícones e o código das abas.

Visual de peças de montar, o mesmo do Harry Blocks: barra amarela no topo,
bordas grossas, sombras sólidas, vermelho e amarelo.
"""

ESTILO = """
:root { --tinta:#1b1d2e; --amarelo:#ffc928; --vermelho:#e8322a; --laranja:#ff8a00; --verde:#19b36b;
  --fundo:#fff7e3; --superficie:#fff; --superficie-2:#fff1cc; --texto:#1b1d2e; --texto-2:#34374f; --mudo:#6e6a7c;
  --cor:#e8322a; --barra:#ffc928;
  --titulo:"Segoe UI Black","Segoe UI Variable Display","Arial Black",system-ui,sans-serif; }
[data-amostra=padrao] { --cor:#e8322a; --barra:#ffc928; }
html[data-cor=roxo], [data-amostra=roxo] { --cor:#6c4df6; --barra:#b9a9fb; } html[data-cor=azul], [data-amostra=azul] { --cor:#2563eb; --barra:#93b4f8; }
html[data-cor=verde], [data-amostra=verde] { --cor:#15803d; --barra:#86d9a5; } html[data-cor=vermelho], [data-amostra=vermelho] { --cor:#dc2626; --barra:#f2a0a0; }
html[data-cor=laranja], [data-amostra=laranja] { --cor:#c2410c; --barra:#f7b48c; } html[data-cor=rosa], [data-amostra=rosa] { --cor:#db2777; --barra:#f0a1c6; }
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
  background:var(--barra); color:#1b1d2e; border-bottom:3px solid var(--tinta); }
.marca { display:flex; align-items:center; gap:10px; }
.marca strong { display:block; font:900 20px/1.1 var(--titulo); text-transform:uppercase; letter-spacing:-.02em; }
.marca span { color:#34303a; font-weight:600; font-size:12.5px; }
.bloco { width:54px; height:46px; overflow:visible; }
.bloco rect { fill:var(--cor); stroke:#1b1d2e; stroke-width:2.5; }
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
.acao.nova { background:var(--cor); color:#fff; box-shadow:3px 3px 0 #1b1d2e; }
.modo { display:grid; place-items:center; width:40px; height:40px; border-radius:12px; border:2.5px solid #1b1d2e; background:#fff; }

main { max-width:1320px; margin:0 auto; padding:28px 36px 20px; }
.vista[hidden] { display:none; }
.vista > * + * { margin-top:22px; }
.vista-topo h1 { font-size:30px; } .vista-topo p { margin:4px 0 0; color:var(--texto-2); max-width:75ch; }
.cartao { background:var(--superficie); border:2.5px solid var(--tinta); border-radius:14px; box-shadow:4px 4px 0 var(--tinta); padding:20px; }
.cartao h3 { font-size:14px; letter-spacing:.02em; margin-bottom:14px; }

.destaque { position:relative; display:flex; align-items:center; justify-content:space-between; gap:28px; padding:32px 36px;
  background:var(--cor); color:#fff; border:3px solid var(--tinta); border-radius:14px; box-shadow:6px 6px 0 var(--tinta); }
.destaque .sobre { font-weight:700; font-size:13px; }
.destaque h1 { font-size:clamp(28px,4vw,42px); line-height:1.1; margin:4px 0 8px; overflow-wrap:anywhere; }
.selo { flex:none; text-align:center; background:var(--barra); color:#1b1d2e; border:3px solid var(--tinta); border-radius:14px;
  box-shadow:4px 4px 0 var(--tinta); padding:14px 24px; transform:rotate(-2deg); font-weight:700; }
.selo b { display:block; font:900 44px/1 var(--titulo); }

.numeros { display:grid; grid-template-columns:repeat(auto-fit,minmax(210px,1fr)); gap:18px; }
.numero { display:grid; grid-template-columns:auto 1fr; column-gap:14px; align-items:center; padding:16px 18px; text-align:left; }
.numero .caixa { grid-row:span 2; display:grid; place-items:center; width:46px; height:46px; border-radius:12px; border:2.5px solid var(--tinta); }
.numero strong { font:900 26px/1.1 var(--titulo); } .numero > span:last-child { color:var(--texto-2); }
.c-verm { background:var(--vermelho); color:#fff; } .c-lar { background:var(--laranja); color:#1b1d2e; }
.c-verd { background:var(--verde); color:#1b1d2e; } .c-ama { background:var(--barra); color:#1b1d2e; }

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
.btn { display:inline-flex; align-items:center; gap:8px; margin-top:14px; padding:9px 16px; background:var(--cor); color:#fff; text-decoration:none;
  border:2.5px solid var(--tinta); border-radius:10px; box-shadow:3px 3px 0 var(--tinta); font-weight:800; }
.btn:hover { transform:translate(-1px,-1px); box-shadow:4px 4px 0 var(--tinta); } .btn:active { transform:translate(2px,2px); box-shadow:1px 1px 0 var(--tinta); }

.ferramentas { display:flex; flex-wrap:wrap; gap:10px; align-items:center; }
.busca { flex:1 1 260px; max-width:380px; padding:9px 14px; border:2px solid var(--tinta); border-radius:10px; background:var(--superficie); }
.chip { padding:6px 14px; border:2px solid var(--tinta); border-radius:99px; background:var(--superficie); font-weight:700; }
.chip[aria-pressed=true] { background:var(--cor); color:#fff; }
.tabela { padding:0; overflow:auto; } table { width:100%; border-collapse:collapse; }
th { text-align:left; background:var(--barra); color:#1b1d2e; font-weight:900; padding:11px 16px; border-bottom:2.5px solid var(--tinta); }
td { padding:10px 16px; border-bottom:2px solid color-mix(in srgb,var(--texto) 13%,transparent); overflow-wrap:anywhere; }
tr:last-child td { border-bottom:0; } td small { color:var(--mudo); display:block; }
td a { color:inherit; font-weight:700; }
td.fixo { white-space:nowrap; } td .btn.mini { margin:2px 0; }
.nada { padding:18px; margin:0; color:var(--texto-2); font-weight:600; }
input, select, textarea { font:inherit; }
.campo { width:100%; padding:9px 12px; color:inherit; background:var(--superficie-2); border:2px solid var(--tinta); border-radius:10px; }
.campos { display:grid; grid-template-columns:1fr 1fr; gap:12px 16px; margin-bottom:14px; } .campos label { font-weight:700; } .campos small { font-weight:400; color:var(--mudo); }
.ajustes { display:grid; grid-template-columns:1fr 1fr; gap:22px; align-items:start; } .ajustes p { margin:0 0 12px; color:var(--texto-2); } .ajustes .larga { grid-column:1/-1; }
.cores { display:flex; flex-wrap:wrap; gap:12px; }
.cor { display:flex; align-items:center; gap:9px; padding:7px 14px 7px 8px; font-weight:700; background:var(--superficie-2); border:2px solid var(--tinta); border-radius:99px; }
.cor[aria-pressed=true] { box-shadow:3px 3px 0 var(--tinta); outline:3px solid var(--cor); outline-offset:1px; }
.cor i { width:26px; height:26px; border:2px solid var(--tinta); border-radius:50%; background:linear-gradient(135deg,var(--cor) 50%,var(--barra) 50%); }
.linha { display:flex; flex-wrap:wrap; gap:12px; align-items:center; } .linha .campo { flex:1 1 300px; } .linha .btn { margin:0; }
.marcar { display:flex; gap:10px; align-items:center; font-weight:600; margin:0 0 12px; } .marcar input { width:20px; height:20px; accent-color:var(--cor); }
.recado { font-weight:700; min-height:1.4em; margin:10px 0 0 !important; }
ul.avisos { margin:0; padding-left:18px; } .col-disco { min-width:170px; } .col-disco .barra { height:12px; }
td.qtd { font:900 18px/1 var(--titulo); text-align:right; } th.qtd { text-align:right; } .velho { color:var(--laranja); font-weight:700; }
.btn.mini { margin:0; padding:4px 11px; border-width:2px; box-shadow:2px 2px 0 var(--tinta); font-size:12.5px; }
.palco { min-height:calc(100vh - 150px); display:grid; place-items:center; } .palco .cartao { width:min(560px,100%); padding:34px 38px; }
.palco h1 { font-size:27px; margin-bottom:8px; } .palco p { margin:0 0 18px; color:var(--texto-2); }
.montagem { display:flex; align-items:flex-end; gap:6px; height:74px; margin-bottom:20px; }
.montagem i { position:relative; width:54px; height:32px; border:2.5px solid var(--tinta); border-radius:7px; background:var(--cor); animation:pular 1.5s ease-in-out infinite; }
.montagem i:nth-child(even) { background:var(--barra); animation-delay:.18s; } .montagem i:nth-child(3) { animation-delay:.36s; } .montagem i:nth-child(4) { animation-delay:.54s; }
.montagem i::before, .montagem i::after { content:""; position:absolute; top:-9px; width:12px; height:8px; border:2.5px solid var(--tinta); border-bottom:0; border-radius:4px 4px 0 0; background:inherit; }
.montagem i::before { left:7px; } .montagem i::after { right:7px; }
@keyframes pular { 0%,55%,100% { transform:none; } 25% { transform:translateY(-28px); } }
@media (prefers-reduced-motion:reduce) { .montagem i { animation:none; } }
.etapas { list-style:none; margin:0; padding:0; display:grid; gap:7px; font-weight:600; } .etapas li::before { content:"✓ "; color:var(--verde); font-weight:900; }
.etapas li:last-child::before { content:"… "; color:var(--mudo); }
@media (max-width:820px) { .ajustes,.campos { grid-template-columns:1fr; } }
.acoes-driver { margin-top:14px; gap:9px; } .acoes-driver .btn { margin:0; } a.btn.claro { color:var(--texto); }
.critica { color:var(--vermelho); font-weight:800; } html[data-modo=escuro] .critica { color:#ff9d94; } .garantia { font-weight:600; }
.lista li > span:last-child:not(.ponto) { flex:1; } .lista.mudou li { justify-content:space-between; } .lista.mudou small { flex:none; font-weight:400; color:var(--texto-2); }
.pedir label { display:block; font-weight:700; margin-bottom:14px; } .pedir label .campo { margin-top:6px; font-weight:400; } .pedir textarea.campo { min-height:120px; resize:vertical; } .pedir .marcar { display:flex; } .pedir small { display:block; font-weight:400; color:var(--texto-2); }
#ver-print { display:block; max-width:100%; max-height:200px; margin:14px 0; border:2px solid var(--tinta); border-radius:10px; } .pedido { padding:12px 14px; border:2px solid var(--tinta); border-radius:10px; background:var(--superficie-2); overflow-wrap:anywhere; } .pedido + .pedido { margin-top:10px; } .pedido p { margin:6px 0 0 !important; } .pedido b { display:block; margin-top:6px; } .pedido small { display:block; } .pedido .linha { margin-top:10px; gap:9px; } #e-historico { margin-top:18px; } #d-entrega label { font-weight:700; }
.login { max-width:560px; } .login p { margin:0 0 16px; color:var(--texto-2); } .login label:not(.marcar) { display:block; font-weight:700; margin-bottom:14px; } .login .campo { margin-top:6px; font-weight:400; } .login .btn { margin:0; }
.contas li { justify-content:space-between; flex-wrap:wrap; } .contas small { display:block; font-weight:400; color:var(--texto-2); } .contas .linha { gap:9px; } .contas .linha .campo { flex:0 1 160px; padding:5px 10px; }
.codigo { padding:16px; border:2.5px solid var(--tinta); border-radius:10px; background:var(--superficie-2); font:900 21px/1.3 var(--titulo); text-align:center; user-select:all; overflow-wrap:anywhere; }
.nota { display:inline-flex !important; gap:8px; align-items:center; cursor:pointer; } .nota:has(:checked) { background:var(--cor); color:#fff; } .nota input { accent-color:var(--cor); margin:0; }
#e-pastas li { display:grid; grid-template-columns:minmax(150px,1fr) 2fr auto; } #e-pastas .barra i { background:var(--cor); } #espaco { margin-top:18px; }
.fabricantes li { justify-content:space-between; flex-wrap:wrap; } .fabricantes small { display:block; font-weight:400; color:var(--texto-2); } .fabricantes li > div:first-child { flex:1 1 300px; }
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

.lista ~ .recado:empty { display:none; }
@media (max-width:1580px) { .nav { gap:12px; padding-left:20px; padding-right:20px; } .abas { gap:2px; } .aba { padding:8px 11px; gap:7px; } .acoes { gap:8px; } .acao { padding:0 11px; } .acoes:has(.nova) #b-relatorio span { display:none; } }
@media (max-width:1420px) { .acao span { display:none; } .acao { padding:0 10px; } }
@media (max-width:1200px) { .aba span { display:none; } .duas { grid-template-columns:1fr; } }
@media (max-width:740px) { .nav { padding:10px 14px; gap:10px; flex-wrap:wrap; } main { padding:18px 16px; } .abas { order:3; margin:0; } .aba { padding:8px 8px; }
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
    document.dispatchEvent(new CustomEvent('vista', { detail: nome }));
    window.scrollTo(0, 0);
  }
  document.querySelectorAll('[data-vista]').forEach(function (a) {
    a.addEventListener('click', function () { history.replaceState(null, '', '#' + a.dataset.vista); abrir(a.dataset.vista); });
  });
  window.addEventListener('hashchange', function () { abrir(location.hash.slice(1)); });
  abrir(location.hash.slice(1));

  document.querySelector('.modo').addEventListener('click', function () {
    raiz.dataset.modo = raiz.dataset.modo === 'escuro' ? 'claro' : 'escuro';
    if (window.chamar) return chamar('config', { modo: raiz.dataset.modo }).catch(function () {});
    try { localStorage.setItem('modo', raiz.dataset.modo); } catch (e) {}
  });

  function ligarFiltro(area) {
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
  }
  window.ligarFiltro = ligarFiltro; document.querySelectorAll('.filtravel').forEach(ligarFiltro);
})();
"""

# Só entra nas páginas abertas pelo programa: fala com ele e avisa que a janela continua aberta.
SCRIPT_PROGRAMA = """
(function () {
  var base = location.pathname;
  window.chamar = function (acao, dados) {
    return fetch(base + acao, { method: 'POST', body: JSON.stringify(dados || {}) }).then(
      function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.erro || 'erro'); return j; }); },
      function () { throw new Error('o programa foi fechado. Abra o Inventário de Máquinas de novo.'); });
  };
  new EventSource(base + 'vivo');
})();
"""

# Tela de abertura: mostra as etapas e troca para o relatório quando ele fica pronto.
SCRIPT_ABERTURA = """
(function () {
  var lista = document.getElementById('etapas');
  function olhar() {
    chamar('coleta').then(function (c) {
      if (c.fase !== 'coletando' && c.fase !== 'erro') return location.reload();
      lista.innerHTML = ''; c.etapas.forEach(function (e) { var li = document.createElement('li'); li.textContent = e; lista.appendChild(li); });
      if (c.fase === 'erro') { document.getElementById('situacao').textContent = 'Não deu para ler a máquina: ' + c.mensagem; return; }
      setTimeout(olhar, 300);
    }).catch(function (e) { document.getElementById('situacao').textContent = 'A leitura parou: ' + e.message; });
  }
  olhar();
})();
"""

SCRIPT_INSTALAR = """
(function () {
  var el = function (i) { return document.getElementById(i); }, situacao = el('situacao'), botoes = document.querySelectorAll('.btn');
  function travar(t) { botoes.forEach(function (b) { b.disabled = t; }); }
  el('instalar').addEventListener('click', function () {
    travar(true); situacao.textContent = 'Instalando...';
    chamar('instalar', { area: el('area').checked, inicio: el('inicio').value }).then(function () {
      situacao.textContent = 'Instalado. Esta janela fecha e o programa abre sozinho.';
      setTimeout(function () { window.close(); }, 1500);
    }).catch(function (e) { travar(false); situacao.textContent = 'Não deu para instalar: ' + e.message; });
  });
  el('so-abrir').addEventListener('click', function () { travar(true); chamar('so-abrir').then(function () { location.reload(); }); });
})();
"""

# Abas Ativos e Ajustes.
SCRIPT_APP = """
(function () {
  var el = function (i) { return document.getElementById(i); }, raiz = document.documentElement;
  function ocupado() { return document.querySelector('dialog[open]') || /INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName) || el('p-descricao').value || el('p-print').files.length; }

  if (el('consultando')) (function olhar() {
    chamar('coleta').then(function (c) { if (c.fase === 'drivers' || ocupado()) return setTimeout(olhar, 1500); location.reload(); }).catch(function () {});
  })();

  // Instalar drivers pelo Windows Update
  var pedido = '', drv = function (t) { el('drv-situacao').textContent = t; }, acabou = false;
  document.querySelectorAll('.instalar-driver').forEach(function (b) { b.addEventListener('click', function () {
    pedido = b.dataset.uid; acabou = false; el('drv-lista').innerHTML = ''; el('drv-feitos').innerHTML = ''; drv('');
    b.dataset.nome.split('|').forEach(function (n) { var li = document.createElement('li'); li.textContent = n; el('drv-lista').appendChild(li); });
    el('drv-pergunta').hidden = false; el('drv-instalar').hidden = false; el('drv-reiniciar').hidden = true; el('drv-fechar').hidden = false; el('drv-fechar').textContent = 'Cancelar';
    el('d-drivers').showModal();
  }); });
  function item(cor, texto) {
    var li = document.createElement('li'), p = document.createElement('span'); p.className = 'ponto ' + cor;
    li.appendChild(p); li.appendChild(document.createTextNode(texto)); el('drv-feitos').appendChild(li);
  }
  function andamento() {
    chamar('drivers-estado').then(function (s) {
      el('drv-feitos').innerHTML = '';
      (s.instalados || []).forEach(function (t) { item('ok', t + ': instalado'); });
      (s.falhas || []).forEach(function (f) { item('critico', f.titulo + ': ' + f.erro); });
      var onde = s.total > 1 ? ' ' + s.n + ' de ' + s.total : '';
      var textos = { permissao: 'Esperando a permissão de administrador. Procure a pergunta do Windows na tela ou na barra de tarefas.', ponto: 'Criando um ponto de restauração...',
        procurando: 'Procurando os drivers no Windows Update...', baixando: 'Baixando' + onde + ': ' + s.titulo, instalando: 'Instalando' + onde + ': ' + s.titulo };
      if (s.fase !== 'fim') { drv(textos[s.fase] || 'Começando...'); return setTimeout(andamento, 700); }
      acabou = true; el('drv-fechar').hidden = false; el('drv-fechar').textContent = 'Fechar';
      var n = (s.instalados || []).length;
      drv(s.erro ? s.erro : (n ? 'Instalados: ' + n + '. ' : 'Nenhum driver foi instalado. ') + (s.ponto === false ? 'O Windows não criou o ponto de restauração. ' : '') + (s.reiniciar ? 'Reinicie o computador para terminar.' : ''));
      el('drv-reiniciar').hidden = !s.reiniciar;
    }).catch(function (e) { el('drv-fechar').hidden = false; drv('Não deu para acompanhar: ' + e.message); });
  }
  el('drv-instalar').addEventListener('click', function () {
    el('drv-pergunta').hidden = true; el('drv-instalar').hidden = true; el('drv-fechar').hidden = true; drv('Começando...');
    chamar('drivers-instalar', { codigos: pedido.split(',') }).then(andamento, function (e) { el('drv-fechar').hidden = false; drv('Não deu para instalar: ' + e.message); });
  });
  el('drv-fechar').addEventListener('click', function () { el('d-drivers').close(); if (acabou) location.reload(); });
  el('d-drivers').addEventListener('cancel', function (ev) { if (el('drv-fechar').hidden) ev.preventDefault(); });
  el('drv-reiniciar').addEventListener('click', function () { chamar('reiniciar').then(function () { drv('O computador vai reiniciar em 30 segundos. Salve o que estiver aberto.'); el('drv-reiniciar').hidden = true; }, function (e) { drv(e.message); }); });
  if (el('verificar-drivers')) el('verificar-drivers').addEventListener('click', function () { chamar('verificar-drivers').then(function () { location.reload(); }); });

  // Ferramentas dos fabricantes
  document.querySelectorAll('.ferramenta').forEach(function (b) { b.addEventListener('click', function () {
    var recado = el('r-ferramenta'), nome = b.dataset.nome, todos = document.querySelectorAll('.ferramenta');
    todos.forEach(function (o) { o.disabled = true; });
    recado.textContent = 'Baixando e instalando ' + nome + '. Leva alguns minutos, e o Windows pode pedir permissão.';
    chamar('ferramenta', { id: b.dataset.id }).then(function esperar() {
      return chamar('ferramenta-estado').then(function (r) {
        if (r.fase !== 'fim') return new Promise(function (ok) { setTimeout(ok, 1500); }).then(esperar);
        if (r.erro) throw new Error(r.erro);
        return r;
      });
    }).then(function (r) {
      recado.textContent = nome + (r.aberta ? ' está instalado e foi aberto. ' : ' está instalado. Abra pelo Menu Iniciar. ') + 'Procure as atualizações por lá e depois volte aqui e clique em Verificar de novo. ' + r.aviso;
    }, function (e) { recado.textContent = 'Não deu para instalar ' + nome + ': ' + e.message + '.'; }).then(function () { todos.forEach(function (o) { o.disabled = false; }); });
  }); });

  // Problemas: telas do Windows e pedido de ajuda
  document.querySelectorAll('[data-abrir]').forEach(function (b) { b.addEventListener('click', function () {
    chamar('abrir', { qual: b.dataset.abrir }).catch(function (e) { var r = b.closest('.vista').querySelector('.recado'); if (r) r.textContent = 'Não deu para abrir: ' + e.message + '.'; });
  }); });
  document.querySelectorAll('[data-ajuda]').forEach(function (b) { b.addEventListener('click', function () {
    if (!el('p-descricao').value) el('p-descricao').value = b.dataset.ajuda; location.hash = 'ajuda'; el('p-descricao').focus();
  }); });
  var arquivo = el('p-print'), foto = el('ver-print');
  function mostrarPrint() {
    var f = arquivo.files[0]; if (foto.src) URL.revokeObjectURL(foto.src); foto.hidden = !f; el('tirar-print').hidden = !f; if (f) foto.src = URL.createObjectURL(f); else foto.removeAttribute('src');
  }
  arquivo.addEventListener('change', mostrarPrint); el('escolher-print').addEventListener('click', function () { arquivo.click(); });
  el('tirar-print').addEventListener('click', function () { arquivo.value = ''; mostrarPrint(); });
  document.addEventListener('paste', function (e) {
    var f = [].filter.call(e.clipboardData.files, function (f) { return /^image\\/(png|jpeg)$/.test(f.type); })[0];
    if (!f || el('v-ajuda').hidden || document.querySelector('dialog[open]')) return;
    e.preventDefault(); var d = new DataTransfer(); d.items.add(f); arquivo.files = d.files; mostrarPrint();
  });
  el('form-ajuda').addEventListener('submit', function (ev) {
    ev.preventDefault(); var botao = el('enviar-pedido'), recado = el('r-ajuda'); botao.disabled = true; recado.textContent = 'Enviando...';
    new Promise(function (ok, nao) {
      var f = arquivo.files[0]; if (!f) return ok(''); if (f.size > 10e6) return nao(new Error('o print passa de 10 MB'));
      var leitor = new FileReader(); leitor.onload = function () { ok(leitor.result); }; leitor.onerror = function () { nao(new Error('não deu para ler o print')); }; leitor.readAsDataURL(f);
    }).then(function (print) {
      return chamar('pedir', { descricao: el('p-descricao').value, nome: el('p-nome').value, setor: el('p-setor').value, urgente: el('p-urgente').checked, print: print });
    }).then(function () {
      el('p-descricao').value = ''; el('p-urgente').checked = false; arquivo.value = ''; mostrarPrint(); recado.textContent = 'Pedido enviado. Acompanhe a resposta em Seus pedidos.'; olharPedidos();
    }).catch(function (e) { recado.textContent = 'Não deu para enviar: ' + e.message + '.'; }).then(function () { botao.disabled = false; });
  });
  function olharPedidos() { chamar('pedidos').then(function (r) { if (el('pedidos').innerHTML !== r.lista) el('pedidos').innerHTML = r.lista; }).catch(function () {}); }
  document.addEventListener('vista', function (e) { if (e.detail === 'ajuda') olharPedidos(); });
  setInterval(function () { if (!el('v-ajuda').hidden) olharPedidos(); }, 10000);

  // Resolveu? A nota e o que ainda está errado vão para a equipe
  var avaliando = {};
  el('pedidos').addEventListener('click', function (ev) {
    var b = ev.target.closest('[data-avaliar]'); if (!b) return; avaliando = { id: b.dataset.avaliar, resolvido: !!b.dataset.resolvido };
    el('form-avaliar').reset(); el('r-avaliar').textContent = ''; el('av-notas').hidden = !avaliando.resolvido;
    el('av-titulo').textContent = avaliando.resolvido ? 'Que nota você dá ao atendimento?' : 'O que ainda está errado?'; el('av-rotulo').textContent = avaliando.resolvido ? 'Comentário, se quiser' : 'O chamado volta para a equipe com este texto';
    el('d-avaliar').showModal();
  });
  el('form-avaliar').addEventListener('submit', function (ev) {
    ev.preventDefault(); var n = this.querySelector('[name=nota]:checked');
    chamar('avaliar', { id: avaliando.id, resolvido: avaliando.resolvido, nota: avaliando.resolvido && n ? +n.value : 0, comentario: el('av-comentario').value }).then(function () { el('d-avaliar').close(); olharPedidos(); },
      function (e) { el('r-avaliar').textContent = 'Não deu para enviar: ' + e.message + '.'; });
  });

  // O que ocupa espaço
  function tamanho(b) { var u = ['bytes', 'KB', 'MB', 'GB', 'TB'], n = 0; while (b >= 1024 && n < 4) { b /= 1024; n++; } return b.toLocaleString('pt-BR', { maximumFractionDigits: b < 10 && n ? 1 : 0 }) + ' ' + u[n]; }
  function novo(tipo, texto, classe) { var n = document.createElement(tipo); if (texto) n.textContent = texto; if (classe) n.className = classe; return n; }
  function mostrarEspaco(s) {
    var maior = s.pastas.length ? s.pastas[0].bytes : 1; el('e-pastas').innerHTML = ''; el('e-maiores').innerHTML = '';
    s.pastas.forEach(function (p) { var li = novo('li', p.nome), barra = novo('div', '', 'barra'), i = novo('i'); i.style.width = Math.max(1, 100 * p.bytes / maior) + '%'; barra.appendChild(i); li.appendChild(barra); li.appendChild(novo('b', tamanho(p.bytes))); el('e-pastas').appendChild(li); });
    s.maiores.forEach(function (m) { var li = novo('li'), d = novo('div'); d.appendChild(novo('b', m.nome)); d.appendChild(novo('small', m.pasta)); li.appendChild(d); li.appendChild(novo('b', tamanho(m.bytes))); el('e-maiores').appendChild(li); });
    if (!s.maiores.length) el('e-maiores').appendChild(novo('li', 'Nenhum arquivo com mais de 100 MB nas suas pastas.'));
    el('espaco').hidden = false; el('limpar').hidden = !s.temporarios; el('limpar').textContent = 'Apagar temporários (' + tamanho(s.temporarios) + ')'; el('lixeira').hidden = !s.lixeira; el('lixeira').textContent = 'Esvaziar a lixeira (' + tamanho(s.lixeira) + ')';
  }
  function olharEspaco() {
    chamar('espaco-estado').then(function (s) {
      if (s.fase === 'medindo') { el('medir').disabled = true; el('r-espaco').textContent = s.etapa + '...'; return setTimeout(olharEspaco, 700); }
      el('medir').disabled = false; if (s.fase === 'erro') { el('r-espaco').textContent = 'Não deu para medir: ' + s.mensagem + '.'; return; }
      if (s.fase === 'fim') { el('r-espaco').textContent = s.temporarios || s.lixeira ? 'Pronto. Só entram arquivos temporários parados há mais de uma semana.' : 'Pronto. Não há temporários antigos nem lixeira para limpar.'; mostrarEspaco(s); }
    }).catch(function (e) { el('medir').disabled = false; el('r-espaco').textContent = 'Não deu para medir: ' + e.message + '.'; });
  }
  el('medir').addEventListener('click', function () { el('r-espaco').textContent = 'Começando...'; chamar('espaco').then(olharEspaco, function (e) { el('r-espaco').textContent = e.message; }); });
  function limpar(botao, acao, texto) {
    botao.disabled = true; el('r-espaco').textContent = 'Limpando...';
    chamar(acao).then(function (r) { botao.hidden = true; el('r-espaco').textContent = texto(r); }, function (e) { el('r-espaco').textContent = 'Não deu para limpar: ' + e.message + '.'; }).then(function () { botao.disabled = false; });
  }
  el('limpar').addEventListener('click', function () { limpar(this, 'limpar', function (r) { return 'Liberados ' + tamanho(r.bytes) + '. Arquivos apagados: ' + r.arquivos + (r.ficaram ? '. Em uso, ficaram: ' + r.ficaram : '') + '.'; }); });
  el('lixeira').addEventListener('click', function () { el('d-lixeira').showModal(); });
  el('lixeira-sim').addEventListener('click', function () { el('d-lixeira').close(); limpar(el('lixeira'), 'lixeira', function (r) { return 'Lixeira vazia. Liberados ' + tamanho(r.bytes) + '.'; }); });
  olharEspaco();

  // Programas da equipe
  function lerProgramas() {
    chamar('programas-equipe').then(function (r) { el('p-equipe').innerHTML = r.lista; el('p-equipe').querySelectorAll('.filtravel').forEach(ligarFiltro); }, function (e) { el('p-equipe').textContent = 'Não deu para ler: ' + e.message + '.'; });
  }
  if (el('de-quem')) {
    el('de-quem').addEventListener('click', function (ev) {
      var b = ev.target.closest('[data-parte]'); if (!b) return;
      el('de-quem').querySelectorAll('.chip').forEach(function (o) { o.setAttribute('aria-pressed', String(o === b)); el(o.dataset.parte).hidden = o !== b; });
      if (b.dataset.parte === 'p-equipe') lerProgramas();
    });
    el('p-equipe').addEventListener('click', function (ev) {
      var quem = ev.target.closest('[data-quem]'), permitir = ev.target.closest('[data-permitir]');
      if (permitir) chamar('programa-permitir', { chave: permitir.dataset.permitir, permitido: !!permitir.dataset.valor }).then(lerProgramas, function (e) { alertar(e); });
      if (quem) chamar('programa-quem', { chave: quem.dataset.quem }).then(function (r) {
        el('quem-titulo').textContent = r.nome; el('quem-lista').innerHTML = '';
        r.onde.forEach(function (o) { var li = novo('li', o.maquina + (o.responsavel ? ', ' + o.responsavel : '')); li.appendChild(novo('small', o.versao)); el('quem-lista').appendChild(li); }); el('d-quem').showModal();
      }, alertar);
    });
  }
  function alertar(e) { el('quem-titulo').textContent = 'Não deu certo'; el('quem-lista').innerHTML = ''; el('quem-lista').appendChild(novo('li', e.message)); el('d-quem').showModal(); }

  // Login e contas
  function dadosDe(f) { var d = {}; [].forEach.call(f.elements, function (c) { if (c.name) d[c.name] = c.type === 'checkbox' ? c.checked : c.value; }); return d; }
  function mostrarCodigo(r) { el('codigo').textContent = r.codigo; el('codigo-titulo').textContent = r.de ? 'Entregue este código a ' + r.de : 'Guarde este código'; el('d-codigo').showModal(); }
  el('codigo-ok').addEventListener('click', function () { location.reload(); });
  el('d-codigo').addEventListener('cancel', function (ev) { ev.preventDefault(); });
  document.querySelectorAll('[data-login], [data-conta]').forEach(function (f) { f.addEventListener('submit', function (ev) {
    ev.preventDefault(); var recado = f.querySelector('.recado') || f.closest('.cartao').querySelector('.recado'), botao = f.querySelector('.btn:not([type=button])'); recado.textContent = ''; botao.disabled = true;
    chamar(f.dataset.login || f.dataset.conta, dadosDe(f)).then(function (r) { if (r.codigo) return mostrarCodigo(r); if (r.recado) { recado.textContent = r.recado; return f.reset(); } location.reload(); },
      function (e) { recado.textContent = e.message.charAt(0).toUpperCase() + e.message.slice(1) + '.'; }).then(function () { botao.disabled = false; });
  }); });
  document.querySelectorAll('[data-esqueci]').forEach(function (b) { b.addEventListener('click', function () { b.closest('.cartao').querySelectorAll('form').forEach(function (f) { f.hidden = !f.hidden; }); }); });
  document.querySelectorAll('[data-mudar]').forEach(function (b) { b.addEventListener('click', function () {
    var d = { id: b.dataset.mudar }; if (b.dataset.papel) d.papel = b.dataset.papel; else d.ativa = !!b.dataset.ativa;
    chamar('conta-mudar', d).then(function () { location.reload(); }, function (e) { b.closest('.cartao').querySelector('.recado').textContent = 'Não deu para mudar: ' + e.message + '.'; });
  }); });
  if (el('sair-da-conta')) el('sair-da-conta').addEventListener('click', function () { chamar('conta-sair').then(function () { location.reload(); }, alertar); });

  // Ajustes
  if (el('modo')) (function () {
  document.querySelectorAll('.cor').forEach(function (b) { b.addEventListener('click', function () {
    raiz.dataset.cor = b.dataset.cor;
    document.querySelectorAll('.cor').forEach(function (o) { o.setAttribute('aria-pressed', String(o === b)); });
    chamar('config', { cor: b.dataset.cor }).catch(function (e) { el('r-aparencia').textContent = e.message; });
  }); });
  el('modo').addEventListener('change', function () { chamar('config', { modo: this.value }).then(function () { location.reload(); }); });
  el('inicio').addEventListener('change', function () {
    chamar('inicio', { quando: this.value }).then(function () { el('r-inicio').textContent = 'Salvo.'; }, function (e) { el('r-inicio').textContent = 'Não deu para mudar: ' + e.message; });
  });
  [['relogio', 'relogio'], ['atualizar-sozinho', 'atualizar_sozinho']].forEach(function (o) {
    if (el(o[0])) el(o[0]).addEventListener('change', function () {
      var d = {}; d[o[1]] = this.checked ? 'sim' : 'nao';
      chamar('config', d).then(function () { el('r-inicio').textContent = 'Salvo.'; }, function (e) { el('r-inicio').textContent = 'Não deu para salvar: ' + e.message; });
    });
  });
  el('salvar-pasta').addEventListener('click', function () {
    el('r-pasta').textContent = 'Verificando...';
    chamar('pasta', { caminho: el('pasta').value }).then(function () { location.reload(); }, function (e) { el('r-pasta').textContent = 'Não deu para usar: ' + e.message; });
  });
  el('enviar-chamados').addEventListener('click', function () {
    el('r-chamados').textContent = 'Enviando...';
    chamar('chamados', { endereco: el('chamados').value, sozinho: el('chamados-auto').checked }).then(function (r) { el('r-chamados').textContent = 'Máquinas enviadas: ' + r.enviadas + '. Veja em ' + r.endereco + '/tela/maquinas'; },
      function (e) { el('r-chamados').textContent = 'Não deu para enviar: ' + e.message + '.'; });
  });
  el('chamados-auto').addEventListener('change', function () { chamar('config', { chamados_auto: this.checked ? 'sim' : '' }).catch(function (e) { el('r-chamados').textContent = e.message; }); });
  if (el('distribuir')) el('distribuir').addEventListener('click', function () {
    el('r-pasta').textContent = 'Copiando...';
    chamar('distribuir').then(function (r) { el('r-pasta').textContent = 'Pronto. Em cada computador, abra ' + r.caminho + ' e clique em Instalar. A pasta já vai configurada.'; },
      function (e) { el('r-pasta').textContent = 'Não deu para copiar: ' + e.message; });
  });
  el('abrir-relatorios').addEventListener('click', function () { chamar('abrir-relatorios').catch(function (e) { el('r-sobre').textContent = e.message; }); });
  })();

  // Ativos
  if (!el('d-ativo')) return;
  var campos = ['tipo', 'fabricante', 'modelo', 'serie', 'nome', 'responsavel', 'setor', 'patrimonio', 'quantidade', 'compra', 'garantia_meses'], atual = {};
  function abrirAtivo(a) {
    atual = a; var auto = a.origem === 'automatico';
    campos.forEach(function (c) { var i = el('a-' + c); i.value = a[c] || (c === 'quantidade' ? 1 : c === 'tipo' ? 'Celular' : ''); i.disabled = auto && ['fabricante', 'modelo', 'serie', 'nome', 'quantidade'].indexOf(c) >= 0; });
    el('ativo-titulo').textContent = a.id ? 'Editar ativo' : 'Adicionar ativo';
    el('ativo-nota').textContent = auto ? 'Modelo, série e nome vêm do próprio computador.' : 'Com número de série ou IMEI, o aparelho nunca é contado duas vezes.';
    el('baixa').hidden = el('etiqueta').hidden = !a.id; el('baixa').textContent = a.baixado ? 'Voltar para a contagem' : 'Dar baixa'; el('r-ativo').textContent = '';
    travarQtd(); el('d-ativo').showModal();
  }
  function travarQtd() { if (atual.origem !== 'automatico') { el('a-quantidade').disabled = !!el('a-serie').value.trim(); if (el('a-serie').value.trim()) el('a-quantidade').value = 1; } }
  el('a-serie').addEventListener('input', travarQtd);
  el('novo-ativo').addEventListener('click', function () { abrirAtivo({}); });
  document.querySelectorAll('[data-ativo]').forEach(function (b) { b.addEventListener('click', function () { abrirAtivo(JSON.parse(b.dataset.ativo)); }); });
  function erroAtivo(e) { el('r-ativo').textContent = 'Não deu para salvar: ' + e.message; }
  el('form-ativo').addEventListener('submit', function (ev) {
    ev.preventDefault(); var d = { id: atual.id }; campos.forEach(function (c) { d[c] = el('a-' + c).value; });
    chamar('ativo', d).then(function () { location.reload(); }, erroAtivo);
  });
  el('baixa').addEventListener('click', function () { chamar('baixa', { id: atual.id, baixado: !atual.baixado }).then(function () { location.reload(); }, erroAtivo); });
  // Entrega e devolução
  var entrega = {}, devolvendo = false, hoje = function () { var d = new Date(); d.setMinutes(d.getMinutes() - d.getTimezoneOffset()); return d.toISOString().slice(0, 10); };
  function br(iso) { return iso.split('-').reverse().join('/'); }
  function modoEntrega(devolver) {
    devolvendo = devolver; el('e-entregar').hidden = devolver; el('e-pessoa').required = !devolver; el('e-trocar').hidden = !devolver;
    el('e-salvar').textContent = devolver ? 'Registrar devolução' : 'Registrar entrega'; el('e-rotulo-obs').textContent = devolver ? 'Estado na devolução' : 'Acessórios e estado'; el('e-obs').value = '';
  }
  function abrirEntrega(a) {
    entrega = a; var lista = a.entregas || [], atual = lista[0] && !lista[0].devolvido ? lista[0] : null, h = el('e-historico');
    el('e-situacao').textContent = ((a.nome ? a.nome + ', ' : '') + a.fabricante + ' ' + a.modelo).trim() + (atual ? '. Está com ' + atual.pessoa + ' desde ' + br(atual.entregue) + '.' : lista.length ? '. Não está com ninguém.' : '. Nenhuma entrega registrada ainda.');
    modoEntrega(!!atual); el('e-pessoa').value = atual || lista.length ? '' : a.responsavel; el('e-setor').value = atual || lista.length ? '' : a.setor; el('e-data').value = el('e-data').max = hoje(); el('r-entrega').textContent = ''; h.innerHTML = '';
    lista.forEach(function (e, n) {
      var caixa = document.createElement('div'), nome = document.createElement('b'), quando = document.createElement('span'), linha = document.createElement('div'); caixa.className = 'pedido'; quando.className = ''; linha.className = 'linha';
      nome.textContent = e.pessoa + (e.setor ? ', ' + e.setor : ''); quando.textContent = 'De ' + br(e.entregue) + (e.devolvido ? ' a ' + br(e.devolvido) : ' até hoje') + [e.obs, e.obs_devolucao].filter(Boolean).map(function (t) { return '. ' + t; }).join('');
      [['entrega', 'Termo de entrega em PDF']].concat(e.devolvido ? [['devolucao', 'Termo de devolução em PDF']] : []).forEach(function (t) {
        var b = document.createElement('button'); b.type = 'button'; b.className = 'btn claro mini'; b.textContent = t[1]; b.addEventListener('click', function () { baixarTermo(b, n, t[0]); }); linha.appendChild(b);
      });
      caixa.appendChild(nome); caixa.appendChild(quando); caixa.appendChild(linha); h.appendChild(caixa);
    });
  }
  function baixarTermo(b, n, tipo) { baixarPdf(b, 'termo.pdf?id=' + entrega.id + '&n=' + n + '&tipo=' + tipo, el('r-entrega')); }
  document.querySelectorAll('[data-pdf]').forEach(function (b) { b.addEventListener('click', function () { baixarPdf(b, b.dataset.pdf, el('r-ativos')); }); });
  el('etiqueta').addEventListener('click', function () { baixarPdf(this, 'etiquetas.pdf?id=' + atual.id, el('r-ativo')); });
  function baixarPdf(b, endereco, recado) {
    var texto = b.textContent; b.disabled = true; b.textContent = 'Gerando o PDF...';
    fetch(location.pathname + endereco).then(function (r) {
      if (!r.ok) return r.text().then(function (t) { throw new Error(t); });
      var nome = (/filename="([^"]+)"/.exec(r.headers.get('Content-Disposition')) || [0, 'termo.pdf'])[1];
      return r.blob().then(function (c) { var a = document.createElement('a'); a.href = URL.createObjectURL(c); a.download = nome; document.body.appendChild(a); a.click(); a.remove(); recado.textContent = 'PDF salvo na pasta Downloads.'; });
    }).catch(function (e) { recado.textContent = e.message; }).then(function () { b.disabled = false; b.textContent = texto; });
  }
  document.querySelectorAll('[data-entrega]').forEach(function (b) { b.addEventListener('click', function () { abrirEntrega(JSON.parse(b.dataset.entrega)); el('d-entrega').showModal(); }); });
  el('e-trocar').addEventListener('click', function () { modoEntrega(false); el('e-pessoa').focus(); });
  el('d-entrega').addEventListener('close', function () { if (entrega.mudou) location.reload(); });
  el('form-entrega').addEventListener('submit', function (ev) {
    ev.preventDefault(); var botao = el('e-salvar'), d = { id: entrega.id, data: el('e-data').value, obs: el('e-obs').value, pessoa: el('e-pessoa').value, setor: el('e-setor').value }, lista = entrega.entregas || []; botao.disabled = true;
    chamar(devolvendo ? 'devolver' : 'entregar', d).then(function () {
      if (lista[0] && !lista[0].devolvido) { lista[0].devolvido = d.data; if (devolvendo) lista[0].obs_devolucao = d.obs; }
      if (!devolvendo) lista.unshift({ pessoa: d.pessoa.trim(), setor: d.setor.trim(), entregue: d.data, devolvido: '', obs: d.obs, obs_devolucao: '' });
      var feito = devolvendo ? 'Devolução registrada.' : 'Entrega registrada. O termo para assinar está abaixo.';
      abrirEntrega(Object.assign({}, entrega, { entregas: lista, mudou: true })); el('r-entrega').textContent = feito;
    }).catch(function (e) { el('r-entrega').textContent = 'Não deu para registrar: ' + e.message + '.'; }).then(function () { botao.disabled = false; });
  });
  el('importar').addEventListener('click', function () { el('arquivo').click(); });
  el('arquivo').addEventListener('change', function () {
    var f = this.files[0]; if (!f) return; var leitor = new FileReader(); this.value = '';
    leitor.onload = function () {
      el('r-ativos').textContent = 'Importando...';
      chamar('importar', { nome: f.name, conteudo: leitor.result.split(',')[1] || '' }).then(function (r) {
        el('r-ativos').textContent = 'Linhas importadas: ' + r.importados + (r.ignoradas ? '. Sem modelo, ignoradas: ' + r.ignoradas : '');
        setTimeout(function () { location.reload(); }, 1800);
      }, function (e) { el('r-ativos').textContent = 'Não deu para importar: ' + e.message; });
    };
    leitor.readAsDataURL(f);
  });
})();
"""

SCRIPT_BOTOES = """
(function () {
  var ligado = !!window.chamar, base = location.pathname, el = function (i) { return document.getElementById(i); };
  var PAGINA = 'https://github.com/harryson012/inventario-de-maquinas/releases/latest';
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
      if (s.fase === 'pronto') { setTimeout(function () { window.close(); }, 2000); return fechado(tAtu, 'Versão ' + s.mensagem + ' instalada. Esta janela fecha e o programa abre de novo sozinho.'); }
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

FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 48 40'%3E%3Cg fill='%23e8322a' stroke='%231b1d2e' stroke-width='2.5'%3E"
           "%3Crect x='6' y='2' width='12' height='7' rx='2.5'/%3E%3Crect x='30' y='2' width='12' height='7' rx='2.5'/%3E%3Crect x='1' y='7' width='46' height='31' rx='6'/%3E%3C/g%3E"
           "%3Ctext x='24' y='29' text-anchor='middle' font-family='Arial Black' font-weight='900' font-size='17' fill='%23fff'%3EPC%3C/text%3E%3C/svg%3E")

# Roda antes de a página aparecer, para não piscar no modo errado.
SCRIPT_MODO = """
(function () { if (document.documentElement.dataset.modo) return; var m; try { m = localStorage.getItem('modo'); } catch (e) {}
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
    "ativos": "<rect x='2' y='4' width='14' height='11' rx='2'/><path d='M6 19h6M9 15v4'/><rect x='17' y='9' width='6' height='11' rx='1.5' fill='currentColor'/>",
    "ajustes": "<circle cx='12' cy='12' r='3.2'/><path d='M12 2v4M12 18v4M2 12h4M18 12h4M4.9 4.9l2.9 2.9M16.2 16.2l2.9 2.9M19.1 4.9l-2.9 2.9M7.8 16.2l-2.9 2.9'/>",
    "ajuda": "<circle cx='12' cy='12' r='9'/><path d='M9.5 9.5a2.5 2.5 0 1 1 3.6 2.2c-.8.4-1.1.9-1.1 1.8M12 16.8h.01'/>",
    "saude": "<path d='M12 20s-8-4.8-8-10.5A4.5 4.5 0 0 1 12 7a4.5 4.5 0 0 1 8 2.5C20 15.2 12 20 12 20z'/>",
    "mais": "<path d='M12 5v14M5 12h14'/>",
    "baixar": "<path d='M12 4v11M7 10l5 5 5-5M4 20h16'/>",
    "seta": "<path d='M4 12h15M13 6l6 6-6 6'/>",
    "modo": "<circle cx='12' cy='12' r='9'/><path d='M12 3v18a9 9 0 0 0 0-18z' fill='currentColor'/>",
}


def icone(nome):
    return f"<svg class='ic' viewBox='0 0 24 24' aria-hidden='true'>{_ICONES[nome]}</svg>"
