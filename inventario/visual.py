"""Aparência do programa e do relatório: estilo (CSS), ícones e o código das telas. É a mesma do Sistema de Chamados."""

from .fonte import EM_TEXTO

ESTILO = """
@font-face { font-family:"Public Sans"; src:url(data:font/woff2;base64,""" + EM_TEXTO + """) format("woff2"); font-weight:100 900; }
:root, [data-amostra=padrao] { --acao:#1d4ed8; }
html[data-cor=petroleo], [data-amostra=petroleo] { --acao:#0b6e74; } html[data-cor=roxo], [data-amostra=roxo] { --acao:#6741c9; }
html[data-cor=verde], [data-amostra=verde] { --acao:#1f7a43; } html[data-cor=vermelho], [data-amostra=vermelho] { --acao:#b32638; }
html[data-cor=laranja], [data-amostra=laranja] { --acao:#b04d10; } html[data-cor=rosa], [data-amostra=rosa] { --acao:#b82a73; }
html { --fundo:#fff; --lateral:#e9eef3; --texto:#17212b; --suave:#4a5866; --linha:#c9d3dc; --contorno:#6b7a88; --alta:#b42318; --forte:#17212b; --sobre-forte:#fff;
  --destaque:color-mix(in srgb,var(--acao) 12%,#fff); --acao-texto:var(--acao); }
html[data-modo=escuro] { --fundo:#141a21; --lateral:#1d262f; --texto:#eef3f8; --suave:#b0bdc9; --linha:#3a4855; --contorno:#8494a3; --alta:#ffa196; --forte:#eef3f8; --sobre-forte:#17212b;
  --destaque:color-mix(in srgb,var(--acao) 26%,#1a212b); --acao-texto:color-mix(in srgb,var(--acao) 42%,#fff); color-scheme:dark; }
html[data-cor=padrao] { --destaque:#e4edfb; } html[data-cor=padrao][data-modo=escuro] { --destaque:#1b2c4a; }
* { box-sizing:border-box; } [hidden] { display:none !important; }
body { margin:0; min-height:100vh; display:flex; flex-direction:column; font:15px/22px "Public Sans","Segoe UI",system-ui,sans-serif; color:var(--texto); background:var(--fundo); }
h1, h2, h3, p, ul, dl, dd { margin:0; } h1 { font-size:32px; line-height:40px; font-weight:600; letter-spacing:-.01em; } h2 { font-size:18px; line-height:24px; font-weight:600; } h3 { font-size:16px; line-height:22px; font-weight:600; }
button, input, select, textarea { font:inherit; color:inherit; } button { cursor:pointer; } a { color:inherit; } .suave { color:var(--suave); } .alta { color:var(--alta); font-weight:600; }
:focus-visible { outline:3px solid var(--acao-texto); outline-offset:2px; }
.ic { width:20px; height:20px; flex:none; fill:none; stroke:currentColor; stroke-width:2; stroke-linecap:round; stroke-linejoin:round; }

.barra-topo { position:sticky; top:0; z-index:3; display:flex; align-items:center; gap:32px; min-height:56px; padding:0 32px; background:var(--fundo); border-bottom:1px solid var(--linha); }
.barra-topo > strong { font-weight:600; white-space:nowrap; } .barra-topo nav { display:flex; gap:24px; align-self:stretch; margin-right:auto; }
.barra-topo nav button { display:flex; align-items:center; border-block:3px solid transparent; color:var(--suave); text-decoration:none; } .barra-topo nav button:hover { color:var(--texto); }
.barra-topo nav button[aria-selected=true] { color:var(--acao-texto); font-weight:600; border-bottom-color:currentColor; }
.icones { display:flex; gap:4px; } .icones > * { display:grid; place-items:center; width:40px; height:40px; border:0; border-radius:8px; background:none; color:inherit; } .icones > *:hover { background:var(--lateral); }
.icones span { display:none; } .icones .nova { display:flex; gap:8px; align-items:center; width:auto; padding:0 14px; background:var(--destaque); color:var(--acao-texto); font-weight:600; white-space:nowrap; } .icones .nova span { display:inline; }

.btn { display:inline-flex; align-items:center; justify-content:center; min-height:40px; padding:0 20px; border:1px solid var(--contorno); border-radius:8px; background:transparent; color:var(--texto); font-weight:600; text-decoration:none; white-space:nowrap; }
.btn:hover { background:var(--destaque); } .btn:active { transform:translateY(1px); } .btn:disabled { opacity:.55; pointer-events:none; }
.btn.forte { border-color:transparent; background:var(--forte); color:var(--sobre-forte); } .btn.acao { border-color:transparent; background:var(--acao); color:#fff; } .btn.forte:hover, .btn.acao:hover { filter:brightness(1.15); }
.btn.grande { min-height:48px; padding:0 32px; font-size:16px; }
.campo { width:100%; min-height:40px; padding:8px 12px; border:1px solid var(--contorno); border-radius:8px; background:var(--fundo); } textarea.campo { min-height:76px; padding:10px 14px; resize:vertical; } ::placeholder { color:var(--suave); opacity:1; }
.recado { min-height:22px; font-weight:600; } .nota { padding:12px 16px; border-radius:8px; background:var(--lateral); font-weight:600; } .nota.erro { color:var(--alta); }

.tela { flex:1; display:grid; grid-template-columns:minmax(0,1fr); } .tela.com-lado { grid-template-columns:minmax(0,1fr) minmax(330px,456px); }
.trabalho { display:flex; flex-direction:column; gap:28px; padding:28px 32px 36px; } .lado { padding:28px 32px; background:var(--lateral); }
.foco { display:grid; gap:28px; padding:32px; border-radius:12px; background:var(--destaque); } .foco-topo { display:flex; justify-content:space-between; gap:40px; } .foco-topo > div:first-child { min-width:0; flex:1; }
.selos { display:flex; flex-wrap:wrap; gap:4px 16px; margin-bottom:12px; } .selos b { font-weight:600; color:var(--acao-texto); } .foco h1 { overflow-wrap:anywhere; margin-bottom:16px; }
.foco dl { display:grid; grid-template-columns:112px minmax(0,1fr); gap:8px 12px; } .foco dt { color:var(--suave); } .foco dd { font-weight:600; overflow-wrap:anywhere; } .foco dd.texto { font-weight:400; white-space:pre-wrap; max-width:70ch; }
.foco dd ul { list-style:none; padding:0; display:grid; gap:6px; font-weight:400; } .foco dd li b { font-weight:600; }
.relogio { flex:none; text-align:right; color:var(--suave); } .relogio b { display:block; color:var(--texto); font-size:64px; line-height:72px; font-weight:600; letter-spacing:-.03em; white-space:nowrap; }
.foco form, .foco label { display:grid; gap:8px; font-weight:600; } .foco form { gap:24px; } .foco label .campo { font-weight:400; } .foco .nome { max-width:360px; }
.botoes { display:flex; flex-wrap:wrap; gap:12px; } .fora { display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:12px 24px; padding:14px 16px; border-radius:8px; background:var(--fundo); } .fora p { flex:1 1 260px; }

.extras { display:flex; flex-wrap:wrap; gap:4px 24px; } .extras a { padding:6px 0; color:var(--acao-texto); font-weight:600; } .foco label .suave { font-weight:400; } .foco input[type=file] { padding:7px 10px; }
.foco dd .anotacoes li { white-space:pre-wrap; max-width:70ch; } .anotacoes span { display:block; } .prints { display:flex; flex-wrap:wrap; gap:8px; } .prints a { display:block; } .prints img { display:block; width:128px; height:80px; object-fit:cover; object-position:top; border-radius:6px; border:1px solid var(--linha); background:var(--fundo); }

.linhas > h2 { padding-bottom:8px; } .item { position:relative; display:flex; align-items:center; gap:16px; min-height:77px; padding:12px 0; border-top:1px solid var(--linha); } .linhas > .item:last-child { border-bottom:1px solid var(--linha); }
.item > time, .item > .quanto { flex:0 0 112px; font-size:24px; line-height:30px; font-weight:600; white-space:nowrap; } .quanto small { display:block; font-size:15px; line-height:22px; font-weight:400; color:var(--suave); }
.item > div { flex:1; min-width:0; overflow-wrap:anywhere; } .item h3 a { text-decoration:none; } .item h3 a::after { content:""; position:absolute; inset:0; } .item h3 a:hover { text-decoration:underline; } .item form, .item > .btn { position:relative; flex:none; } .item > .quando { flex:0 0 170px; }
.item .novo-problema { color:var(--acao-texto); font-weight:600; } .item.escolhido { box-shadow:inset 4px 0 var(--acao-texto); padding-left:16px; } .item.alto { align-items:flex-start; padding:20px 0; }
@media (prefers-reduced-motion:no-preference) { .chegou { animation:chegou 1.6s ease-out; } @keyframes chegou { from { background:var(--destaque); } } .gaveta { animation:abre .18s ease-out; } @keyframes abre { from { transform:translateX(40px); opacity:0; } } }

.lado > p { color:var(--suave); padding-bottom:20px; } .maquina { display:grid; gap:10px; justify-items:start; padding:20px 0; border-top:1px solid var(--linha); overflow-wrap:anywhere; } .maquina ul { list-style:none; padding:0; }
.medida { width:100%; height:6px; background:var(--linha); } .medida i { display:block; height:100%; background:var(--forte); } .lado .btn:not(.acao) { background:var(--fundo); } .lado .btn:not(.acao):hover { background:var(--destaque); }
.lado .total { display:flex; align-items:center; justify-content:space-between; min-height:56px; border-top:1px solid var(--linha); } .total:last-child { border-bottom:1px solid var(--linha); } .total b { font-size:24px; font-weight:600; } .lado .relogio { text-align:left; padding-bottom:24px; } .excel { display:grid; gap:12px; justify-items:start; padding-top:28px; } .excel label { display:grid; gap:8px; width:100%; font-weight:600; } .excel .campo { font-weight:400; }

.topo { display:flex; flex-wrap:wrap; align-items:flex-end; justify-content:space-between; gap:12px 32px; } .filtros { display:flex; flex-wrap:wrap; gap:8px; }
.filtro { min-height:40px; padding:0 16px; border:0; border-radius:8px; background:none; } .filtro:hover { background:var(--lateral); } .filtro[aria-pressed=true] { background:var(--destaque); color:var(--acao-texto); font-weight:600; }
.rolagem { overflow-x:auto; } table { width:100%; border-collapse:collapse; } th { padding:0 24px 8px 0; text-align:left; font-weight:400; color:var(--suave); white-space:nowrap; } td { padding:14px 24px 14px 0; border-block:1px solid var(--linha); vertical-align:middle; overflow-wrap:anywhere; } td:last-child { padding-right:0; } td.fim { text-align:right; } td .btn { min-width:156px; }
td small { display:block; font-size:15px; color:var(--suave); } td strong { font-size:18px; font-weight:600; } td ul { list-style:none; padding:0; } td .na-fila { font-weight:600; } td.fixo { white-space:nowrap; } td form { margin:0; }

.ajustes { max-width:1200px; } .ajustes section { display:grid; grid-template-columns:260px minmax(0,1fr); gap:12px 40px; padding:24px 0; border-top:1px solid var(--linha); } .ajustes section:last-child { border-bottom:1px solid var(--linha); } .ajustes section > div { display:grid; gap:14px; justify-items:start; } .ajustes label { font-weight:600; } .ajustes .campo { width:auto; min-width:260px; } .ajustes .campo.larga { width:min(640px,100%); } .ajustes .campo.curto { min-width:0; width:90px; text-align:center; font-weight:600; } .ajustes .recado:empty { display:none; }
.em-linha { display:flex; flex-wrap:wrap; align-items:center; gap:12px; } .marcar, .ajustes .marcar { display:flex; gap:12px; align-items:flex-start; font-weight:400; } .marcar input { flex:none; width:22px; height:22px; margin:0; accent-color:var(--acao); }
.cores { display:flex; flex-wrap:wrap; gap:8px; } .cor { display:flex; align-items:center; gap:12px; min-height:44px; padding:0 16px 0 9px; border:1px solid var(--linha); border-radius:8px; background:none; } .cor i { width:24px; height:24px; border-radius:6px; background:var(--acao); } .cor[aria-pressed=true] { font-weight:600; border-color:var(--acao-texto); box-shadow:inset 0 0 0 1px var(--acao-texto); }

.gaveta { position:fixed; z-index:5; inset:0 0 0 auto; width:min(520px,100vw); overflow:auto; padding:28px 32px 36px; background:var(--fundo); border-left:1px solid var(--linha); box-shadow:-24px 0 60px rgba(10,20,30,.28); } .gaveta header { display:flex; align-items:center; justify-content:space-between; gap:16px; margin-bottom:22px; } .gaveta header h2 { font-size:24px; line-height:30px; }
.gaveta form { display:grid; gap:18px; } .gaveta form > label { display:grid; gap:6px; font-weight:600; } .gaveta label .campo { font-weight:400; } .alta-caixa { min-height:180px !important; } .problemas { display:grid; gap:12px; padding:16px; border-radius:8px; background:var(--destaque); } .problemas small { display:block; font-size:14px; color:var(--suave); }
.instalar { justify-content:center; padding:32px; background:var(--lateral); } .instalar .passo { display:grid; gap:18px; width:min(620px,100%); margin:auto; padding:40px 44px; border-radius:12px; background:var(--fundo); } .passo svg { width:76px; }
dialog { width:min(520px,calc(100vw - 32px)); padding:28px 32px; border:0; border-radius:12px; color:var(--texto); background:var(--fundo); } dialog::backdrop { background:rgba(10,20,30,.55); } dialog h2 { font-size:24px; line-height:30px; margin-bottom:10px; } dialog p, dialog ul { margin-bottom:20px; } dialog .botoes { justify-content:flex-end; } dialog ul { padding-left:20px; display:grid; gap:6px; }
.barra { height:8px; margin-bottom:20px; background:var(--linha); } .barra i { display:block; height:100%; background:var(--acao); }

@media (max-width:1180px) { .barra-topo { flex-wrap:wrap; gap:0 20px; padding:6px 24px 0; } .barra-topo > strong { display:none; } .barra-topo nav { min-height:46px; } .trabalho, .lado { padding:24px; } .relogio b { font-size:48px; line-height:56px; } .tela.com-lado { grid-template-columns:minmax(0,1fr) 330px; } }
@media (max-width:900px) { .tela.com-lado { grid-template-columns:minmax(0,1fr); } .foco { padding:22px; } .foco-topo { flex-direction:column-reverse; gap:12px; } .relogio { text-align:left; } .item > time, .item > .quanto { flex-basis:84px; } .item > .quando { flex-basis:120px; } .ajustes section { grid-template-columns:minmax(0,1fr); } }
.barra-topo nav button { padding:0; border-inline:0; background:none; white-space:nowrap; } .vista { flex:1; display:flex; flex-direction:column; } .vista > .tela { flex:1; }
.acoes-topo { display:flex; align-items:center; gap:20px; margin-left:auto; } .titulo { display:flex; flex-direction:column; gap:2px; } .lado h2 + p { padding-bottom:20px; } .lado h2:not(:first-child) { padding-top:32px; } .lado h2 { padding-bottom:4px; }
.foco > p, .foco-topo p { max-width:64ch; } .foco h1:last-child { margin-bottom:0; } .foco .medida { height:8px; } .foco .medida i { background:var(--forte) !important; } .foco .suave { font-weight:400; } .item small { display:block; font-size:14px; } #pedidos > p { color:var(--suave); } .recado:empty { display:none; } .foco .relogio b { font-size:64px; }
.linhas .item { min-height:76px; } .item > .botoes { flex:none; justify-content:flex-end; position:relative; } .item b.situacao { display:block; font-weight:600; } .destaque { color:var(--acao-texto); font-weight:600; }
.saude > div { display:flex; align-items:baseline; gap:16px; padding:16px 0; border-top:1px solid var(--linha); } .saude > div:last-child { border-bottom:1px solid var(--linha); } .saude span:first-child { flex:0 0 176px; color:var(--suave); } .saude span:nth-child(2) { flex:1; min-width:0; overflow-wrap:anywhere; } .saude b { font-weight:600; text-align:right; } .saude h2 { padding-bottom:8px; } .saude > .botoes { border:0 !important; }
.ficha { padding-top:8px; } .ficha > div { display:flex; gap:12px; padding:12px 0; border-top:1px solid var(--linha); } .ficha dt { flex:0 0 128px; color:var(--suave); } .ficha dd { font-weight:600; min-width:0; overflow-wrap:anywhere; }
.mudou { list-style:none; padding:8px 0 0; } .mudou li { padding:12px 0; border-top:1px solid var(--linha); overflow-wrap:anywhere; } .mudou li:last-child { border-bottom:1px solid var(--linha); } .mudou span { display:block; color:var(--suave); }
.pedido { display:grid; gap:4px; padding:20px 0; border-top:1px solid var(--linha); overflow-wrap:anywhere; } .pedido:last-child { border-bottom:1px solid var(--linha); } .pedido b { font-weight:600; } .pedido h3 { padding:2px 0; }
.fabricante { display:grid; gap:12px; justify-items:start; padding:20px 0; border-top:1px solid var(--linha); } .fabricante:last-of-type { border-bottom:1px solid var(--linha); } .fabricante .botoes { align-items:center; gap:4px 16px; } .link { color:var(--acao-texto); font-weight:600; background:none; border:0; padding:6px 0; text-align:left; text-decoration:none; } .link:hover { text-decoration:underline; }
.par { display:grid; grid-template-columns:1fr 1fr; gap:20px; } .foco .marcar { display:flex; } .foco .marcar span { font-weight:400; } .foco .marcar b { display:block; font-weight:600; } .foco textarea.campo { min-height:140px; } .foco form { gap:28px; justify-items:start; } .foco form > * { max-width:100%; } .foco form > label:not(.marcar), .foco form > .par { width:100%; } #ver-print { max-width:100%; max-height:200px; border:1px solid var(--linha); border-radius:8px; }
.ferramentas { display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin-bottom:16px; } .ferramentas .busca { flex:0 1 330px; margin-right:8px; } td b { font-size:16px; font-weight:600; } .velho { color:var(--alta) !important; } td.numero, th.numero { text-align:right; }
.disco { display:grid; gap:10px; padding:20px 0; border-top:1px solid var(--linha); } .disco:last-child { border-bottom:1px solid var(--linha); } .disco > div:first-child { display:flex; justify-content:space-between; align-items:baseline; gap:16px; } .disco strong { font-size:24px; line-height:30px; font-weight:600; } .medida i.critico { background:var(--alta); }
.totais { display:flex; flex-wrap:wrap; gap:8px 40px; } .totais div { color:var(--suave); } .totais b { display:block; color:var(--texto); font-size:32px; line-height:40px; font-weight:600; } .avisos { min-width:200px; } .col-disco { min-width:170px; }
.campos { display:grid; grid-template-columns:1fr 1fr; gap:14px 16px; margin-bottom:16px; } dialog label { display:grid; gap:6px; font-weight:600; } dialog label .campo, dialog label small { font-weight:400; } dialog { width:min(620px,calc(100vw - 32px)); } dialog textarea { width:100%; min-height:96px; padding:10px 14px; border:1px solid var(--contorno); border-radius:8px; background:var(--fundo); } dialog img { display:block; width:100%; max-height:230px; object-fit:cover; object-position:top; border:1px solid var(--linha); border-radius:8px; margin-bottom:16px; } .lista { list-style:none; padding:0 !important; } .lista .critico { color:var(--alta); font-weight:600; }
dialog .pedido { padding:14px 0; } dialog .pedido .botoes { justify-content:flex-start; gap:4px 20px; } #e-historico { margin-top:20px; }
.passos { margin:0 0 16px; padding-left:20px; display:grid; gap:6px; } .etapas { list-style:none; padding:0; display:grid; gap:6px; color:var(--suave); } .etapas li:last-child { color:var(--texto); font-weight:600; } .andando { height:4px; overflow:hidden; background:var(--linha); } .andando i { display:block; width:30%; height:100%; background:var(--acao); } @media (prefers-reduced-motion:no-preference) { .andando i { animation:andar 1.4s ease-in-out infinite; } @keyframes andar { from { transform:translateX(-100%); } to { transform:translateX(340%); } } }
footer { padding:12px 32px 24px; color:var(--suave); font-size:14px; }
@media (max-width:900px) { .par, .campos { grid-template-columns:1fr; } .item { flex-wrap:wrap; } .saude > div { flex-wrap:wrap; } .saude span:first-child { flex-basis:100%; } .saude b { text-align:left; } .foco .relogio b { font-size:48px; } }
@media (max-width:640px) { .barra-topo nav { order:3; width:100%; overflow-x:auto; margin:0; } .acoes-topo { width:100%; justify-content:space-between; } .trabalho, .lado { padding:20px 16px; } .barra-topo { padding:6px 16px 0; } }
@media print { .barra-topo nav, .acoes-topo, .ferramentas, .btn { display:none; } .barra-topo { position:static; } .vista[hidden] { display:block !important; } }
"""

SCRIPT = """
(function () {
  var raiz = document.documentElement, abas = [].slice.call(document.querySelectorAll('.aba'));
  function abrir(nome) {
    if (!document.getElementById('v-' + nome)) nome = 'painel';
    abas.forEach(function (a) { a.setAttribute('aria-selected', String(a.dataset.vista === nome)); });
    document.dispatchEvent(new CustomEvent('vista', { detail: nome }));
    document.querySelectorAll('.vista').forEach(function (v) { v.hidden = v.id !== 'v-' + nome; });
    window.scrollTo(0, 0);
  }
  document.querySelectorAll('[data-vista]').forEach(function (a) {
    a.addEventListener('click', function () { history.replaceState(null, '', '#' + a.dataset.vista); abrir(a.dataset.vista); });
  });
  window.addEventListener('hashchange', function () { abrir(location.hash.slice(1)); });
  abrir(location.hash.slice(1));

  var modo = document.querySelector('.modo'); if (modo) modo.addEventListener('click', function () {
    raiz.dataset.modo = raiz.dataset.modo === 'escuro' ? 'claro' : 'escuro';
    if (window.chamar) return chamar('config', { modo: raiz.dataset.modo }).catch(function () {});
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
    var li = document.createElement('li'); li.className = cor; li.textContent = texto; el('drv-feitos').appendChild(li);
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

  // Ajustes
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

  // Ativos
  if (!el('d-ativo')) return;
  var campos = ['tipo', 'fabricante', 'modelo', 'serie', 'nome', 'responsavel', 'setor', 'patrimonio', 'quantidade', 'compra', 'garantia_meses'], atual = {};
  function abrirAtivo(a) {
    atual = a; var auto = a.origem === 'automatico';
    campos.forEach(function (c) { var i = el('a-' + c); i.value = a[c] || (c === 'quantidade' ? 1 : c === 'tipo' ? 'Celular' : ''); i.disabled = auto && ['fabricante', 'modelo', 'serie', 'nome', 'quantidade'].indexOf(c) >= 0; });
    el('ativo-titulo').textContent = a.id ? 'Editar ativo' : 'Adicionar ativo';
    el('ativo-nota').textContent = auto ? 'Modelo, série e nome vêm do próprio computador.' : 'Com número de série ou IMEI, o aparelho nunca é contado duas vezes.';
    el('baixa').hidden = !a.id; el('baixa').textContent = a.baixado ? 'Voltar para a contagem' : 'Dar baixa'; el('r-ativo').textContent = '';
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
      var caixa = document.createElement('div'), nome = document.createElement('h3'), quando = document.createElement('span'), linha = document.createElement('div'); caixa.className = 'pedido'; quando.className = 'suave'; linha.className = 'botoes';
      nome.textContent = e.pessoa + (e.setor ? ', ' + e.setor : ''); quando.textContent = 'De ' + br(e.entregue) + (e.devolvido ? ' a ' + br(e.devolvido) : ' até hoje') + [e.obs, e.obs_devolucao].filter(Boolean).map(function (t) { return '. ' + t; }).join('');
      [['entrega', 'Termo de entrega em PDF']].concat(e.devolvido ? [['devolucao', 'Termo de devolução em PDF']] : []).forEach(function (t) {
        var b = document.createElement('button'); b.type = 'button'; b.className = 'link'; b.textContent = t[1]; b.addEventListener('click', function () { baixarTermo(b, n, t[0]); }); linha.appendChild(b);
      });
      caixa.appendChild(nome); caixa.appendChild(quando); caixa.appendChild(linha); h.appendChild(caixa);
    });
  }
  function baixarTermo(b, n, tipo) {
    var texto = b.textContent; b.disabled = true; b.textContent = 'Gerando o PDF...';
    fetch(location.pathname + 'termo.pdf?id=' + entrega.id + '&n=' + n + '&tipo=' + tipo).then(function (r) {
      if (!r.ok) return r.text().then(function (t) { throw new Error(t); });
      var nome = (/filename="([^"]+)"/.exec(r.headers.get('Content-Disposition')) || [0, 'termo.pdf'])[1];
      return r.blob().then(function (c) { var a = document.createElement('a'); a.href = URL.createObjectURL(c); a.download = nome; document.body.appendChild(a); a.click(); a.remove(); el('r-entrega').textContent = 'PDF salvo na pasta Downloads.'; });
    }).catch(function (e) { el('r-entrega').textContent = e.message; }).then(function () { b.disabled = false; b.textContent = texto; });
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
    if (nova) { bAtu.classList.add('nova'); bAtu.querySelector('span').textContent = bAtu.title = 'Atualizar para ' + nova; }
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
    var aba = (document.querySelector('.aba[aria-selected=true]') || { dataset: { vista: 'painel' } }).dataset.vista;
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

_ICONES = {
    "atualizar": "<path d='M20 11a8 8 0 1 0-2.3 6.2M20 5v6h-6'/>",
    "enviar": "<path d='M4 5h16v12H9l-5 4z'/><path d='M12 8v3M12 14h.01'/>",
    "modo": "<circle cx='12' cy='12' r='9'/><path d='M12 3v18a9 9 0 0 0 0-18z' fill='currentColor'/>",
}


def icone(nome):
    return f"<svg class='ic' viewBox='0 0 24 24' aria-hidden='true'>{_ICONES[nome]}</svg>"
