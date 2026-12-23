"""Telas do Estoque e das Licenças, e as janelas de peça, movimento, manutenção e licença."""

import json
from datetime import date

from . import estoque, licencas
from .relatorio import _data_br, _e, _quantos, _tabela, _topo
from .telas import PECAS_POR_MODELO, _opcoes, entrar
from .visual import icone

SEM_PASTA = "Confira a rede ou troque a pasta em Ajustes."


def _dados(valor):
    return _e(json.dumps(valor, ensure_ascii=False))


def _maquinas(programa):
    return {a["id"]: f"{a['nome'] or a['modelo']}" + (f", {a['responsavel']}" if a["responsavel"] else "") for a in programa["ativos"] if not a["baixado"] and a["quantidade"] == 1}


def _erro(titulo, texto, motivo):
    return _topo(titulo, texto) + f"<div class='aviso duvida'>{icone('alerta')}<span>{_e(motivo)}. {SEM_PASTA}</span></div>"


# ---------- Estoque ----------

def _pilha_da_peca(p):
    """Uma peça na tela para cada uma na prateleira. As vazias são as que faltam para o mínimo."""
    n = max(0, p["quantidade"])
    mostra = min(n, PECAS_POR_MODELO)
    mais = f"<span>e mais {n - mostra}</span>" if n > mostra else ""
    vagas = "<i class='pc falta'></i>" * min(max(0, p["minimo"] - n), PECAS_POR_MODELO - mostra)
    return f"<div class='monte' aria-hidden='true'>{'<i class=pc></i>' * mostra}{mais}{vagas}</div>"


def _pequeno(texto):
    return f"<small>{_e(texto)}</small>" if texto else ""


def pagina_estoque(programa):
    titulo, texto = "Estoque", "Memórias, discos, mouses e cabos. A peça sai daqui sozinha quando é usada em um chamado."
    if not programa["conta"]:
        return entrar(programa, titulo, texto)
    try:
        pecas, movimentos = estoque.pecas(), estoque.movimentos()
        todas = {p["id"]: p["nome"] for p in estoque.pecas(arquivadas=True)}
    except (OSError, RuntimeError) as erro:
        return _erro(titulo, texto, str(erro))
    acabando = sum(map(estoque.acabando, pecas))
    aviso = f"<div class='aviso'>{icone('alerta')}<span>{_quantos(acabando, 'peça está', 'peças estão')} no mínimo ou abaixo dele.</span></div>" if acabando else ""
    botoes = f"<div class='linha'><button class='btn' data-janela='d-peca'>{icone('mais')}Adicionar peça</button></div>"
    if not pecas:
        return _topo(titulo, texto) + botoes + "<p>Nenhuma peça ainda. Comece pelas que mais saem, com a quantidade que há na prateleira e o mínimo para avisar.</p>" + _janelas(programa)
    linhas = "".join(
        f"<div class='modelo peca-estoque{' acabando' if estoque.acabando(p) else ''}' role='listitem'><div><b>{_e(p['nome'])}</b>{_pequeno(('Avisa com ' + str(p['minimo']) if p['minimo'] else 'Sem mínimo') + (', ' + estoque.reais(p['custo']) + ' cada' if p['custo'] else ''))}</div>"
        f"{_pilha_da_peca(p)}<strong>{p['quantidade']}<span class='so-leitor'> no estoque</span></strong><div class='linha'><button class='btn claro mini' data-janela='d-movimento' data-dados='{_dados({'id': p['id'], 'nome': p['nome'], 'custo': _valor(p['custo'])})}'>Chegou ou saiu</button>"
        f"<button class='btn claro mini' data-janela='d-peca' data-dados='{_dados(dict(p, custo=_valor(p['custo'])))}'>Editar</button></div></div>" for p in pecas)
    maquinas = {a["id"]: a["nome"] or a["modelo"] for a in programa["ativos"]}
    valor = sum(max(0, p["quantidade"]) * p["custo"] for p in pecas)
    corpo = "".join(
        f"<tr data-situacao='{m['tipo']}'><td class='fixo'>{_data_br(m['data'])}</td><td><span class='etiqueta'>{estoque.TIPOS[m['tipo']]}</span></td><td><b>{_e(todas.get(m['peca'], '') or m['descricao'])}</b>{_pequeno(m['descricao'] if m['peca'] else '')}</td>"
        f"<td class='qtd'>{format(m['quantidade'], '+d') if m['quantidade'] else ''}</td><td class='fixo'>{estoque.reais(m['custo']) if m['custo'] else ''}</td><td>{_e(maquinas.get(m['maquina'], 'Máquina removida') if m['maquina'] else '')}{_pequeno('Chamado ' + str(m['chamado']) if m['chamado'] else '')}</td><td>{_e(m['quem'])}</td></tr>"
        for m in movimentos[:300])
    tipos = [t for t in estoque.TIPOS if any(m["tipo"] == t for m in movimentos[:300])]
    chips = "<button class='chip' data-situacao='' aria-pressed='true'>Todos</button>" + "".join(f"<button class='chip' data-situacao='{t}' aria-pressed='false'>{estoque.TIPOS[t]}</button>" for t in tipos)
    historico = "<h2>Movimentos</h2>" + _tabela("movimento", ["Data", "Tipo", "Peça ou serviço", "Quantidade", "Custo", "Máquina", "Quem"], corpo, chips) if movimentos else ""
    return (_topo(titulo, texto) + aviso + botoes + f"<section class='modelos'><div class='cabeca'><h2>Na prateleira</h2><p>{_quantos(len(pecas), 'tipo de peça', 'tipos de peça')}{', ' + estoque.reais(valor) + ' em estoque' if valor else ''}</p></div><div role='list'>{linhas}</div></section>"
            + historico + _janelas(programa))


def _valor(numero):
    return f"{numero:.2f}".replace(".", ",") if numero else ""


def _janelas(programa):
    hoje = date.today().isoformat()
    return f"""<dialog id='d-peca'><h2 data-titulo='Adicionar peça|Editar peça'>Adicionar peça</h2><form data-conta='peca'><input type='hidden' name='id'>
<label>Nome<input class='campo' name='nome' required minlength='2' maxlength='120' placeholder='Ex.: SSD 480 GB'></label>
<div class='campos'><label data-so='novo'>Quantidade na prateleira<input class='campo' type='number' name='quantidade' min='0' max='99999' value='0'></label>
<label>Avisar quando chegar a<input class='campo' type='number' name='minimo' min='0' max='99999' value='0'></label><label>Custo de cada, em reais<input class='campo' name='custo' inputmode='decimal' maxlength='20' placeholder='Ex.: 210,50'></label></div>
<p class='recado' role='alert'></p><div class='botoes'><button type='button' class='btn claro' data-so='antigo' data-excluir='peca-arquivar'>Tirar da lista</button><button type='button' class='btn claro' data-fechar>Cancelar</button><button class='btn'>Salvar</button></div></form></dialog>
<dialog id='d-movimento'><h2 data-texto='nome'></h2><form data-conta='movimento'><input type='hidden' name='id'>
<fieldset class='tipos-mov'><label class='nota'><input type='radio' name='tipo' value='entrada' checked>Chegou</label><label class='nota'><input type='radio' name='tipo' value='saida'>Usei</label><label class='nota'><input type='radio' name='tipo' value='acerto'>Acertar a contagem</label></fieldset>
<div class='campos'><label><span id='m-quantas'>Quantas chegaram</span><input class='campo' type='number' name='quantidade' min='0' max='99999' required></label><label>Data<input class='campo' type='date' name='data' max='{hoje}' value='{hoje}' required></label>
<label data-mov='entrada'>Custo de cada, em reais<input class='campo' name='custo' inputmode='decimal' maxlength='20'></label><label data-mov='saida' hidden>Em qual máquina<select class='campo' name='maquina'><option value=''>Nenhuma</option>{_opcoes(_maquinas(programa), '')}</select></label></div>
<label>Observação<input class='campo' name='descricao' maxlength='200' placeholder='Ex.: nota fiscal 1234'></label>
<p class='recado' role='alert'></p><div class='botoes'><button type='button' class='btn claro' data-fechar>Cancelar</button><button class='btn'>Registrar</button></div></form></dialog>"""


def janela_manutencao(programa):
    """Aberta pela lista de ativos: o que já foi gasto na máquina e o registro de um serviço."""
    hoje = date.today().isoformat()
    try:
        pecas = {p["id"]: f"{p['nome']} ({p['quantidade']} no estoque)" for p in estoque.pecas() if p["quantidade"] > 0}
    except (OSError, RuntimeError):
        pecas = {}
    peca = (f"<label>Peça do estoque<select class='campo' name='peca'><option value=''>Nenhuma</option>{_opcoes(pecas, '')}</select></label><label>Quantidade<input class='campo' type='number' name='quantidade' min='1' max='99999' value='1'></label>" if pecas else "")
    return f"""<dialog id='d-manutencao'><h2 data-texto='nome'></h2><p id='mn-total'></p><form data-conta='servico'><input type='hidden' name='id'>
<label>O que foi feito<input class='campo' name='descricao' maxlength='200' placeholder='Ex.: troca da fonte na assistência'></label>
<div class='campos'><label>Data<input class='campo' type='date' name='data' max='{hoje}' value='{hoje}' required></label><label>Valor do serviço, em reais<input class='campo' name='custo' inputmode='decimal' maxlength='20' placeholder='Ex.: 380,00'></label>{peca}</div>
<p class='recado' role='alert'></p><div class='botoes'><button type='button' class='btn claro' data-fechar>Fechar</button><button class='btn'>Registrar</button></div></form><ul class='lista' id='mn-lista'></ul></dialog>"""


# ---------- Licenças ----------

def _muro(l):
    """Uma peça por licença: cheia em uso, vazia livre, vermelha a que falta comprar."""
    usadas, compradas = l["usadas"], l["quantidade"]
    total = max(usadas, compradas)
    if total > 100:  # muitas: cada peça vale 1%
        cheias = round(100 * min(usadas, compradas) / total)
        falta = 100 - round(100 * compradas / total)
        partes = (cheias, 100 - cheias - falta, falta)
    else:
        partes = (min(usadas, compradas), max(0, compradas - usadas), max(0, usadas - compradas))
    pecas = "".join(f"<i class='{classe}'></i>" * n for classe, n in zip(("", "vaga", "excesso"), partes))
    return f"<div class='muro' role='img' aria-label='{usadas} em uso de {compradas}'>{pecas}</div>"


def pagina_licencas(programa):
    titulo, texto = "Licenças", "O que foi comprado, quanto está em uso e quando vence. O uso vem dos programas instalados nos computadores."
    if not programa["conta"]:
        return entrar(programa, titulo, texto)
    try:
        lista = licencas.ler_todas(programa["ativos"])
    except (OSError, RuntimeError) as erro:
        return _erro(titulo, texto, str(erro))
    botoes = f"<div class='linha'><button class='btn' data-janela='d-licenca'>{icone('mais')}Adicionar licença</button></div>"
    if not lista:
        return _topo(titulo, texto) + botoes + "<p>Nenhuma licença ainda. Cadastre as que vencem primeiro, como o antivírus e o pacote de escritório.</p>" + _janela_licenca()

    def uma(l):
        avisos = "<div class='linha'>" + "".join(f"<span class='etiqueta {'s-desatualizado' if tipo == 'vence' else 's-problema'}'>{_e(t[:1].upper() + t[1:])}</span>" for tipo, t in l["avisos"]) + "</div>" if l["avisos"] else ""
        vence = "" if any(t in ("vence", "venceu") for t, _ in l["avisos"]) else f"vence em {_data_br(l['vence'])}" if l["vence"] else "sem vencimento"
        custo = f"{estoque.reais(l['custo'])} {licencas.CICLOS[l['ciclo']]}" if l["custo"] else ""
        resumo_dela = ", ".join(x for x in (l["fornecedor"], custo, vence) if x)
        quem = f"<button class='btn claro mini' data-usa='{_dados(l['onde'])}' data-nome='{_e(l['nome'])}'>Quem usa</button>" if l["onde"] else ""
        editar = {k: l[k] for k in ("id", "nome", "fornecedor", "busca", "quantidade", "em_uso", "vence", "ciclo", "obs")}
        return (f"<section class='licenca'><div><h3>{_e(l['nome'])}</h3><small>{_e(resumo_dela[:1].upper() + resumo_dela[1:])}</small>{avisos}</div>"
                f"<div>{_muro(l)}<p>{l['usadas']} em uso de {l['quantidade']}{'' if l['busca'] else ', contado à mão'}{'. ' + _e(l['obs']) if l['obs'] else ''}</p></div>"
                f"<div class='linha'>{quem}<button class='btn claro mini' data-janela='d-licenca' data-dados='{_dados(dict(editar, custo=_valor(l['custo'])))}'>Editar</button></div></section>")
    ano = licencas.por_ano(lista)
    resumo = f"<p>{_quantos(len(lista), 'licença cadastrada', 'licenças cadastradas')}{', ' + estoque.reais(ano) + ' por ano em assinaturas' if ano else ''}.</p>"
    return _topo(titulo, texto) + botoes + resumo + f"<div class='licencas'>{''.join(map(uma, lista))}</div>" + _janela_licenca()


def _janela_licenca():
    return f"""<dialog id='d-licenca'><h2 data-titulo='Adicionar licença|Editar licença'>Adicionar licença</h2><form data-conta='licenca'><input type='hidden' name='id'>
<div class='campos'><label>Programa<input class='campo' name='nome' required minlength='2' maxlength='120' placeholder='Ex.: Microsoft 365 Business'></label><label>Fornecedor<input class='campo' name='fornecedor' maxlength='120'></label>
<label>Quantas foram compradas<input class='campo' type='number' name='quantidade' min='1' max='99999' value='1' required></label><label>Vence em<input class='campo' type='date' name='vence'></label>
<label>Custo total, em reais<input class='campo' name='custo' inputmode='decimal' maxlength='20' placeholder='Ex.: 1.250,00'></label><label>Cobrança<select class='campo' name='ciclo'>{_opcoes(licencas.CICLOS, 'ano')}</select></label>
<label>Contar quem tem instalado<input class='campo' name='busca' maxlength='120' placeholder='Ex.: Microsoft 365'><small>Parte do nome, como aparece em Programas da equipe</small></label><label>Ou em uso, contado à mão<input class='campo' type='number' name='em_uso' min='0' max='99999' value='0'><small>Vale quando o campo ao lado está vazio</small></label></div>
<label>Observação<input class='campo' name='obs' maxlength='300' placeholder='Não escreva a chave aqui: a equipe toda lê esta pasta'></label>
<p class='recado' role='alert'></p><div class='botoes'><button type='button' class='btn claro' data-so='antigo' data-excluir='licenca-excluir'>Excluir</button><button type='button' class='btn claro' data-fechar>Cancelar</button><button class='btn'>Salvar</button></div></form></dialog>"""


def avisos(programa):
    """(peças acabando, licenças que pedem atenção) para o número no menu."""
    if not programa["conta"]:
        return 0, 0
    try:
        return sum(map(estoque.acabando, estoque.pecas())), sum(bool(l["avisos"]) for l in licencas.ler_todas(programa["ativos"]))
    except (OSError, RuntimeError):
        return 0, 0
