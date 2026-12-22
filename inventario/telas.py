"""Telas que só existem com o programa aberto: abertura, instalação, Ativos e Ajustes."""

import json

from . import __version__
from .ativos import contagem, dias_sem_contato, DIAS_SEM_CONTATO
from .chamados import PADRAO
from .config import CORES, MODOS
from .instalar import INICIOS
from .maquina import TIPOS
from .relatorio import _e, _numero, _tabela, _topo, moldura
from .visual import SCRIPT_ABERTURA, SCRIPT_INSTALAR, SCRIPT_PROGRAMA, icone


def _opcoes(opcoes, atual):
    return "".join(f"<option value='{_e(v)}'{' selected' if v == atual else ''}>{_e(t)}</option>" for v, t in opcoes.items())


def abertura(config):
    corpo = """<div class="palco"><section class="cartao"><div class="montagem" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
<h1>Montando o inventário</h1><p id="situacao" role="status">Lendo os dados desta máquina. Leva só alguns segundos.</p>
<ul class="etapas" id="etapas"></ul></section></div>"""
    return moldura("Inventário de Máquinas", "", corpo, [SCRIPT_PROGRAMA, SCRIPT_ABERTURA], config)


def instalacao(config, ja_instalado, equipe):
    titulo = "Atualizar a instalação" if ja_instalado else "Instalar no computador"
    nota = f"<p>Pasta da equipe: <b>{_e(equipe)}</b></p>" if equipe else ""
    corpo = f"""<div class="palco"><section class="cartao"><div class="montagem" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
<h1>{titulo}</h1><p>O Inventário de Máquinas {__version__} fica no Menu Iniciar. Não precisa de administrador, e dá para remover
em Configurações &gt; Aplicativos.</p>{nota}
<label class="marcar"><input type="checkbox" id="area" checked> Criar atalho na Área de Trabalho</label>
<label for="inicio" style="font-weight:700">Quando o Windows ligar</label>
<select class="campo" id="inicio" style="margin:6px 0 4px">{_opcoes(INICIOS, 'fundo' if equipe else 'nao')}</select>
<p class="recado" id="situacao" role="status"></p>
<div class="botoes"><button class="btn claro" id="so-abrir">Só abrir, sem instalar</button><button class="btn" id="instalar">Instalar</button></div></section></div>"""
    return moldura("Instalar o Inventário de Máquinas", "", corpo, [SCRIPT_PROGRAMA, SCRIPT_INSTALAR], config)


# ---------- Ativos ----------

CORES_TIPO = {"Desktop": "c-verm", "Notebook": "c-lar", "Tablet": "c-verd", "Celular": "c-ama"}


def _linha_ativo(a):
    dados = _e(json.dumps(a, ensure_ascii=False))
    situacao = "Baixado" if a["baixado"] else a["tipo"]
    dias = dias_sem_contato(a)
    quando = _e("/".join(reversed(a["atualizado"][:10].split("-"))))
    if dias > DIAS_SEM_CONTATO and not a["baixado"]:
        quando += f"<small class='velho'>sem contato há {dias} dias</small>"
    dono = _e(a["responsavel"]) + (f"<small>{_e(a['setor'])}</small>" if a["setor"] else "")
    quantidade = f" <small>{a['quantidade']} unidades</small>" if a["quantidade"] > 1 else ""
    return (f"<tr data-situacao='{_e(situacao)}'><td><b>{_e(a['nome'] or '-')}</b></td><td><span class='etiqueta'>{_e(situacao)}</span></td>"
            f"<td>{_e(a['fabricante'])} {_e(a['modelo'])}{quantidade}</td><td>{_e(a['serie'] or '-')}</td><td>{dono}</td>"
            f"<td>{_e(a['patrimonio'])}</td><td class='fixo'>{quando}</td>"
            f"<td><button class='btn claro mini' data-ativo='{dados}'>Editar</button></td></tr>")


def ativos(programa, inv):
    if programa["erro_ativos"]:
        return _topo("Ativos", "Computadores, tablets e celulares, contados por modelo.") + (
            f"<div class='aviso duvida'>{icone('alerta')}<span>{_e(programa['erro_ativos'])}. "
            "Confira a rede ou troque a pasta em Ajustes.</span></div>")
    lista, total = programa["ativos"], contagem(programa["ativos"])
    partes = [_topo("Ativos", f"{total['total']} {'ativo' if total['total'] == 1 else 'ativos'} em uso, "
                              f"de {len(total['modelos'])} {'modelo' if len(total['modelos']) == 1 else 'modelos'}.")]
    if not programa["config"]["pasta_equipe"]:
        partes.append(f"<div class='aviso duvida'>{icone('alerta')}<span>Por enquanto só entram este computador e o que você cadastrar. "
                      "Para contar os outros computadores sozinho, escolha uma pasta da equipe em Ajustes.</span></div>")
    partes.append("<section class='numeros'>" + "".join(
        _numero(CORES_TIPO.get(t, "c-ama"), "ativos", total["tipos"].get(t, 0), t) for t in TIPOS
        if t in CORES_TIPO or total["tipos"].get(t)) + "</section>")
    partes.append(f"""<div class='linha'><button class='btn' id='novo-ativo'>{icone('mais')}Adicionar ativo</button>
<button class='btn claro' id='importar'>Importar planilha</button><input type='file' id='arquivo' accept='.xlsx,.csv' hidden>
<a class='btn claro' href='ativos.xlsx' download='inventario-de-ativos.xlsx'>{icone('baixar')}Baixar relatório em Excel</a>
<a class='btn claro' href='painel.html' target='_blank'>{icone('painel')}Painel das máquinas</a>
<span class='recado' id='r-ativos' role='status' style='margin:0 !important'></span></div>""")
    conhecidas = {a["serie"].lower() for a in lista if a["serie"]}
    cabos = [p for p in inv["drivers"].get("portateis", []) if not p["serie"] or p["serie"].lower() not in conhecidas]
    if cabos:
        partes.append("<section class='cartao'><h3>Ligados por USB agora</h3><div class='linha'>" + "".join(
            f"<button class='btn claro mini' data-ativo='{_e(json.dumps(_do_cabo(p), ensure_ascii=False))}'>Adicionar {_e(p['modelo'])}</button>"
            for p in cabos) + "</div></section>")
    modelos = "".join(f"<tr><td><span class='etiqueta'>{_e(m['tipo'])}</span></td><td>{_e(m['fabricante'])}</td><td>{_e(m['modelo'])}</td>"
                      f"<td class='qtd'>{m['quantidade']}</td></tr>" for m in total["modelos"])
    partes.append("<h2>Por modelo</h2><div class='cartao tabela'><table><thead><tr><th>Tipo</th><th>Fabricante</th><th>Modelo</th>"
                  f"<th class='qtd'>Quantidade</th></tr></thead><tbody>{modelos}</tbody></table></div>")
    baixados = sum(a["quantidade"] for a in lista if a["baixado"])
    chips = "<button class='chip' data-situacao='' aria-pressed='true'>Todos</button>" + "".join(
        f"<button class='chip' data-situacao='{_e(t)}' aria-pressed='false'>{_e(t)} ({n})</button>"
        for t, n in [*total["tipos"].items(), *([("Baixado", baixados)] if baixados else [])])
    partes.append("<h2>Todos os ativos</h2>" + _tabela(
        "ativo", ["Nome", "Tipo", "Modelo", "Nº de série", "Responsável", "Patrimônio", "Atualizado", ""],
        "".join(_linha_ativo(a) for a in lista), chips))

    def campo(nome, rotulo, extra=""):
        return f"<label>{rotulo}<input class='campo' id='a-{nome}' maxlength='120' {extra}></label>"
    partes.append(f"""<dialog id='d-ativo'><h2 id='ativo-titulo'>Ativo</h2><form id='form-ativo'><div class='campos'>
<label>Tipo<select class='campo' id='a-tipo'>{_opcoes({t: t for t in TIPOS}, '')}</select></label>
{campo('fabricante', 'Fabricante', "placeholder='Ex.: Samsung'")}{campo('modelo', 'Modelo', "required placeholder='Ex.: Galaxy A15'")}
{campo('serie', 'Nº de série ou IMEI')}{campo('nome', 'Nome do aparelho')}{campo('responsavel', 'Responsável')}{campo('setor', 'Setor')}
{campo('patrimonio', 'Patrimônio')}{campo('quantidade', 'Quantidade', "type='number' min='1' max='100000'")}</div>
<p id='ativo-nota'></p><p class='recado' id='r-ativo' role='alert'></p>
<div class='botoes'><button type='button' class='btn claro' id='baixa'>Dar baixa</button>
<button type='button' class='btn claro' data-fechar>Cancelar</button><button class='btn'>Salvar</button></div></form></dialog>""")
    return "".join(partes)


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
    distribuir = "<button class='btn claro' id='distribuir'>Preparar para os outros computadores</button>" if equipe and programa["no_exe"] and not programa["loja"] else ""
    if programa["loja"]:
        inicio = """<p>Na lista que abre, ligue <b>Inventário de Máquinas</b>. Ele fica ao lado do relógio e mantém os dados desta máquina em dia na lista de ativos, sem abrir janela.</p>
<select id='inicio' hidden></select><a class='btn claro' style='margin:0' href='ms-settings:startupapps'>Abrir aplicativos de inicialização</a>"""
        origem = "instalado pela Microsoft Store, que cuida das atualizações"
    else:
        aviso = "" if programa["instalado"] else "<p>Instale o programa para usar esta opção.</p>"
        inicio = f"""{aviso}<p>Ao lado do relógio, ele mantém os dados desta máquina em dia na lista de ativos, sem abrir janela.</p>
<select class='campo' id='inicio' aria-label='Iniciar com o Windows'{'' if programa['instalado'] else ' disabled'}>{_opcoes(INICIOS, programa['inicio'])}</select>"""
        origem = "instalado neste computador" if programa["instalado"] else "aberto sem instalar"

    def marcado(chave):
        return " checked" if config[chave] == "sim" else ""
    inicio += f"""<label class='marcar' style='margin:16px 0 0'><input type='checkbox' id='relogio'{marcado('relogio')}> Continuar ao lado do relógio quando eu fechar a janela</label>"""
    if not programa["loja"]:
        inicio += f"""<label class='marcar' style='margin:12px 0 0'><input type='checkbox' id='atualizar-sozinho'{marcado('atualizar_sozinho')}{'' if programa['instalado'] else ' disabled'}>
Atualizar sozinho quando a janela estiver fechada</label>"""
    return _topo("Ajustes", "Valem para este usuário do Windows.") + f"""<div class='ajustes'>
<section class='cartao larga'><h3>Cor do programa</h3><div class='cores'>{cores}</div>
<div class='linha' style='margin-top:18px'><label for='modo' style='font-weight:700'>Modo</label>
<select class='campo' id='modo' style='flex:0 1 260px'>{_opcoes(MODOS, config['modo'])}</select></div><p class='recado' id='r-aparencia' role='status'></p></section>
<section class='cartao larga'><h3>Pasta da equipe</h3>
<p>Escolha uma pasta que todos os computadores acessem, na rede ou no OneDrive. Cada computador com o programa grava o seu modelo ali,
e a aba Ativos soma todos. Deixe vazio para usar só este computador.</p>
<div class='linha'><input class='campo' id='pasta' value='{_e(equipe)}' placeholder='Ex.: \\\\servidor\\inventario' aria-label='Pasta da equipe'>
<button class='btn' id='salvar-pasta'>Usar esta pasta</button>{distribuir}</div><p class='recado' id='r-pasta' role='status'></p></section>
<section class='cartao larga'><h3>Sistema de chamados</h3>
<p>Envia as máquinas da aba Ativos para o <a href='https://github.com/harryson012/sistema-de-chamados' target='_blank' rel='noopener' style='color:inherit'>Sistema de Chamados</a>,
com os problemas de cada uma. Lá, um clique abre o chamado já preenchido. Se ele está neste computador, a lista chega sozinha.
Este botão envia na hora.</p>
<div class='linha'><input class='campo' id='chamados' value='{_e(config['chamados'] or PADRAO)}' aria-label='Endereço do sistema de chamados'>
<button class='btn' id='enviar-chamados'>Enviar máquinas</button></div>
<label class='marcar' style='margin:14px 0 0'><input type='checkbox' id='chamados-auto'{' checked' if config['chamados_auto'] or not config['chamados'] else ''}> Continuar enviando sozinho sempre que o inventário rodar</label>
<p class='recado' id='r-chamados' role='status'></p></section>
<section class='cartao'><h3>Iniciar e atualizar</h3>{inicio}<p class='recado' id='r-inicio' role='status'></p></section>
<section class='cartao'><h3>Sobre</h3><p>Versão {__version__}, {origem}.
Para remover, use Configurações &gt; Aplicativos.
<a href='https://github.com/harryson012/inventario-de-maquinas/blob/main/PRIVACIDADE.md' target='_blank' rel='noopener' style='color:inherit'>Política de privacidade</a>.</p><button class='btn claro' id='abrir-relatorios' style='margin:0'>Abrir a pasta dos relatórios</button>
<p class='recado' id='r-sobre' role='status'></p></section></div>"""
