"""Telas que só existem com o programa aberto: abertura, instalação, Ativos, Pedir ajuda e Ajustes."""

import json
from datetime import datetime

from . import __version__, contas, estoque, pedidos, programas, troca
from .ativos import AVISO_GARANTIA, DIAS_SEM_CONTATO, contagem, dias_sem_contato, fim_da_garantia
from .chamados import PADRAO
from .config import CORES, MODOS
from .instalar import INICIOS
from .maquina import TIPOS
from .relatorio import _data_br, _e, _previsoes, _quantos, _tabela, _topo, alertas, garantia_acabando, moldura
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


# ---------- login ----------

def _nova(nome="nova", rotulo="Senha nova"):
    return f"<input class='campo' type='password' name='{nome}' required minlength='{contas.MINIMO_SENHA}' placeholder='{rotulo}' aria-label='{rotulo}' autocomplete='new-password'>"


ATUAL = "<input class='campo' type='password' name='atual' required placeholder='Senha atual' aria-label='Senha atual' autocomplete='current-password'>"


def minha_conta(programa):
    """E-mail e senha. Com o envio configurado, a senha só muda com o código que chega no e-mail."""
    eu = programa["conta"]
    cliente = eu["papel"] == contas.CLIENTE
    setor = f"<input class='campo' name='setor' maxlength='80' value='{_e(eu['setor'])}' placeholder='Setor' aria-label='Setor'>" if cliente else ""
    falta = "" if eu["email"] else "<p><b>Cadastre o seu e-mail.</b> Sem ele, não dá para receber o código se você esquecer a senha.</p>"
    if eu["email"] and programa["envia"]:
        senha = (f"<p>O código para trocar a senha chega em <b>{_e(eu['email'])}</b>.</p><button type='button' class='btn claro' data-acao='conta-codigo' data-mostra='f-codigo'>Enviar código</button>"
                 f"<form class='linha' id='f-codigo' data-conta='conta-redefinir' hidden><input class='campo' name='codigo' required maxlength='30' inputmode='numeric' placeholder='Código do e-mail' aria-label='Código do e-mail' autocomplete='one-time-code'>{_nova()}<button class='btn'>Trocar senha</button></form>")
    else:
        senha = f"<form class='linha' data-conta='conta-senha'>{ATUAL}{_nova()}<button class='btn claro'>Trocar senha</button></form>"
    quem = "" if cliente else f", usuário {_e(eu['usuario'])}, {contas.PAPEIS[eu['papel']].lower()}"
    return f"""<section class='item'><h3>{'Seus dados' if cliente else 'Minha conta'}</h3><p><b>{_e(eu['nome'])}</b>{quem}</p>{falta}
<form class='linha' data-conta='conta-dados'><input class='campo' type='email' name='email' required maxlength='120' value='{_e(eu['email'])}' placeholder='Seu e-mail' aria-label='Seu e-mail' autocomplete='email'>{setor}{ATUAL}<button class='btn claro'>Salvar</button></form><p class='recado' role='status'></p></section>
<section class='item'><h3>Senha</h3>{senha}<p class='recado' role='status'></p></section>"""


def _correio(programa):
    from . import correio, senhas
    c = programa["correio"]
    atual = c or {"servico": "gmail", "de": "", "servidor": "", "porta": 587, "seguranca": "starttls", "usuario": ""}
    try:
        outro = senhas.quem_envia()
    except RuntimeError:
        outro = ""
    if c and c["emprestada"]:
        situacao = f"<p>Os códigos saem de <b>{_e(c['de'])}</b>, o mesmo e-mail configurado no Sistema de Chamados deste computador.</p>"
    elif c:
        situacao = f"<p>Os códigos saem de <b>{_e(c['de'])}</b>, por este computador. Ele precisa ficar ligado, com o Inventário aberto ou ao lado do relógio.</p>"
    elif outro:
        situacao = f"<p>Os códigos já saem pelo computador <b>{_e(outro)}</b>. Só configure aqui se quiser que este também envie.</p>"
    else:
        situacao = "<p><b>Ainda não configurado.</b> Sem isso, ninguém recebe o código para trocar a senha. Configure num computador que fica ligado, de preferência o do Sistema de Chamados.</p>"
    apagar = "<button type='button' class='btn claro' data-acao='correio-apagar'>Parar de enviar por aqui</button>" if c and not c["emprestada"] else ""
    return f"""<section class='item'><h3>E-mail dos códigos</h3>{situacao}
<form data-conta='correio' id='f-correio'><div class='campos'><label>Serviço<select class='campo' name='servico'>{_opcoes({k: v[0] for k, v in correio.SERVICOS.items()}, atual['servico'])}</select></label>
<label>E-mail que envia<input class='campo' type='email' name='de' required maxlength='120' value='{_e(atual['de'])}' autocomplete='off'></label>
<label data-servico='outro'>Servidor<input class='campo' name='servidor' maxlength='250' value='{_e(atual['servidor'])}' placeholder='Ex.: smtp.suaempresa.com.br'></label><label data-servico='outro'>Porta<input class='campo' type='number' name='porta' min='1' max='65535' value='{atual['porta']}'></label>
<label data-servico='outro'>Segurança<select class='campo' name='seguranca'>{_opcoes(correio.SEGURANCAS, atual['seguranca'])}</select></label><label data-servico='outro'>Usuário<input class='campo' name='usuario' maxlength='120' value='{_e(atual['usuario'])}' autocomplete='off'></label>
<label>Senha do e-mail<input class='campo' type='password' name='senha' maxlength='200' autocomplete='new-password' placeholder='{'Vazia mantém a de agora' if c else ''}'></label></div>
<p data-servico='gmail'>No Gmail, use uma <a href='https://myaccount.google.com/apppasswords' target='_blank' rel='noopener'>senha de app</a>, que o Google cria para contas com verificação em duas etapas. A senha normal da conta não funciona.</p>
<p data-servico='microsoft'>O administrador do Microsoft 365 precisa permitir SMTP autenticado nesta caixa. A Microsoft está aposentando esse tipo de envio.</p>
<div class='linha'><button class='btn'>Enviar teste e salvar</button>{apagar}</div></form><p class='recado' role='status'></p></section>"""


def _contas(programa):
    eu = programa["conta"]
    if eu["papel"] != contas.ADMIN:
        return minha_conta(programa)
    linhas = ""
    for c in programa["contas"]:
        papel = "".join(f"<option value='{p}'{' selected' if p == c['papel'] else ''}>{nome}</option>" for p, nome in contas.PAPEIS.items())
        botoes = "" if c["id"] == eu["id"] else (
            f"<div class='linha'><select class='campo' data-papel-de='{c['id']}' aria-label='Papel de {_e(c['nome'])}'>{papel}</select>"
            f"<button type='button' class='btn claro mini' data-mudar='{c['id']}' data-ativa='{'' if c['ativa'] else 'sim'}'>{'Desativar' if c['ativa'] else 'Ativar'}</button>"
            f"<button type='button' class='btn claro mini' data-excluir-conta='{c['id']}' aria-label='Excluir a conta de {_e(c['nome'])}'>Excluir</button>"
            f"<form class='linha' data-conta='conta-trocar'><input type='hidden' name='id' value='{c['id']}'>{_nova(rotulo='Senha provisória')}<button class='btn claro mini'>Definir</button></form></div>")
        contato = c["usuario"] + (f", {c['email']}" if c["email"] and c["email"] != c["usuario"] else "" if c["email"] else ", sem e-mail")
        linhas += f"<li><div><b>{_e(c['nome'])}</b><small>{_e(contato)}</small><small>{contas.PAPEIS[c['papel']]}{', ' + _e(c['setor']) if c['setor'] else ''}{'' if c['ativa'] else ', desativada'}</small></div>{botoes}</li>"
    return minha_conta(programa) + f"""<section class='item'><h3>Contas</h3><p>As contas valem em todos os computadores com a mesma pasta da equipe. O <b>cliente</b> abre chamados e só vê os dele. O <b>técnico</b> vê todos os chamados, fecha, edita e reabre, e cuida das máquinas. O <b>administrador</b> vê tudo e cuida das contas, do e-mail e da pasta.</p>
<ul class='lista contas'>{linhas}</ul><p class='recado' role='status'></p></section>
<section class='item'><h3>Nova conta da equipe</h3><p>O cliente cria a própria conta na tela de entrada.</p><form class='linha' data-conta='conta-nova'><input class='campo' name='nome' required maxlength='80' placeholder='Nome' aria-label='Nome da conta nova'>
<input class='campo' type='email' name='email' required maxlength='120' placeholder='E-mail' aria-label='E-mail da conta nova' autocomplete='off'><input class='campo' name='usuario' required maxlength='40' autocapitalize='none' placeholder='Usuário' aria-label='Usuário da conta nova'>{_nova('senha', 'Senha provisória')}
<select class='campo' name='papel' aria-label='Papel da conta nova'>{_opcoes({contas.TECNICO: 'Técnico', contas.ADMIN: 'Administrador'}, contas.TECNICO)}</select><button class='btn'>Criar conta</button></form><p class='recado' role='status'></p></section>
{_correio(programa)}"""


# ---------- Programas da equipe ----------

def programas_da_equipe(lista, computadores):
    if not lista:
        return "<p>Nenhuma lista ainda. Cada computador com a versão 1.10.0 ou mais nova deixa a sua quando o programa roda nele.</p>"
    proibidos = [p for p in lista if p["proibido"]]
    com, varias = {o["id"] for p in proibidos for o in p["onde"]}, sum(len(p["versoes"]) > 1 for p in lista)
    aviso = f"<div class='aviso' style='margin-bottom:22px'>{icone('alerta')}<span>{_quantos(len(com), 'computador tem', 'computadores têm')} programa que não deveria estar instalado.</span></div>" if com else ""

    def linha(p):
        versoes = ", ".join(p["versoes"][:3]) + (f" e mais {len(p['versoes']) - 3}" if len(p["versoes"]) > 3 else "")
        situacao = "proibido" if p["proibido"] else "varias" if len(p["versoes"]) > 1 else ""
        selo = " <span class='etiqueta s-problema'>Não permitido</span>" if p["proibido"] else ""
        return (f"<tr data-situacao='{situacao}'><td><b>{_e(p['nome'])}</b>{selo}<small>{_e(p['fabricante'])}</small></td><td class='qtd'>{p['computadores']}</td><td>{_e(versoes or '-')}</td>"
                f"<td class='fixo'><button class='btn claro mini' data-quem='{_e(p['chave'])}'>Quem tem</button> <button class='btn claro mini' data-permitir='{_e(p['chave'])}' data-valor='{'sim' if p['proibido'] else ''}'>{'Permitir' if p['proibido'] else 'Não permitir'}</button></td></tr>")
    chips = "<button class='chip' data-situacao='' aria-pressed='true'>Todos</button>" + "".join(
        f"<button class='chip' data-situacao='{s}' aria-pressed='false'>{t} ({n})</button>" for s, t, n in (("proibido", "Não permitidos", len(proibidos)), ("varias", "Mais de uma versão", varias)) if n)
    return f"<p style='margin-top:0'>{_quantos(len(lista), 'programa', 'programas')} em {_quantos(computadores, 'computador', 'computadores')}.</p>{aviso}" + _tabela(
        "programa da equipe", ["Programa", "Computadores", "Versões", ""], "".join(map(linha, lista)), chips)


# ---------- Pedir ajuda ----------

def _quando(iso):
    try:
        data = datetime.fromisoformat(iso)
    except (TypeError, ValueError):
        return ""
    dias = (datetime.now().date() - data.date()).days
    return ({0: "hoje", 1: "ontem"}.get(dias) or f"{data:%d/%m/%Y}") + f" às {data:%H:%M}"


PASSOS = ("Enviado", "Recebido", "Em atendimento", "Resolvido")


def _andamento(situacao):
    """Quatro peças que vão encaixando: onde o pedido está agora."""
    ate = {pedidos.ABERTO: 2, pedidos.ATENDENDO: 3, pedidos.RESOLVIDO: 4}.get(situacao, 1)
    return f"<ol class='andamento' aria-label='Andamento: {PASSOS[ate - 1].lower()}'>" + "".join(f"<li class='{'feito' if n < ate else ''}{' agora' if n == ate - 1 else ''}'>{nome}</li>" for n, nome in enumerate(PASSOS)) + "</ol>"


def lista_pedidos(lista):
    if not lista:
        return "<p>Nenhum ainda. Depois de enviar, a resposta da equipe aparece aqui.</p>"
    itens = ""
    for p in lista:
        r = p.get("resposta") or {}
        numero = f"Chamado {r['chamado']}, " if r.get("chamado") else ""
        situacao, solucao, quando = "Esperando a equipe receber", "", f"enviado {_quando(p.get('enviado'))}"
        if r.get("situacao") == pedidos.ABERTO:
            situacao = "A equipe recebeu"
        elif r.get("situacao") == pedidos.ATENDENDO:
            situacao = f"{r['tecnico'] or 'A equipe'} está atendendo" + (f". Aguardando: {r['aguardando']}" if r.get("aguardando") else "")
        elif r.get("situacao") == pedidos.RESOLVIDO:
            situacao, solucao = "Resolvido", f"<p>{_e(r['solucao'])}</p>"
            quando = _quando(r["atualizado"]) + (f", por {r['tecnico']}" if r["tecnico"] else "")
        resumo = " ".join(str(p["descricao"]).split())
        resumo = resumo if len(resumo) <= 90 else resumo[:90].rsplit(" ", 1)[0] + "..."
        texto = f"{numero}{quando}"
        fim, nota = "", pedidos.avaliado(p)
        if nota:
            fim = f"<small>Você deu nota {nota['nota']}. Obrigado.</small><div class='linha'><button class='btn claro mini' data-avaliar='{_e(p['id'])}' data-resolvido=''>Reabrir</button></div>" if nota.get("resolvido") else "<small>Você disse que não resolveu. A equipe foi avisada.</small>"
        elif r.get("situacao") == pedidos.RESOLVIDO:
            fim = f"<div class='linha'><button class='btn mini' data-avaliar='{_e(p['id'])}' data-resolvido='sim'>Resolveu</button><button class='btn claro mini' data-avaliar='{_e(p['id'])}' data-resolvido=''>Não resolveu, reabrir</button></div>"
        itens += f"<div class='pedido'><b>{_e(resumo)}</b>{_andamento(r.get('situacao'))}<p class='situacao'>{_e(situacao)}</p>{solucao}<small>{_e(texto[:1].upper() + texto[1:])}</small>{fim}</div>"
    return itens


def ajuda(programa, inv):
    este = programa["este"] or {}
    eu = programa["conta"]
    cliente = eu["papel"] == contas.CLIENTE
    nome, setor = (eu["nome"], eu["setor"]) if cliente else pedidos.quem(este.get("responsavel"), este.get("setor"))
    achados = "; ".join([*alertas(inv), *_previsoes(inv), *filter(None, [garantia_acabando(programa["este"])])]) or "nenhum encontrado"
    escolha = "" if cliente else "Escolha a pasta em Ajustes."
    aviso = "" if programa["config"]["pasta_equipe"] else (
        f"<div class='aviso duvida'>{icone('alerta')}<span>Sem a pasta da equipe, o pedido só chega ao Sistema de Chamados deste computador. {escolha}</span></div>")
    m = inv["maquina"]
    topo = _topo(f"Olá, {eu['nome'].split(' ')[0]}", "Abra um chamado, acompanhe a resposta da equipe e reabra o que não ficou resolvido.") if cliente else _topo("Pedir ajuda", "O pedido chega para a equipe de TI como um chamado, e a resposta aparece nesta tela.")
    return topo + aviso + f"""<div class='duas'>
<section class='cartao pedir'><h3>O que está acontecendo?</h3><form id='form-ajuda'>
<label><textarea class='campo' id='p-descricao' required minlength='3' maxlength='5000' aria-label='O que está acontecendo?' placeholder='Ex.: a impressora da recepção não imprime desde hoje cedo'></textarea></label>
<div class='linha'><button type='button' class='btn claro' id='escolher-print'>Anexar um print</button><button type='button' class='btn claro' id='tirar-print' hidden>Tirar o print</button><span>Ou aperte Ctrl+V para colar</span>
<input type='file' id='p-print' accept='image/png,image/jpeg' hidden></div><img id='ver-print' alt='Print que vai junto com o pedido' hidden>
<div class='campos' style='margin-top:16px'><label>Seu nome<input class='campo' id='p-nome' required maxlength='120' value='{_e(nome)}'{' readonly' if cliente else ''}></label><label>Setor<input class='campo' id='p-setor' maxlength='120' value='{_e(setor)}'></label></div>
<label class='marcar'><input type='checkbox' id='p-urgente'><span>Não consigo trabalhar por causa disso<small>Marca o chamado como prioridade alta</small></span></label>
<button class='btn' id='enviar-pedido'>{'Abrir chamado' if cliente else 'Enviar pedido'}</button><p class='recado' id='r-ajuda' role='status'></p></form></section>
<div><section class='cartao'><h3>{'Seus chamados' if cliente else 'Pedidos deste computador'}</h3><div id='pedidos'>{lista_pedidos(programa['pedidos'])}</div></section>
<section class='cartao' style='margin-top:22px'><h3>Vai junto com o pedido</h3><dl><dt>Computador</dt><dd>{_e(inv['sistema']['maquina'])}, {_e(m['fabricante'])} {_e(m['modelo'])}</dd><dt>Problemas</dt><dd>{_e(achados)}</dd></dl></section></div></div>"""


# ---------- Ativos ----------

FORMAS = {"Desktop": "larga", "Notebook": "larga baixa", "Tablet": "media baixa", "Celular": "estreita"}  # a forma da peça diz o tipo do aparelho
PECAS_POR_MODELO = 40


def _peca_de(tipo, quantas=1):
    return f"<i class='pc {FORMAS.get(tipo, 'media')}'></i>" * quantas


def _por_modelo(total):
    """Uma peça para cada aparelho, na forma do tipo dele."""
    legenda = "".join(f"<li>{_peca_de(t)}<b>{total['tipos'].get(t, 0)}</b>{_e(t)}</li>" for t in TIPOS if t in FORMAS or total["tipos"].get(t))
    linhas = "".join(
        f"<div class='modelo' role='listitem'><div><b>{_e(m['modelo'])}</b><small>{_e(m['fabricante'])}</small></div><div class='monte' aria-hidden='true'>{_peca_de(m['tipo'], min(m['quantidade'], PECAS_POR_MODELO))}"
        f"{f'<span>e mais {n}</span>' if (n := m['quantidade'] - PECAS_POR_MODELO) > 0 else ''}</div><strong>{m['quantidade']}<span class='so-leitor'> {_e(m['tipo'])}</span></strong></div>" for m in total["modelos"])
    return f"<section class='modelos'><div class='cabeca'><h2>Por modelo</h2><ul class='tipos'>{legenda}</ul></div><div role='list'>{linhas}</div></section>"


def _garantia(a):
    fim = None if a["baixado"] else fim_da_garantia(a)
    if not fim:
        return f"<small>Comprado em {_data_br(a['compra'])}</small>" if a["compra"] else ""
    if fim[1] < 0:
        return f"<small>Garantia venceu em {fim[0]:%d/%m/%Y}</small>"
    return f"<small class='critica'>Garantia vence em {_quantos(fim[1], 'dia', 'dias')}</small>" if fim[1] <= AVISO_GARANTIA else f"<small>Garantia até {fim[0]:%d/%m/%Y}</small>"


def _linha_ativo(a, gastos):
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
            f"<td>{_e(a['patrimonio'])}{_garantia(a)}{_pequeno('Peças e serviços: ' + estoque.reais(gastos[a['id']]) if gastos.get(a['id']) else '')}</td><td class='fixo'>{quando}</td>"
            f"<td class='fixo'><button class='btn claro mini' data-entrega='{dados}'>Entregas</button> " + (f"<button class='btn claro mini' data-manutencao='{a['id']}' data-nome='{_e(a['nome'] or a['modelo'])}'>Manutenção</button> " if a["quantidade"] == 1 else "") + f"<button class='btn claro mini' data-ativo='{dados}'>Editar</button></td></tr>")


def _pequeno(texto):
    return f"<small>{_e(texto)}</small>" if texto else ""


def _quando_trocar(lista):
    """Só os que pedem atenção. A lista completa vai no relatório em Excel."""
    avaliados = troca.lista(lista)
    if not avaliados:
        return ""
    sem_data = sum(t["idade"] is None for _, t in avaliados)
    linhas = "".join(
        f"<li class='{'agora' if t['situacao'] == troca.AGORA else ''}'><div class='torre' role='img' aria-label='{_quantos(t['nota'], 'ponto', 'pontos')}'>{'<i></i>' * min(t['nota'], 9)}</div><div><h3>{_e(a['nome'])}</h3><small>{_e(a['fabricante'])} {_e(a['modelo'])}</small></div>"
        f"<div><b>{t['situacao']}</b><p>{_e(', '.join(t['motivos']).capitalize())}</p>{_pequeno(t['conselho'])}</div></li>"
        for a, t in avaliados if t["situacao"] != troca.MANTER)
    nota = f"<p>{_quantos(sem_data, 'computador está', 'computadores estão')} sem a data da compra, e a idade é o que mais pesa. Informe em Editar.</p>" if sem_data else ""
    corpo = f"<ul class='torres'>{linhas}</ul>" if linhas else "<p>Nenhum computador precisa ser trocado por enquanto.</p>"
    return f"<section class='trocar'><div class='cabeca'><h2>Quando trocar</h2><p>Cada peça é um ponto de idade, memória, disco, bateria, chamados ou gasto com conserto. Quanto mais alta a torre, mais urgente.</p></div>{corpo}{nota}</section>"


def ativos(programa, inv):
    if programa["erro_ativos"]:
        return _topo("Ativos", "Computadores, tablets e celulares, contados por modelo.") + (
            f"<div class='aviso duvida'>{icone('alerta')}<span>{_e(programa['erro_ativos'])}. "
            "Confira a rede ou troque a pasta em Ajustes.</span></div>") + _janela_ativo() + _janela_entrega()
    lista, total, gastos = programa["ativos"], contagem(programa["ativos"]), estoque.custos()
    partes = [_topo("Ativos", f"{total['total']} {'ativo' if total['total'] == 1 else 'ativos'} em uso, "
                              f"de {len(total['modelos'])} {'modelo' if len(total['modelos']) == 1 else 'modelos'}.")]
    if not programa["config"]["pasta_equipe"]:
        partes.append(f"<div class='aviso duvida'>{icone('alerta')}<span>Por enquanto só entram este computador e o que você cadastrar. "
                      "Para contar os outros computadores sozinho, escolha uma pasta da equipe em Ajustes.</span></div>")
    partes.append(f"""<div class='linha'><button class='btn' id='novo-ativo'>{icone('mais')}Adicionar ativo</button>
<button class='btn claro' id='importar'>Importar planilha</button><input type='file' id='arquivo' accept='.xlsx,.csv' hidden>
<a class='btn claro' href='ativos.xlsx' download='inventario-de-ativos.xlsx'>{icone('baixar')}Baixar relatório em Excel</a>
<a class='btn claro' href='painel.html' target='_blank'>{icone('painel')}Painel das máquinas</a>
<button class='btn claro' data-pdf='etiquetas.pdf'>Etiquetas com QR Code</button>
<span class='recado' id='r-ativos' role='status' style='margin:0 !important'></span></div>""")
    conhecidas = {a["serie"].lower() for a in lista if a["serie"]}
    cabos = [p for p in inv["drivers"].get("portateis", []) if not p["serie"] or p["serie"].lower() not in conhecidas]
    if cabos:
        partes.append("<section class='cartao'><h3>Ligados por USB agora</h3><div class='linha'>" + "".join(
            f"<button class='btn claro mini' data-ativo='{_e(json.dumps(_do_cabo(p), ensure_ascii=False))}'>Adicionar {_e(p['modelo'])}</button>"
            for p in cabos) + "</div></section>")
    if total["modelos"]:
        partes.append(_por_modelo(total))
    partes.append(_quando_trocar(lista))
    baixados = sum(a["quantidade"] for a in lista if a["baixado"])
    chips = "<button class='chip' data-situacao='' aria-pressed='true'>Todos</button>" + "".join(
        f"<button class='chip' data-situacao='{_e(t)}' aria-pressed='false'>{_e(t)} ({n})</button>"
        for t, n in [*total["tipos"].items(), *([("Baixado", baixados)] if baixados else [])])
    partes.append("<h2>Todos os ativos</h2>" + _tabela(
        "ativo", ["Nome", "Tipo", "Modelo", "Nº de série", "Responsável", "Patrimônio e garantia", "Atualizado", ""],
        "".join(_linha_ativo(a, gastos) for a in lista), chips))
    from .telas_estoque import janela_manutencao
    return "".join(partes) + _janela_ativo() + _janela_entrega() + janela_manutencao(programa)


def _janela_entrega():
    return """<dialog id='d-entrega'><h2>Entrega e devolução</h2><p id='e-situacao'></p><form id='form-entrega'>
<div class='campos' id='e-entregar'><label>Quem recebe<input class='campo' id='e-pessoa' maxlength='120'></label><label>Setor<input class='campo' id='e-setor' maxlength='120'></label></div>
<div class='campos'><label>Data<input class='campo' id='e-data' type='date' required></label><label><span id='e-rotulo-obs'>Acessórios e estado</span><input class='campo' id='e-obs' maxlength='500' placeholder='Ex.: carregador e mouse, sem marcas'></label></div>
<p class='recado' id='r-entrega' role='alert'></p><div class='botoes'><button type='button' class='btn claro' data-fechar>Fechar</button><button type='button' class='btn claro' id='e-trocar' hidden>Entregar a outra pessoa</button><button class='btn' id='e-salvar'>Registrar entrega</button></div></form>
<div id='e-historico'></div></dialog>"""


def _janela_ativo():
    def campo(nome, rotulo, extra=""):
        return f"<label>{rotulo}<input class='campo' id='a-{nome}' maxlength='120' {extra}></label>"
    return f"""<dialog id='d-ativo'><h2 id='ativo-titulo'>Ativo</h2><form id='form-ativo'><div class='campos'>
<label>Tipo<select class='campo' id='a-tipo'>{_opcoes({t: t for t in TIPOS}, '')}</select></label>
{campo('fabricante', 'Fabricante', "placeholder='Ex.: Samsung'")}{campo('modelo', 'Modelo', "required placeholder='Ex.: Galaxy A15'")}
{campo('serie', 'Nº de série ou IMEI')}{campo('nome', 'Nome do aparelho')}{campo('responsavel', 'Responsável')}{campo('setor', 'Setor')}
{campo('patrimonio', 'Patrimônio')}{campo('compra', 'Comprado em', "type='date' min='1990-01-01'")}{campo('valor', 'Valor pago, em reais', "inputmode='decimal' placeholder='Ex.: 3.200,00'")}{campo('garantia_meses', 'Garantia, em meses', "type='number' min='0' max='240' placeholder='Ex.: 12'")}
{campo('quantidade', 'Quantidade', "type='number' min='1' max='100000'")}</div>
<p id='ativo-nota'></p><p class='recado' id='r-ativo' role='alert'></p>
<div class='botoes'><button type='button' class='btn claro' id='etiqueta'>Etiqueta</button><button type='button' class='btn claro' id='baixa'>Dar baixa</button>
<button type='button' class='btn claro' data-fechar>Cancelar</button><button class='btn'>Salvar</button></div></form></dialog>"""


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
    trancada = "" if programa["conta"]["papel"] == contas.ADMIN else " disabled"
    return _topo("Ajustes", "A equipe divide as contas e a pasta. O resto vale só para você neste computador.") + f"""<div class='ajustes'><h2>Este computador</h2><div class='folhas'>
<section class='item'><h3>Cor do programa</h3><div class='cores'>{cores}</div>
<div class='linha' style='margin-top:18px'><label for='modo' style='font-weight:700'>Modo</label>
<select class='campo' id='modo' style='flex:0 1 260px'>{_opcoes(MODOS, config['modo'])}</select></div><p class='recado' id='r-aparencia' role='status'></p></section>
<section class='item'><h3>Iniciar e atualizar</h3>{inicio}<p class='recado' id='r-inicio' role='status'></p></section>
<section class='item'><h3>Sobre</h3><p>Versão {__version__}, {origem}.
Para remover, use Configurações &gt; Aplicativos.
<a href='https://github.com/harryson012/inventario-de-maquinas/blob/main/PRIVACIDADE.md' target='_blank' rel='noopener' style='color:inherit'>Política de privacidade</a>.</p><button class='btn claro' id='abrir-relatorios' style='margin:0'>Abrir a pasta dos relatórios</button>
<p class='recado' id='r-sobre' role='status'></p></section></div>
<h2>Equipe</h2><div class='folhas'>{_contas(programa)}
<section class='item'><h3>Pasta da equipe</h3>
<p>Escolha uma pasta que todos os computadores acessem, na rede ou no OneDrive. Cada computador com o programa grava o seu modelo ali,
e a aba Ativos soma todos. Deixe vazio para usar só este computador.{' Só o administrador troca a pasta.' if trancada else ''}</p>
<div class='linha'><input class='campo' id='pasta' value='{_e(equipe)}' placeholder='Ex.: \\\\servidor\\inventario' aria-label='Pasta da equipe'{trancada}>
<button class='btn' id='salvar-pasta'{trancada}>Usar esta pasta</button>{distribuir}</div><p class='recado' id='r-pasta' role='status'></p></section>
<section class='item'><h3>Sistema de chamados</h3>
<p>Envia as máquinas da aba Ativos para o <a href='https://github.com/harryson012/sistema-de-chamados' target='_blank' rel='noopener' style='color:inherit'>Sistema de Chamados</a>,
com os problemas de cada uma. Lá, um clique abre o chamado já preenchido. Se ele está neste computador, a lista chega sozinha.
Este botão envia na hora.</p>
<div class='linha'><input class='campo' id='chamados' value='{_e(config['chamados'] or PADRAO)}' aria-label='Endereço do sistema de chamados'>
<button class='btn' id='enviar-chamados'>Enviar máquinas</button></div>
<label class='marcar' style='margin:14px 0 0'><input type='checkbox' id='chamados-auto'{' checked' if config['chamados_auto'] or not config['chamados'] else ''}> Continuar enviando sozinho sempre que o inventário rodar</label>
<p class='recado' id='r-chamados' role='status'></p></section></div></div>"""
