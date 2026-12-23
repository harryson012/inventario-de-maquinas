"""A tela Chamados: o técnico vê todos e fecha, edita ou reabre. Quem guarda e muda é o Sistema de Chamados."""

import json

from . import fila
from .relatorio import _e, _quantos, _tabela, _topo
from .visual import icone

SELO = {"alta": "s-problema", "media": "s-desatualizado", "baixa": ""}


def _opcoes(opcoes):
    return "".join(f"<option value='{_e(v)}'>{_e(t)}</option>" for v, t in opcoes.items())


def lista(dados):
    from .telas import _quando
    todos = dados["lista"]
    if not todos:
        return "<p>Nenhum chamado por enquanto.</p>"
    varios = len({c["de"] for c in todos}) > 1

    def linha(c):
        valores = _e(json.dumps(dict({k: c[k] for k in ("id", "de", "titulo", "descricao", "solicitante", "prioridade", "categoria", "solucao")}, nome=f"Chamado {c['id']}: {c['titulo']}"), ensure_ascii=False))

        def botao(janela, nome, cheio=False):
            return f"<button class='btn {'' if cheio else 'claro '}mini' data-janela='{janela}' data-dados='{valores}'>{nome}</button>"
        fechado = c["status"] == "fechado"
        quando = f"fechado {_quando(c['fechado_em'])}" if fechado else f"aberto {_quando(c['aberto_em'])}"
        quem = fila.SITUACOES[c["status"]] + (f"<small>{_e(c['tecnico'])}</small>" if c["tecnico"] else "") + (f"<small>Aguardando: {_e(c['aguardando'])}</small>" if c["aguardando"] and not fechado else "")
        selo = f"<span class='etiqueta {SELO[c['prioridade']]}'>{fila.PRIORIDADES[c['prioridade']]}</span>"
        return (f"<tr data-situacao='{c['status']}'><td><b>{_e(c['titulo'])}</b><small>Chamado {c['id']}{', em ' + _e(c['de']) if varios else ''}, {quando}</small></td><td>{_e(c['solicitante'])}<small>{_e(c['maquina'])}</small></td>"
                f"<td>{selo}</td><td>{quem}</td><td class='fixo'>{botao('d-reabrir', 'Reabrir') if fechado else botao('d-fechar', 'Fechar', True)} {botao('d-chamado', 'Editar')}</td></tr>")
    contagem = {s: sum(c["status"] == s for c in todos) for s in fila.SITUACOES}
    nomes = {"aberto": "Abertos", "em_atendimento": "Em atendimento", "fechado": "Fechados"}
    chips = "<button type='button' class='chip' data-situacao='' aria-pressed='true'>Todos</button>" + "".join(
        f"<button type='button' class='chip' data-situacao='{s}' aria-pressed='false'>{nomes[s]} ({n})</button>" for s, n in contagem.items() if n)
    return _tabela("chamado", ["Chamado", "Quem pediu", "Prioridade", "Situação", ""], "".join(map(linha, todos)), chips)


def pagina(programa):
    dados = programa["fila"]
    abertos = sum(c["status"] != "fechado" for c in dados["lista"])
    topo = _topo("Chamados", f"{_quantos(abertos, 'chamado espera', 'chamados esperam')} solução. O que você muda aqui muda também no Sistema de Chamados." if dados["achou"] else "Os chamados da equipe inteira, vindos do Sistema de Chamados.")
    if dados.get("erro"):
        return topo + f"<div class='aviso duvida'>{icone('alerta')}<span>{_e(dados['erro'][:1].upper() + dados['erro'][1:])}.</span></div>" + _janelas({})
    if not dados["achou"]:
        return topo + (f"<div class='aviso duvida'>{icone('alerta')}<span>O Sistema de Chamados ainda não deixou a lista aqui. Ele precisa da versão 2.3.0 ou mais nova, aberto num computador que usa a mesma pasta da equipe.</span></div>") + _janelas({})
    return topo + f"<div id='fila'>{lista(dados)}</div>" + _janelas({c: c for c in dados["categorias"]})


def _janelas(categorias):
    fim = "<p class='recado' role='alert'></p><div class='botoes'><button type='button' class='btn claro' data-fechar>Cancelar</button><button class='btn'>{}</button></div></form></dialog>"
    chave = "<input type='hidden' name='id'><input type='hidden' name='de'>"
    return f"""<dialog id='d-fechar'><h2>Fechar o chamado</h2><p data-texto='nome'></p><form data-conta='fila-fechar'>{chave}<label>O que foi feito<textarea class='campo' name='solucao' required minlength='3' maxlength='5000' placeholder='Ex.: troquei o cabo e a impressora voltou'></textarea></label>
<p>Quem pediu recebe este texto como resposta.</p>{fim.format('Fechar chamado')}
<dialog id='d-reabrir'><h2>Reabrir o chamado</h2><p data-texto='nome'></p><form data-conta='fila-reabrir'>{chave}<label>Por que ele volta para a fila<textarea class='campo' name='motivo' maxlength='1000'></textarea></label>
{fim.format('Reabrir chamado')}
<dialog id='d-chamado'><h2>Editar o chamado</h2><form data-conta='fila-editar'>{chave}<label>Título<input class='campo' name='titulo' required minlength='3' maxlength='120'></label>
<label>Descrição<textarea class='campo' name='descricao' required minlength='3' maxlength='12000'></textarea></label>
<div class='campos'><label>Quem pediu<input class='campo' name='solicitante' required maxlength='250'></label><label>Prioridade<select class='campo' name='prioridade'>{_opcoes(fila.PRIORIDADES)}</select></label>
<label>Categoria<select class='campo' name='categoria'>{_opcoes(categorias)}</select></label></div><label data-se='solucao'>Solução<textarea class='campo' name='solucao' maxlength='5000'></textarea></label>
{fim.format('Salvar')}"""
