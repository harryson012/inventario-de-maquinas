"""Telas que só existem com o programa aberto: abertura, instalação, Ativos, Pedir ajuda e Ajustes."""

import json
from datetime import datetime

from . import __version__, pedidos
from .ativos import AVISO_GARANTIA, DIAS_SEM_CONTATO, contagem, dias_sem_contato, fim_da_garantia
from .chamados import PADRAO
from .config import CORES, MODOS
from .instalar import INICIOS
from .maquina import TIPOS
from .relatorio import _chip, _data_br, _e, _quantos, _tabela, _tela, _titulo, moldura, pontos
from .visual import SCRIPT_ABERTURA, SCRIPT_INSTALAR, SCRIPT_PROGRAMA


def _opcoes(opcoes, atual):
    return "".join(f"<option value='{_e(v)}'{' selected' if v == atual else ''}>{_e(t)}</option>" for v, t in opcoes.items())


def abertura(config):
    corpo = """<main class="passo"><div><h1>Montando o inventário</h1><p id="situacao" role="status">Lendo os dados desta máquina. Leva só alguns segundos.</p></div>
<div class="andando" aria-hidden="true"><i></i></div><ul class="etapas" id="etapas"></ul></main>"""
    return moldura("Inventário de Máquinas", "", corpo, [SCRIPT_PROGRAMA, SCRIPT_ABERTURA], config, instalar=True)


def instalacao(config, ja_instalado, equipe):
    nota = f"<p>Pasta da equipe: <b>{_e(equipe)}</b></p>" if equipe else ""
    corpo = f"""<main class="passo"><div><h1>{'Atualizar a instalação' if ja_instalado else 'Instalar no computador'}</h1>
<p>O Inventário de Máquinas {__version__} fica no Menu Iniciar. Não precisa de administrador, e dá para remover em Configurações &gt; Aplicativos.</p></div>{nota}
<label class="marcar"><input type="checkbox" id="area" checked> Criar atalho na Área de Trabalho</label>
<div><label for="inicio"><b>Quando o Windows ligar</b></label>
<select class="campo" id="inicio" style="margin-top:6px">{_opcoes(INICIOS, 'fundo' if equipe else 'nao')}</select></div>
<p class="recado" id="situacao" role="status"></p>
<div class="botoes"><button class="btn acao grande" id="instalar">Instalar</button><button class="btn grande" id="so-abrir">Só abrir, sem instalar</button></div></main>"""
    return moldura("Instalar o Inventário de Máquinas", "", corpo, [SCRIPT_PROGRAMA, SCRIPT_INSTALAR], config, instalar=True)


# ---------- Pedir ajuda ----------

def _quando(iso):
    try:
        data = datetime.fromisoformat(iso)
    except (TypeError, ValueError):
        return ""
    dias = (datetime.now().date() - data.date()).days
    return ({0: "hoje", 1: "ontem"}.get(dias) or f"{data:%d/%m/%Y}") + f" às {data:%H:%M}"


def lista_pedidos(lista):
    if not lista:
        return "<h2>Seus pedidos</h2><p>Nenhum ainda. Depois de enviar, a resposta da equipe aparece aqui.</p>"
    andando = sum((p.get("resposta") or {}).get("situacao") != pedidos.RESOLVIDO for p in lista)
    itens = ""
    for p in lista:
        r = p.get("resposta") or {}
        numero = f"Chamado {r['chamado']}, " if r.get("chamado") else ""
        situacao, classe, solucao, quando = "Enviado, esperando a equipe receber", "suave", "", f"enviado {_quando(p.get('enviado'))}"
        if r.get("situacao") == pedidos.ABERTO:
            situacao, classe = "A equipe recebeu", ""
        elif r.get("situacao") == pedidos.ATENDENDO:
            situacao, classe = f"{r['tecnico'] or 'A equipe'} está atendendo", "destaque"
        elif r.get("situacao") == pedidos.RESOLVIDO:
            situacao, classe, solucao = "Resolvido", "", f"<span>{_e(r['solucao'])}</span>"
            quando = _quando(r["atualizado"]) + (f", por {r['tecnico']}" if r["tecnico"] else "")
        resumo = " ".join(str(p["descricao"]).split())
        resumo = resumo if len(resumo) <= 90 else resumo[:90].rsplit(" ", 1)[0] + "..."
        texto = f"{numero}{quando}"
        itens += f"<div class='pedido'><b class='{classe}'>{_e(situacao)}</b><h3>{_e(resumo)}</h3>{solucao}<span class='suave'>{_e(texto[:1].upper() + texto[1:])}</span></div>"
    return f"<h2>Seus pedidos</h2><p>{_quantos(andando, 'em andamento', 'em andamento') if andando else 'Todos resolvidos'}</p>{itens}"


def ajuda(programa, inv):
    este = programa["este"] or {}
    nome, setor = pedidos.quem(este.get("responsavel"), este.get("setor"))
    equipe = programa["config"]["pasta_equipe"]
    achados = "; ".join(p["titulo"] for p in pontos(inv, programa)) or "Nenhum encontrado"
    aviso = "" if equipe else ("<p class='nota'>Sem a pasta da equipe, o pedido só chega ao Sistema de Chamados deste computador. "
                               "<button class='link' data-vista='ajustes'>Escolher a pasta em Ajustes</button></p>")
    m = inv["maquina"]
    principal = f"""{aviso}<section class='foco'><div class='titulo'><h1>O que está acontecendo?</h1><p>O pedido chega para a equipe de TI como um chamado. A resposta aparece nesta tela.</p></div>
<form id='form-ajuda'><label><span hidden>Descrição</span><textarea class='campo' id='p-descricao' required minlength='3' maxlength='5000' aria-label='O que está acontecendo?' placeholder='Ex.: a impressora da recepção não imprime desde hoje cedo'></textarea></label>
<div class='botoes' style='align-items:center'><button type='button' class='btn' id='escolher-print'>Anexar um print</button><button type='button' class='link' id='tirar-print' hidden>Tirar o print</button>
<span class='suave'>Ou aperte Ctrl+V para colar</span><input type='file' id='p-print' accept='image/png,image/jpeg' hidden></div><img id='ver-print' alt='Print que vai junto com o pedido' hidden>
<div class='par'><label>Seu nome<input class='campo' id='p-nome' required maxlength='120' value='{_e(nome)}'></label><label>Setor<input class='campo' id='p-setor' maxlength='120' value='{_e(setor)}'></label></div>
<label class='marcar'><input type='checkbox' id='p-urgente'><span><b>Não consigo trabalhar por causa disso</b><span class='suave'>Marca o chamado como prioridade alta</span></span></label>
<button class='btn acao grande' id='enviar-pedido'>Enviar pedido</button><p class='recado' id='r-ajuda' role='status'></p></form></section>
<section class='saude'><h2>Vai junto com o pedido</h2><div><span>Este computador</span><span>{_e(inv['sistema']['maquina'])}, {_e(m['fabricante'])} {_e(m['modelo'])}</span></div>
<div><span>Problemas dele</span><span>{_e(achados)}</span></div></section>"""
    return _tela(principal, f"<div id='pedidos'>{lista_pedidos(programa['pedidos'])}</div>")


# ---------- Ativos ----------

def _garantia(a, dados):
    fim = fim_da_garantia(a)
    if a["baixado"]:
        return "-"
    if not fim:
        comprado = f"Comprado em {_data_br(a['compra'])}<small>" if a["compra"] else ""
        return f"{comprado}<button class='link' data-ativo='{dados}'>{'Informar o prazo' if comprado else 'Informar a compra'}</button>{'</small>' if comprado else ''}"
    data, faltam = fim
    if faltam < 0:
        return f"<span class='suave'>Venceu em {data:%d/%m/%Y}</span>"
    return f"<b class='alta'>Vence em {_quantos(faltam, 'dia', 'dias')}</b>" if faltam <= AVISO_GARANTIA else f"Até {data:%d/%m/%Y}"


def _linha_ativo(a, este):
    dados = _e(json.dumps(a, ensure_ascii=False))
    situacao = "Baixado" if a["baixado"] else a["tipo"]
    dias = dias_sem_contato(a)
    detalhe = situacao + (", este computador" if a["id"] == este else "") + (f", {_quantos(a['quantidade'], 'unidade', 'unidades')}" if a["quantidade"] > 1 else "")
    detalhe += f", patrimônio {a['patrimonio']}" if a["patrimonio"] else ""
    sumido = f"<small class='velho'>Sem contato há {dias} dias</small>" if dias > DIAS_SEM_CONTATO and not a["baixado"] else ""
    modelo = f"{a['fabricante']} {a['modelo']}".strip()
    return (f"<tr data-situacao='{_e(situacao)}'><td><b>{_e(a['nome'] or modelo)}</b><small>{_e(detalhe)}</small>{sumido}</td>"
            f"<td>{_e(modelo)}<small>{_e(a['serie'] or 'Sem nº de série')}</small></td><td>{_e(a['responsavel'] or '-')}<small>{_e(a['setor'])}</small></td>"
            f"<td>{_garantia(a, dados)}</td><td class='fixo fim'><button class='link' data-entrega='{dados}'>Entregas</button> &nbsp; <button class='link' data-ativo='{dados}'>Editar</button></td></tr>")


def ativos(programa, inv):
    if programa["erro_ativos"]:
        return _tela(_titulo("Ativos", "Computadores, tablets e celulares, contados por modelo.")
                     + f"<p class='nota erro'>{_e(programa['erro_ativos'])}. Confira a rede ou troque a pasta em Ajustes.</p>") + _janela_ativo() + _janela_entrega()
    lista, total = programa["ativos"], contagem(programa["ativos"])
    equipe = programa["config"]["pasta_equipe"]
    acoes = """<button class='btn' id='importar'>Importar planilha</button><input type='file' id='arquivo' accept='.xlsx,.csv' hidden>
<a class='btn' href='ativos.xlsx' download='inventario-de-ativos.xlsx'>Baixar em Excel</a><button class='btn acao' id='novo-ativo'>Adicionar ativo</button>"""
    partes = [_titulo(_quantos(total["total"], "ativo em uso", "ativos em uso"),
                      "Da pasta da equipe, com os que foram cadastrados à mão" if equipe else "Só este computador e o que foi cadastrado à mão", acoes),
              "<p class='recado' id='r-ativos' role='status' hidden></p>"]
    if not equipe:
        partes.append("<p class='nota'>Para contar os outros computadores sozinho, escolha uma pasta da equipe. <button class='link' data-vista='ajustes'>Abrir Ajustes</button></p>")
    baixados = sum(a["quantidade"] for a in lista if a["baixado"])
    chips = _chip("", f"Todos {total['total'] + baixados}", True) + "".join(
        _chip(t, f"{t} {n}") for t, n in [*total["tipos"].items(), *([("Baixado", baixados)] if baixados else [])])
    este = (programa["este"] or {}).get("id")
    partes.append(_tabela("ativo", ["Ativo", "Modelo e nº de série", "Responsável", "Garantia", ""], "".join(_linha_ativo(a, este) for a in sorted(lista, key=lambda a: a["id"] != este)), chips))

    lado = "<h2>Quantos de cada modelo</h2><div style='padding-top:8px'>" + "".join(
        f"<div class='total'><span>{_e(m['fabricante'])} {_e(m['modelo'])}</span><b>{m['quantidade']}</b></div>" for m in sorted(total["modelos"], key=lambda m: -m["quantidade"])) + "</div>"
    conhecidas = {a["serie"].lower() for a in lista if a["serie"]}
    cabos = [p for p in inv["drivers"].get("portateis", []) if not p["serie"] or p["serie"].lower() not in conhecidas]
    if cabos:
        lado += "<h2>Ligado por USB agora</h2>" + "".join(
            f"<div class='pedido'><h3>{_e(p['modelo'])}</h3><div><button class='btn' data-ativo='{_e(json.dumps(_do_cabo(p), ensure_ascii=False))}'>Adicionar aos ativos</button></div></div>" for p in cabos)
    lado += "<h2>Todos os computadores</h2><p>Disco, memória, drivers e alertas de cada um, numa página só.</p><a class='btn' href='painel.html' target='_blank'>Abrir o painel das máquinas</a>"
    return _tela("".join(partes), lado) + _janela_ativo() + _janela_entrega()


def _janela_entrega():
    return """<dialog id='d-entrega'><h2>Entrega e devolução</h2><p id='e-situacao'></p><form id='form-entrega'>
<div class='campos' id='e-entregar'><label>Quem recebe<input class='campo' id='e-pessoa' maxlength='120'></label><label>Setor<input class='campo' id='e-setor' maxlength='120'></label></div>
<div class='campos'><label>Data<input class='campo' id='e-data' type='date' required></label><label><span id='e-rotulo-obs'>Acessórios e estado</span><input class='campo' id='e-obs' maxlength='500' placeholder='Ex.: carregador e mouse, sem marcas'></label></div>
<p class='recado' id='r-entrega' role='alert'></p><div class='botoes'><button type='button' class='btn' data-fechar>Fechar</button><button type='button' class='btn' id='e-trocar' hidden>Entregar a outra pessoa</button><button class='btn acao' id='e-salvar'>Registrar entrega</button></div></form>
<div id='e-historico'></div></dialog>"""


def _janela_ativo():
    def campo(nome, rotulo, extra=""):
        return f"<label>{rotulo}<input class='campo' id='a-{nome}' maxlength='120' {extra}></label>"
    return f"""<dialog id='d-ativo'><h2 id='ativo-titulo'>Ativo</h2><form id='form-ativo'><div class='campos'>
<label>Tipo<select class='campo' id='a-tipo'>{_opcoes({t: t for t in TIPOS}, '')}</select></label>
{campo('fabricante', 'Fabricante', "placeholder='Ex.: Samsung'")}{campo('modelo', 'Modelo', "required placeholder='Ex.: Galaxy A15'")}
{campo('serie', 'Nº de série ou IMEI')}{campo('nome', 'Nome do aparelho')}{campo('responsavel', 'Responsável')}{campo('setor', 'Setor')}
{campo('patrimonio', 'Patrimônio')}{campo('compra', 'Comprado em', "type='date' min='1990-01-01'")}{campo('garantia_meses', 'Garantia, em meses', "type='number' min='0' max='240' placeholder='Ex.: 12'")}
{campo('quantidade', 'Quantidade', "type='number' min='1' max='100000'")}</div>
<p class='suave' id='ativo-nota'></p><p class='recado' id='r-ativo' role='alert'></p>
<div class='botoes'><button type='button' class='btn' id='baixa'>Dar baixa</button>
<button type='button' class='btn' data-fechar>Cancelar</button><button class='btn acao'>Salvar</button></div></form></dialog>"""


def _do_cabo(portatil):
    modelo = portatil["modelo"]
    nome = modelo.lower()
    return {"tipo": "Tablet" if "ipad" in nome or "tab" in nome.split() else "Celular", "modelo": modelo, "serie": portatil["serie"],
            "fabricante": "Apple" if nome.startswith(("apple", "iphone", "ipad")) else "Samsung" if "galaxy" in nome else ""}


# ---------- Ajustes ----------

def ajustes(programa):
    config = programa["config"]
    cores = "".join(f"<button class='cor' data-cor='{c}' aria-pressed='{str(c == config['cor']).lower()}'><i data-amostra='{c}'></i>{nome}</button>"
                    for c, nome in CORES.items())
    equipe = config["pasta_equipe"]
    distribuir = "<button class='btn' id='distribuir'>Preparar para os outros computadores</button>" if equipe and programa["no_exe"] and not programa["loja"] else ""
    if programa["loja"]:
        inicio = """<p>Na lista que abre, ligue <b>Inventário de Máquinas</b>. Ele fica ao lado do relógio e mantém os dados desta máquina em dia na lista de ativos, sem abrir janela.</p>
<select id='inicio' hidden></select><a class='btn' href='ms-settings:startupapps'>Abrir aplicativos de inicialização</a>"""
        origem = "instalado pela Microsoft Store, que cuida das atualizações"
    else:
        aviso = "" if programa["instalado"] else "<p>Instale o programa para usar esta opção.</p>"
        inicio = f"""{aviso}<p>Ao lado do relógio, ele mantém os dados desta máquina em dia na lista de ativos, sem abrir janela.</p>
<select class='campo' id='inicio' aria-label='Iniciar com o Windows'{'' if programa['instalado'] else ' disabled'}>{_opcoes(INICIOS, programa['inicio'])}</select>"""
        origem = "instalado neste computador" if programa["instalado"] else "aberto sem instalar"

    def marcado(chave):
        return " checked" if config[chave] == "sim" else ""
    inicio += f"""<label class='marcar'><input type='checkbox' id='relogio'{marcado('relogio')}> Continuar ao lado do relógio quando eu fechar a janela</label>"""
    if not programa["loja"]:
        inicio += f"""<label class='marcar'><input type='checkbox' id='atualizar-sozinho'{marcado('atualizar_sozinho')}{'' if programa['instalado'] else ' disabled'}>
Atualizar sozinho quando a janela estiver fechada</label>"""
    return _tela(_titulo("Ajustes") + f"""<div class='ajustes'>
<section><h2>Cor do programa</h2><div><div class='cores'>{cores}</div><div class='em-linha'><label for='modo'>Modo</label>
<select class='campo' id='modo'>{_opcoes(MODOS, config['modo'])}</select></div><p class='recado' id='r-aparencia' role='status'></p></div></section>
<section><h2>Pasta da equipe</h2><div>
<p>Escolha uma pasta que todos os computadores acessem, na rede ou no OneDrive. Cada computador com o programa grava o seu modelo ali, a tela Ativos soma todos,
e os pedidos de ajuda chegam para quem atende. Deixe vazio para usar só este computador.</p>
<input class='campo larga' id='pasta' value='{_e(equipe)}' placeholder='Ex.: \\\\servidor\\inventario' aria-label='Pasta da equipe'>
<div class='botoes'><button class='btn' id='salvar-pasta'>Usar esta pasta</button>{distribuir}</div><p class='recado' id='r-pasta' role='status'></p></div></section>
<section><h2>Sistema de Chamados</h2><div>
<p>Se o <a href='https://github.com/harryson012/sistema-de-chamados' target='_blank' rel='noopener'>Sistema de Chamados</a> está neste computador, as máquinas e os problemas de cada uma chegam sozinhos.
Este botão envia na hora, ou para outro endereço.</p>
<input class='campo larga' id='chamados' value='{_e(config['chamados'] or PADRAO)}' aria-label='Endereço do Sistema de Chamados'>
<div class='botoes'><button class='btn' id='enviar-chamados'>Enviar máquinas</button></div>
<label class='marcar'><input type='checkbox' id='chamados-auto'{' checked' if config['chamados_auto'] or not config['chamados'] else ''}> Continuar enviando sozinho sempre que o inventário rodar</label>
<p class='recado' id='r-chamados' role='status'></p></div></section>
<section><h2>Iniciar e atualizar</h2><div>{inicio}<p class='recado' id='r-inicio' role='status'></p></div></section>
<section><h2>Sobre</h2><div><p>Versão {__version__}, {origem}. Para remover, use Configurações &gt; Aplicativos.
<a href='https://github.com/harryson012/inventario-de-maquinas/blob/main/PRIVACIDADE.md' target='_blank' rel='noopener'>Política de privacidade</a></p>
<button class='btn' id='abrir-relatorios'>Abrir a pasta dos relatórios</button><p class='recado' id='r-sobre' role='status'></p></div></section></div>""")
