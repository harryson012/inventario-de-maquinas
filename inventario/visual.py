"""Marca, ícones e o JavaScript das telas. As folhas de estilo ficam em estilo.py."""

from .estilo import ESTILO  # noqa: F401

SCRIPT = """
(function () {
  var raiz = document.documentElement, abas = [].slice.call(document.querySelectorAll('.aba'));
  var peca = document.querySelector('.encaixe'), calmo = matchMedia('(prefers-reduced-motion: reduce)').matches, onde = null;
  // A peça vermelha solta da aba antiga, anda por fora e encaixa na nova.
  function encaixar(aba, anima) {
    if (!peca || !aba) return; var de = onde, para = { x: aba.offsetLeft, y: aba.offsetTop }; onde = para;
    peca.style.width = aba.offsetWidth + 'px'; peca.style.height = aba.offsetHeight + 'px'; peca.style.transform = 'translate(' + para.x + 'px,' + para.y + 'px)';
    if (!anima || calmo || !de || (de.x === para.x && de.y === para.y)) return;
    var t = function (x, y) { return 'translate(' + x + 'px,' + y + 'px)'; }, solta = de.x === para.x ? [9, 0] : [0, -9];
    peca.animate([{ transform: t(de.x, de.y), easing: 'ease-in' }, { transform: t(de.x + solta[0], de.y + solta[1]), offset: .2, easing: 'cubic-bezier(.45,0,.2,1)' }, { transform: t(para.x + solta[0], para.y + solta[1]), offset: .78, easing: 'cubic-bezier(.3,1.6,.6,1)' }, { transform: t(para.x, para.y) }], { duration: 360 });
  }
  addEventListener('resize', function () { encaixar(document.querySelector('.aba[aria-selected=true]')); });
  function abrir(nome) {
    if (!document.getElementById('v-' + nome)) nome = (document.getElementById('v-painel') || document.querySelector('.vista') || { id: 'v-painel' }).id.slice(2);
    var primeira = !onde;
    abas.forEach(function (a) { a.setAttribute('aria-selected', String(a.dataset.vista === nome)); if (a.dataset.vista === nome) encaixar(a, true); });
    var recarga = primeira && (performance.getEntriesByType('navigation')[0] || {}).type === 'reload';
    document.querySelectorAll('.vista').forEach(function (v) {
      v.hidden = v.id !== 'v-' + nome; v.classList.remove('entra'); if (v.hidden || recarga) return;
      [].forEach.call(v.children, function (f, n) { f.style.setProperty('--n', n); }); v.querySelectorAll('tbody tr:nth-child(-n+12), .peca').forEach(function (f, n) { f.style.setProperty('--n', n % 12); }); v.querySelectorAll('.monte, .torre, .muro').forEach(function (m) { [].forEach.call(m.children, function (f, n) { f.style.setProperty('--n', n); }); });
      void v.offsetWidth; v.classList.add('entra'); setTimeout(function () { v.classList.remove('entra'); }, 1700);
    });
    document.dispatchEvent(new CustomEvent('vista', { detail: nome }));
    window.scrollTo(0, 0);
  }
  document.querySelectorAll('[data-vista]').forEach(function (a) {
    a.addEventListener('click', function () { history.replaceState(null, '', '#' + a.dataset.vista); abrir(a.dataset.vista); });
  });
  window.addEventListener('hashchange', function () { abrir(location.hash.slice(1)); });
  abrir(location.hash.slice(1));

  var recolher = document.getElementById('recolher'); if (recolher) recolher.addEventListener('click', function () {
    raiz.dataset.menu = raiz.dataset.menu === 'compacto' ? '' : 'compacto'; try { localStorage.setItem('menu', raiz.dataset.menu); } catch (e) {} this.blur();
    setTimeout(function () { encaixar(document.querySelector('.aba[aria-selected=true]')); }, 240);
  });
  var nav = document.querySelector('.nav'); if (nav) nav.addEventListener('transitionend', function (ev) { if (ev.target === nav) encaixar(document.querySelector('.aba[aria-selected=true]')); });

  // Procurar em tudo que está na tela: abas, aparelhos, programas e ativos
  var procura = document.getElementById('procura'), achados = document.getElementById('achados');
  if (procura) (function () {
    var simples = function (t) { return t.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''); };
    function mostrar() {
      var termo = simples(procura.value.trim()); achados.innerHTML = ''; achados.hidden = termo.length < 2; if (achados.hidden) return;
      var itens = []; abas.forEach(function (a) { var n = a.getAttribute('aria-label'); if (simples(n).indexOf(termo) >= 0) itens.push([n, 'Abrir', a.dataset.vista, '']); });
      [['v-drivers', 'Drivers', 1], ['p-daqui', 'Programas', 0], ['v-programas', 'Programas', 0], ['v-ativos', 'Ativos', 0], ['v-estoque', 'Estoque', 2]].forEach(function (g) {
        if (g[0] === 'v-programas' && document.getElementById('p-daqui')) return; var area = document.getElementById(g[0]); if (!area) return;
        area.querySelectorAll('.filtravel tbody tr').forEach(function (l) { if (itens.length < 40 && simples(l.textContent).indexOf(termo) >= 0) { var c = l.cells[g[2]], t = (c.firstChild && c.firstChild.textContent.trim()) || c.textContent; itens.push([t === '-' ? l.cells[2].textContent : t, g[1], area.closest('.vista').id.slice(2), t === '-' ? '' : t]); } });
      });
      itens.forEach(function (i) { var b = document.createElement('button'), n = document.createElement('span'), o = document.createElement('small'); b.type = 'button'; n.textContent = i[0]; o.textContent = i[1]; b.appendChild(n); b.appendChild(o);
        b.addEventListener('click', function () { history.replaceState(null, '', '#' + i[2]); abrir(i[2]); achados.hidden = true; procura.value = ''; var campo = document.querySelector('#v-' + i[2] + ' .busca'); if (i[3] && campo) { campo.value = i[3]; campo.dispatchEvent(new Event('input')); campo.scrollIntoView({ block: 'center' }); } });
        achados.appendChild(b); });
      if (!itens.length) { var p = document.createElement('p'); p.textContent = 'Nada encontrado nesta máquina nem nos ativos.'; achados.appendChild(p); }
    }
    procura.addEventListener('input', mostrar); procura.addEventListener('focus', mostrar); document.addEventListener('pointerdown', function (ev) { if (!ev.target.closest('.procurar')) achados.hidden = true; });
    addEventListener('keydown', function (ev) { if (ev.ctrlKey && ev.key.toLowerCase() === 'k') { ev.preventDefault(); procura.focus(); procura.select(); } if (ev.key === 'Escape' && !achados.hidden) { achados.hidden = true; procura.blur(); }
      if (ev.key === 'ArrowDown' && ev.target.closest('.procurar')) { ev.preventDefault(); var b = [].slice.call(achados.querySelectorAll('button')); (b[b.indexOf(document.activeElement) + 1] || b[0] || procura).focus(); } });
  })();

  // Curva do disco: a leitura mais perto do ponteiro
  document.querySelectorAll('.curva[data-pontos]').forEach(function (c) {
    var pontos = JSON.parse(c.dataset.pontos), svg = c.querySelector('svg'), dica = c.querySelector('.dica'), haste = c.querySelector('.haste');
    svg.addEventListener('pointermove', function (ev) {
      var r = svg.getBoundingClientRect(), x = 100 * (ev.clientX - r.left) / r.width, p = pontos.reduce(function (a, b) { return Math.abs(b[0] - x) < Math.abs(a[0] - x) ? b : a; });
      dica.hidden = haste.hidden = false; dica.textContent = p[1]; haste.style.left = p[0] + '%'; dica.style.left = 'clamp(0px, calc(' + p[0] + '% - ' + dica.offsetWidth / 2 + 'px), calc(100% - ' + dica.offsetWidth + 'px))';
    });
    svg.addEventListener('pointerleave', function () { dica.hidden = haste.hidden = true; });
  });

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
  document.querySelectorAll('[data-procurar]').forEach(function (b) { b.addEventListener('click', function () {
    var campo = document.querySelector('.filtravel .busca'), novo = campo.value === b.dataset.procurar ? '' : b.dataset.procurar; campo.value = novo; campo.dispatchEvent(new Event('input'));
    document.querySelectorAll('[data-procurar]').forEach(function (o) { o.setAttribute('aria-pressed', String(o === b && !!novo)); }); if (novo) campo.scrollIntoView({ block: 'start' });
  }); });
  window.ligarFiltro = ligarFiltro; document.querySelectorAll('.filtravel').forEach(ligarFiltro);
})();
"""

# Só entra nas páginas abertas pelo programa: fala com ele e avisa que a janela continua aberta.
SCRIPT_PROGRAMA = """
(function () {
  var base = location.pathname;
  window.chamar = function (acao, dados) {
    return fetch(base + acao, { method: 'POST', body: JSON.stringify(dados || {}) }).then(
      function (r) { return r.json().then(function (j) { if (r.status === 401 && !document.querySelector('.porta, .faixa')) location.reload(); if (!r.ok) throw new Error(j.erro || 'erro'); return j; }); },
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
# Pedir ajuda: serve dentro do programa e na tela do cliente.
SCRIPT_AJUDA = """
(function () {
  var el = function (i) { return document.getElementById(i); }; if (!el('form-ajuda')) return;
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
      el('p-descricao').value = ''; el('p-urgente').checked = false; arquivo.value = ''; mostrarPrint(); recado.textContent = 'Enviado. Acompanhe a resposta nesta tela.'; olharPedidos();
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
  document.querySelectorAll('#d-avaliar [data-fechar]').forEach(function (b) { b.addEventListener('click', function () { b.closest('dialog').close(); }); });
})();
"""

# Contas e formulários simples: servem dentro do programa e na tela do cliente.
SCRIPT_CONTAS = """
(function () {
  var el = function (i) { return document.getElementById(i); };
  function frase(t) { t = t.charAt(0).toUpperCase() + t.slice(1); return /[.!?]$/.test(t) ? t : t + '.'; }
  function recadoDe(n) { return (n.matches('form') && n.querySelector('.recado')) || n.closest('.item, .cartao').querySelector('.recado'); }
  window.dadosDe = function (f) { var d = {}; [].forEach.call(f.elements, function (c) { if (c.name && (c.type !== 'radio' || c.checked)) d[c.name] = c.type === 'checkbox' ? c.checked : c.value; }); return d; };
  document.querySelectorAll('[data-conta]').forEach(function (f) { f.addEventListener('submit', function (ev) {
    ev.preventDefault(); var recado = recadoDe(f), botao = f.querySelector('.btn:not([type=button])'), nome = botao.textContent; recado.textContent = ''; botao.disabled = true; botao.textContent = 'Aguarde...';
    chamar(f.dataset.conta, dadosDe(f)).then(function (r) { if (r.recado) { recado.textContent = r.recado; if (!f.closest('dialog')) f.reset(); return; } location.reload(); },
      function (e) { recado.textContent = frase(e.message); }).then(function () { botao.disabled = false; botao.textContent = nome; });
  }); });
  document.querySelectorAll('[data-acao]').forEach(function (b) { b.addEventListener('click', function () {
    var recado = recadoDe(b), nome = b.textContent; b.disabled = true; b.textContent = 'Aguarde...'; recado.textContent = '';
    chamar(b.dataset.acao).then(function (r) { if (!r.recado) return location.reload(); recado.textContent = r.recado; if (b.dataset.mostra) { var f = el(b.dataset.mostra); f.hidden = false; f.elements[0].focus(); nome = 'Enviar outro código'; } },
      function (e) { recado.textContent = frase(e.message); }).then(function () { b.disabled = false; b.textContent = nome; });
  }); });
  function mudar(b, d) { chamar('conta-mudar', d).then(function () { location.reload(); }, function (e) { recadoDe(b).textContent = frase('não deu para mudar: ' + e.message); }); }
  document.querySelectorAll('[data-mudar]').forEach(function (b) { b.addEventListener('click', function () { mudar(b, { id: b.dataset.mudar, ativa: !!b.dataset.ativa }); }); });
  document.querySelectorAll('[data-papel-de]').forEach(function (s) { s.addEventListener('change', function () { mudar(s, { id: s.dataset.papelDe, papel: s.value }); }); });
  if (el('d-excluir-conta')) (function () {
    var d = el('d-excluir-conta'), qual = '';
    document.querySelectorAll('[data-excluir-conta]').forEach(function (b) { b.addEventListener('click', function () {
      qual = b.dataset.excluirConta; d.querySelector('.recado').textContent = ''; el('ec-texto').textContent = b.closest('li').querySelector('b').textContent + ' deixa de entrar em todos os computadores, e não dá para desfazer. Os chamados que essa pessoa abriu ou atendeu continuam.'; d.showModal();
    }); });
    el('ec-sim').addEventListener('click', function () { chamar('conta-excluir', { id: qual }).then(function () { location.reload(); }, function (e) { d.querySelector('.recado').textContent = frase('não deu para excluir: ' + e.message); }); });
  })();
  if (el('f-correio')) (function () {
    var f = el('f-correio'); function ver() { f.querySelectorAll('[data-servico]').forEach(function (n) { n.hidden = n.dataset.servico !== f.elements.servico.value; }); }
    f.elements.servico.addEventListener('change', ver); ver();
  })();
  if (el('sair-da-conta')) el('sair-da-conta').addEventListener('click', function () { chamar('conta-sair').then(function () { location.reload(); }, function () { location.reload(); }); });
})();
"""

# A porta: entrar, criar a conta e trocar a senha com o código do e-mail.
SCRIPT_ENTRAR = """
(function () {
  var el = function (i) { return document.getElementById(i); }, forms = [].slice.call(document.querySelectorAll('[data-login]'));
  function forma(nome) { return forms.filter(function (f) { return f.dataset.login === nome; })[0]; }
  function mostrar(nome, quem) {
    var f = forma(nome); forms.forEach(function (o) { o.hidden = o !== f; o.querySelector('.recado').textContent = ''; });
    if (quem !== undefined && f.elements.usuario) f.elements.usuario.value = quem; if (nome === 'redefinir') { el('para-quem').textContent = quem; f.elements.codigo.value = ''; }
    var vazio = [].filter.call(f.elements, function (c) { return c.name && c.type !== 'hidden' && c.type !== 'checkbox' && !c.value; })[0]; if (vazio) vazio.focus(); window.scrollTo(0, 0);
  }
  function errou(f, e) { var t = e.message; t = t.charAt(0).toUpperCase() + t.slice(1); f.querySelector('.recado').textContent = /[.!?]$/.test(t) ? t : t + '.'; }
  forms.forEach(function (f) { f.addEventListener('submit', function (ev) {
    ev.preventDefault(); var botao = f.querySelector('.btn.largo'), d = {}; [].forEach.call(f.elements, function (c) { if (c.name) d[c.name] = c.type === 'checkbox' ? c.checked : c.value; });
    f.querySelector('.recado').textContent = ''; botao.disabled = true; botao.classList.add('enviando');
    function solta() { botao.disabled = false; botao.classList.remove('enviando'); }
    chamar(f.dataset.login, d).then(function (r) { if (!r.enviado) return location.reload(); solta(); mostrar('redefinir', d.usuario); },
      function (e) { solta(); errou(f, e); var s = f.elements[{ entrar: 'senha', redefinir: 'codigo' }[f.dataset.login]]; if (s) { s.focus(); s.select(); } });
  }); });
  document.querySelectorAll('[data-ir]').forEach(function (b) { b.addEventListener('click', function () { var u = b.closest('form').elements.usuario; mostrar(b.dataset.ir, u ? u.value : undefined); }); });
  document.querySelectorAll('[data-reenviar]').forEach(function (b) { b.addEventListener('click', function () {
    var f = b.closest('form'), nome = b.textContent; b.disabled = true; b.textContent = 'Enviando...'; f.querySelector('.recado').textContent = '';
    chamar('esqueci', { usuario: f.elements.usuario.value }).then(function () { b.textContent = 'Enviado'; }, function (e) { errou(f, e); b.textContent = nome; }).then(function () { setTimeout(function () { b.disabled = false; b.textContent = nome; }, b.textContent === 'Enviado' ? 60000 : 0); });
  }); });
  document.querySelectorAll('.ver').forEach(function (b) { b.addEventListener('click', function () { var c = b.previousElementSibling, mostrar = c.type === 'password'; c.type = mostrar ? 'text' : 'password'; b.setAttribute('aria-pressed', String(mostrar)); b.setAttribute('aria-label', mostrar ? 'Esconder a senha' : 'Mostrar a senha'); c.focus(); }); });
  document.querySelectorAll('.maiusculas').forEach(function (p) { var c = p.parentNode.querySelector('input'); ['keydown', 'keyup'].forEach(function (n) { c.addEventListener(n, function (ev) { if (ev.getModifierState) p.hidden = !ev.getModifierState('CapsLock'); }); }); c.addEventListener('blur', function () { p.hidden = true; }); });
  document.querySelectorAll('[data-forca]').forEach(function (q) { el(q.dataset.forca).addEventListener('input', function () {
    var s = this.value, n = s.length < 8 ? 0 : 1 + (s.length >= 12) + (/[a-z]/i.test(s) && /[^a-z]/i.test(s) && s.length >= 10); n = Math.min(n, 3); q.dataset.nivel = s ? Math.max(n, .5) : 0; q.querySelector('span').textContent = !s ? 'Use 8 caracteres ou mais' : ['Curta demais', 'Serve, mas pode ser maior', 'Boa', 'Forte'][n];
  }); });
  document.querySelectorAll('[data-de-novo]').forEach(function (b) { b.addEventListener('click', function () { location.reload(); }); });
})();
"""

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

  // Estoque, licenças e manutenção: a janela abre com os dados da linha
  document.addEventListener('click', function (ev) {
    var b = ev.target.closest('[data-janela]'); if (!b) return; var d = el(b.dataset.janela), f = d.querySelector('form'), v = JSON.parse(b.dataset.dados || '{}'); f.reset(); f.querySelector('.recado').textContent = '';
    [].forEach.call(f.elements, function (c) { if (!c.name || c.type === 'radio') return; if (v[c.name] !== undefined) c.value = v[c.name]; else if (c.type === 'hidden') c.value = ''; });
    d.querySelectorAll('[data-texto]').forEach(function (t) { t.textContent = v[t.dataset.texto] || ''; }); d.querySelectorAll('[data-titulo]').forEach(function (t) { t.textContent = t.dataset.titulo.split('|')[v.id ? 1 : 0]; });
    d.querySelectorAll('[data-so]').forEach(function (t) { t.hidden = (t.dataset.so === 'antigo') !== !!v.id; }); d.querySelectorAll('[data-excluir]').forEach(function (t) { t.textContent = t.dataset.nome || (t.dataset.nome = t.textContent); delete t.dataset.certeza; });
    d.querySelectorAll('[data-se]').forEach(function (t) { t.hidden = !v[t.dataset.se]; });
    if (f.tipo) mudarTipo(); d.showModal();
  });
  function mudarTipo() { var f = el('d-movimento').querySelector('form'), t = f.querySelector('[name=tipo]:checked').value; el('m-quantas').textContent = { entrada: 'Quantas chegaram', saida: 'Quantas saíram', acerto: 'Quantas há na prateleira' }[t]; f.querySelectorAll('[data-mov]').forEach(function (l) { l.hidden = l.dataset.mov !== t; }); }
  document.querySelectorAll('#d-movimento [name=tipo]').forEach(function (r) { r.addEventListener('change', mudarTipo); });
  document.querySelectorAll('[data-excluir]').forEach(function (b) { b.addEventListener('click', function () {
    var f = b.closest('form'); if (!b.dataset.certeza) { b.dataset.certeza = '1'; b.textContent = 'Clique de novo para confirmar'; return; }
    chamar(b.dataset.excluir, { id: f.elements.id.value }).then(function () { location.reload(); }, function (e) { f.querySelector('.recado').textContent = 'Não deu certo: ' + e.message + '.'; });
  }); });
  document.querySelectorAll('[data-usa]').forEach(function (b) { b.addEventListener('click', function () {
    el('quem-titulo').textContent = b.dataset.nome; el('quem-lista').innerHTML = '';
    JSON.parse(b.dataset.usa).forEach(function (o) { var li = novo('li', o.maquina + (o.responsavel ? ', ' + o.responsavel : '')); li.appendChild(novo('small', o.versao)); el('quem-lista').appendChild(li); }); el('d-quem').showModal();
  }); });
  document.querySelectorAll('[data-manutencao]').forEach(function (b) { b.addEventListener('click', function () {
    var d = el('d-manutencao'), f = d.querySelector('form'), lista = el('mn-lista'); f.reset(); f.elements.id.value = b.dataset.manutencao; f.querySelector('.recado').textContent = ''; d.querySelector('h2').textContent = b.dataset.nome; el('mn-total').textContent = 'Lendo...'; lista.innerHTML = ''; d.showModal();
    chamar('manutencao', { id: b.dataset.manutencao }).then(function (r) {
      el('mn-total').textContent = r.lista.length ? 'Peças e serviços até hoje: ' + r.total + '.' : 'Nada registrado ainda nesta máquina.';
      r.lista.forEach(function (m) { var li = novo('li', ''), t = novo('span', m.texto); t.appendChild(novo('small', m.data.split('-').reverse().join('/') + (m.quem ? ', ' + m.quem : '') + (m.chamado ? ', chamado ' + m.chamado : ''))); li.appendChild(t); li.appendChild(novo('b', m.custo)); lista.appendChild(li); });
    }, function (e) { el('mn-total').textContent = 'Não deu para ler: ' + e.message + '.'; });
  }); });

  // Chamados da equipe: a lista se atualiza sozinha enquanto ninguém procura nem edita
  setInterval(function () {
    var f = el('fila'); if (!f || el('v-chamados').hidden || document.querySelector('dialog[open]')) return;
    var busca = f.querySelector('.busca'), chip = f.querySelector('.chip[aria-pressed=true]'); if (busca && (busca.value || document.activeElement === busca || chip.dataset.situacao)) return;
    chamar('fila').then(function (r) { if (document.querySelector('dialog[open]') || f.dataset.antes === r.lista) return; f.dataset.antes = r.lista; f.innerHTML = r.lista; f.querySelectorAll('.filtravel').forEach(ligarFiltro); }).catch(function () {});
  }, 10000);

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
  var campos = ['tipo', 'fabricante', 'modelo', 'serie', 'nome', 'responsavel', 'setor', 'patrimonio', 'quantidade', 'compra', 'garantia_meses', 'valor'], atual = {};
  function abrirAtivo(a) {
    atual = a; var auto = a.origem === 'automatico';
    campos.forEach(function (c) { var i = el('a-' + c); i.value = (c === 'valor' && a[c] ? a[c].toFixed(2).replace('.', ',') : a[c]) || (c === 'quantidade' ? 1 : c === 'tipo' ? 'Celular' : ''); i.disabled = auto && ['fabricante', 'modelo', 'serie', 'nome', 'quantidade'].indexOf(c) >= 0; });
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
(function () { var m; try { m = localStorage.getItem('menu'); } catch (e) {} document.documentElement.dataset.menu = m !== null && m !== undefined ? m : innerWidth < 1180 ? 'compacto' : ''; })();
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
    "estoque": "<path d='M3 8l9-4 9 4v9l-9 4-9-4zM3 8l9 4 9-4M12 12v9'/>",
    "licencas": "<rect x='3' y='5' width='18' height='14' rx='2'/><path d='M7 10h6M7 14h4'/><circle cx='16.5' cy='13' r='2.2'/>",
    "ajustes": "<circle cx='12' cy='12' r='3.2'/><path d='M12 2v4M12 18v4M2 12h4M18 12h4M4.9 4.9l2.9 2.9M16.2 16.2l2.9 2.9M19.1 4.9l-2.9 2.9M7.8 16.2l-2.9 2.9'/>",
    "chamados": "<path d='M4 7a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v3a2 2 0 0 0 0 4v3a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2v-3a2 2 0 0 0 0-4z'/><path d='M14 5v3M14 10.5v3M14 16v3'/>",
    "ajuda": "<circle cx='12' cy='12' r='9'/><path d='M9.5 9.5a2.5 2.5 0 1 1 3.6 2.2c-.8.4-1.1.9-1.1 1.8M12 16.8h.01'/>",
    "saude": "<path d='M12 20s-8-4.8-8-10.5A4.5 4.5 0 0 1 12 7a4.5 4.5 0 0 1 8 2.5C20 15.2 12 20 12 20z'/>",
    "mais": "<path d='M12 5v14M5 12h14'/>",
    "baixar": "<path d='M12 4v11M7 10l5 5 5-5M4 20h16'/>",
    "seta": "<path d='M4 12h15M13 6l6 6-6 6'/>",
    "recolher": "<path d='M4 5h16v14H4zM9 5v14M16 9l-3 3 3 3'/>",
    "buscar": "<circle cx='10.5' cy='10.5' r='6.5'/><path d='M15.5 15.5L21 21'/>",
    "processador": "<rect x='7' y='7' width='10' height='10' rx='1.5'/><path d='M10 3v4M14 3v4M10 17v4M14 17v4M3 10h4M3 14h4M17 10h4M17 14h4'/>",
    "bateria": "<rect x='3' y='8' width='16' height='9' rx='2'/><path d='M22 11v3M7 11v3M11 11v3'/>",
    "protecao": "<path d='M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z'/>",
    "sair": "<path d='M14 4H5v16h9M10 12h11M17 8l4 4-4 4'/>",
    "olho": "<path d='M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z'/><circle cx='12' cy='12' r='2.8'/>",
    "modo": "<circle cx='12' cy='12' r='9'/><path d='M12 3v18a9 9 0 0 0 0-18z' fill='currentColor'/>",
}


def icone(nome):
    return f"<svg class='ic' viewBox='0 0 24 24' aria-hidden='true'>{_ICONES[nome]}</svg>"
