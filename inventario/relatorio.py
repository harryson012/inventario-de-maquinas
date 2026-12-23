"""Transforma o inventário em arquivos: JSON, CSV e HTML."""

import csv
import html
import json
from pathlib import Path

from . import NOVIDADES, __version__
from .ativos import AVISO_GARANTIA, fim_da_garantia
from .drivers import contar
from .fabricantes import FERRAMENTAS, catalogo_microsoft, do_aparelho, sugerir
from .historico import PRAZO_AVISO
from .saude import dias_sem_atualizar, problemas as problemas_de_saude
from .visual import ESTILO, FAVICON, SCRIPT, SCRIPT_APP, SCRIPT_BOTOES, SCRIPT_MODO, SCRIPT_PROGRAMA, icone

# Colunas do CSV: uma linha por máquina, para abrir no Excel e comparar várias.
COLUNAS_CSV = [
    "coletado_em", "maquina", "usuario", "sistema", "versao",
    "processador", "nucleos_logicos", "memoria_total_gb",
    "disco_principal", "disco_livre_gb", "ips", "qtd_programas",
    "drivers_desatualizados", "drivers_com_problema",
    "tipo", "modelo", "serie", "disco_uso_pct",
]

LIMITE_DISCO_PCT = 90  # acima disso o disco aparece como alerta
LIMITE_MEMORIA_GB = 7.5  # um PC de 8 GB costuma mostrar 7,7 ou 7,8


def linha_resumo(inv):
    """Resume um inventário numa linha (dicionário) para o CSV."""
    disco = inv["discos"][0] if inv["discos"] else {}
    drivers = inv["drivers"]
    total = contar(drivers)
    return {
        "coletado_em": inv["coletado_em"],
        "maquina": inv["sistema"]["maquina"],
        "usuario": inv["sistema"]["usuario"],
        "sistema": inv["sistema"]["sistema"],
        "versao": inv["sistema"]["versao"],
        "processador": inv["hardware"]["processador"],
        "nucleos_logicos": inv["hardware"]["nucleos_logicos"],
        "memoria_total_gb": inv["hardware"]["memoria_total_gb"],
        "disco_principal": disco.get("unidade", ""),
        "disco_livre_gb": disco.get("livre_gb", ""),
        "ips": " ".join(p["ip"] for p in inv["rede"]),
        "qtd_programas": len(inv["programas"]),
        # Vazio quer dizer "não deu para verificar", que é diferente de zero.
        "drivers_desatualizados": total["com_atualizacao"] if drivers["verificacao"] == "ok" else "",
        "drivers_com_problema": total["problema"] if drivers["lista"] else "",
        "tipo": inv["maquina"]["tipo"],
        "modelo": f"{inv['maquina']['fabricante']} {inv['maquina']['modelo']}",
        "serie": inv["maquina"]["serie"],
        "disco_uso_pct": disco.get("uso_pct", ""),
    }


def alertas(inv):
    """Lista de avisos que um técnico de suporte gostaria de ver."""
    avisos = [texto for _, texto in problemas_de_saude(inv["saude"])] if inv.get("saude") else []
    for disco in inv["discos"]:
        if disco["uso_pct"] >= LIMITE_DISCO_PCT:
            avisos.append(f"Disco {disco['unidade']} com {_num(disco['uso_pct'])}% de uso")
    if inv["hardware"]["memoria_total_gb"] < LIMITE_MEMORIA_GB:
        avisos.append(f"Pouca memória RAM: {_num(inv['hardware']['memoria_total_gb'])} GB")
    for d in inv["drivers"]["lista"]:
        if d["situacao"] == "problema":
            avisos.append(f"Driver com problema: {d['dispositivo']} ({d['detalhe']})")
        elif d["situacao"] == "desatualizado":
            avisos.append(f"Driver desatualizado: {d['dispositivo']}")
    return avisos


def salvar_json(inv, caminho):
    Path(caminho).write_text(json.dumps(inv, ensure_ascii=False, indent=2), encoding="utf-8")


def salvar_csv(inv, caminho):
    """Acrescenta a máquina no CSV. Se o arquivo não existe, cria com cabeçalho.

    Assim dá para rodar o script em várias máquinas e juntar tudo num arquivo só.
    """
    caminho = Path(caminho)
    novo = not caminho.exists()
    if not novo:
        _atualizar_colunas(caminho)
    with caminho.open("a", newline="", encoding="utf-8-sig") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=COLUNAS_CSV, delimiter=";")
        if novo:
            escritor.writeheader()
        escritor.writerow(linha_resumo(inv))


def _atualizar_colunas(caminho):
    """CSV criado por uma versão anterior: acrescenta as colunas novas, sem perder as linhas."""
    with caminho.open(newline="", encoding="utf-8-sig") as arquivo:
        leitor = csv.DictReader(arquivo, delimiter=";")
        if leitor.fieldnames == COLUNAS_CSV:
            return
        linhas = list(leitor)
    with caminho.open("w", newline="", encoding="utf-8-sig") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=COLUNAS_CSV, delimiter=";",
                                  restval="", extrasaction="ignore")
        escritor.writeheader()
        escritor.writerows(linhas)


def _num(valor):
    """94.0 vira '94' e 14.2 vira '14,2'."""
    return f"{valor:g}".replace(".", ",") if isinstance(valor, (int, float)) else str(valor)


def _data_br(iso):
    """'2024-05-17' vira '17/05/2024'."""
    return "/".join(reversed(iso.split("-"))) if iso else ""


def _e(valor):
    """Escapa texto para HTML (evita que um nome de programa quebre a página)."""
    return html.escape(str(valor))


def nivel_de_uso(pct):
    """ok até 75%, atencao até 90%, critico acima."""
    if pct >= LIMITE_DISCO_PCT:
        return "critico"
    if pct >= 75:
        return "atencao"
    return "ok"


def _barra(pct):
    return f"<div class='medida'><i class='{nivel_de_uso(pct)}' style='width:{min(pct, 100)}%'></i></div>"


def _quantos(n, um, varios):
    return f"{n} {um if n == 1 else varios}"


def _unidade(texto):
    """A barra do fim de 'C:/' sai: vira 'C:'."""
    return texto.rstrip("\\")


def _tela(principal, lado=""):
    return (f"<div class='tela{' com-lado' if lado else ''}'><div class='trabalho'>{principal}</div>" + (f"<aside class='lado'>{lado}</aside>" if lado else "") + "</div>")


def _titulo(titulo, texto="", acoes=""):
    return (f"<div class='topo'><div class='titulo'><h1>{_e(titulo)}</h1>{f'<p class=suave>{_e(texto)}</p>' if texto else ''}</div>"
            + (f"<div class='botoes'>{acoes}</div>" if acoes else "") + "</div>")


def _tabela(nome, colunas, corpo, chips=""):
    cabecalho = "".join(f"<th>{c}</th>" for c in colunas)
    return (f"<div class='filtravel'><div class='ferramentas'><input class='campo busca' type='search' "
            f"placeholder='Buscar {nome}' aria-label='Buscar {nome}'>{chips}</div>"
            f"<div class='rolagem'><table><thead><tr>{cabecalho}</tr></thead>"
            f"<tbody>{corpo}</tbody></table><p class='nada suave' hidden>Nenhum {nome} encontrado com esse filtro.</p></div></div>")


def _chip(situacao, texto, marcado=False):
    return f"<button class='filtro chip' data-situacao='{_e(situacao)}' aria-pressed='{str(marcado).lower()}'>{_e(texto)}</button>"


# ---------- Esta máquina ----------

def _abrir(qual, texto, endereco, programa):
    """Botão que abre uma tela do Windows. No relatório salvo, é um link."""
    if programa:
        return f"<button class='btn' data-abrir='{qual}'>{texto}</button>"
    return f"<a class='btn' href='{endereco}'>{texto}</a>"


def pontos(inv, programa=None):
    """O que resolver nesta máquina, do mais grave para o mais leve. O primeiro vai para o destaque."""
    h, total, saude, lista = inv["hardware"], contar(inv["drivers"]), inv.get("saude"), []

    def ponto(titulo, texto, botao="", medida=("", ""), barra=None, grave=True):
        lista.append({"titulo": titulo, "texto": texto, "botao": botao, "medida": medida, "barra": barra, "grave": grave})
    achados = dict(problemas_de_saude(saude)) if saude else {}
    if "disco_falha" in achados:
        disco = next(d for d in saude["discos"] if d["situacao"] in ("falha", "atencao"))
        ponto("O disco pode parar de funcionar", f"O Windows encontrou sinal de falha no {disco['nome']}. Copie hoje os arquivos importantes para outro lugar e troque o disco.")
    ritmo = (inv.get("historico") or {}).get("ritmo", {})
    for d in sorted(inv["discos"], key=lambda d: -d["uso_pct"]):
        r = ritmo.get(d["unidade"])
        nome = _unidade(d["unidade"])
        texto = f"Restam {_num(d['livre_gb'])} GB de {_num(d['total_gb'])} GB."
        if r and r["faltam"] <= PRAZO_AVISO:
            texto += f" O disco encheu {r['encheu_gb']} GB em {r['dias']} dias e, nesse ritmo, fica sem espaço em cerca de {_quantos(r['faltam'], 'dia', 'dias')}."
        elif d["uso_pct"] < LIMITE_DISCO_PCT:
            continue
        ponto(f"Disco {nome} quase cheio" if d["uso_pct"] >= LIMITE_DISCO_PCT else f"Disco {nome} enchendo rápido", texto,
              _abrir("espaco", "Liberar espaço", "ms-settings:storagesense", programa), ("Em uso", f"{_num(round(d['uso_pct']))}%"), d["uso_pct"])
    if "antivirus" in achados:
        ponto("O antivírus está desligado", f"{saude['antivirus'][0]['nome']} não está protegendo esta máquina.",
              _abrir("seguranca", "Abrir a Segurança do Windows", "windowsdefender:", programa))
    ver_drivers = "<button class='btn' data-vista='drivers'>Ver drivers</button>"
    if total["problema"]:
        detalhes = [d["dispositivo"] for d in inv["drivers"]["lista"] if d["situacao"] == "problema"]
        ponto(_quantos(total["problema"], "aparelho com problema de driver", "aparelhos com problema de driver"),
              ", ".join(detalhes[:3]) + (f" e mais {len(detalhes) - 3}" if len(detalhes) > 3 else ""), ver_drivers)
    if "windows" in achados:
        dias = dias_sem_atualizar(saude)
        ponto("O Windows está sem atualizar", f"A última atualização foi instalada em {_data_br(saude['windows']['ultima'])}. Elas corrigem falhas de segurança.",
              _abrir("atualizar", "Abrir o Windows Update", "ms-settings:windowsupdate", programa), ("Sem atualizar há", _quantos(dias, "dia", "dias")))
    if h["memoria_total_gb"] < LIMITE_MEMORIA_GB:
        ponto(f"Pouca memória ({_num(h['memoria_total_gb'])} GB)", f"{_num(round(h['memoria_em_uso_pct']))}% em uso agora. O recomendado é 8 GB ou mais.", "",
              ("Memória em uso", f"{_num(round(h['memoria_em_uso_pct']))}%"))
    if total["com_atualizacao"]:
        ponto(_quantos(total["com_atualizacao"], "driver com versão nova", "drivers com versão nova"), "Disponível no Windows Update.", ver_drivers, grave=False)
    garantia = fim_da_garantia(programa["este"]) if programa and programa["este"] else None
    if garantia and 0 <= garantia[1] <= AVISO_GARANTIA:
        ponto("A garantia está acabando", f"Vale até {garantia[0]:%d/%m/%Y}. Se a máquina tem algum defeito, acione o fabricante antes.", "",
              ("Vence em", _quantos(garantia[1], "dia", "dias")), grave=False)
    return lista


def _pedir(p, maquina, programa, texto="Pedir ajuda"):
    return f"<button class='btn' data-ajuda='{_e(p['titulo'])}. {_e(p['texto'])}'>{texto}</button>" if programa else ""


def _destaque(p, inv, programa):
    maquina = f"{inv['maquina']['tipo']} {inv['sistema']['maquina']}"
    if not p:
        return (f"<section class='foco'><div class='foco-topo'><div><div class='selos'><span class='suave'>{_e(maquina)}</span></div><h1>Tudo certo nesta máquina</h1>"
                "<p>Nenhum problema de disco, memória, drivers ou segurança encontrado.</p></div></div></section>")
    selo = "<span class='alta'>Resolver primeiro</span>" if p["grave"] else "<b>Quando puder</b>"
    relogio = f"<div class='relogio'>{p['medida'][0]}<b>{p['medida'][1]}</b></div>" if p["medida"][1] else ""
    acao = p["botao"].replace("class='btn'", "class='btn acao grande'")
    pedir = _pedir(p, maquina, programa, "Pedir ajuda com isso").replace("class='btn'", f"class='btn{'' if acao else ' acao'} grande'")
    botoes = f"<div class='botoes'>{acao}{pedir}</div>" if acao or pedir else ""
    return (f"<section class='foco'><div class='foco-topo'><div><div class='selos'>{selo}<span class='suave'>{_e(maquina)}</span></div><h1>{_e(p['titulo'])}</h1><p>{_e(p['texto'])}</p></div>{relogio}</div>"
            + (_barra(p["barra"]) if p["barra"] is not None else "") + botoes + "<p class='recado' role='status' hidden></p></section>")


def _saude(inv, programa):
    saude, linhas = inv.get("saude") or {}, []

    def linha(nome, texto, situacao="", ruim=False):
        linhas.append(f"<div><span>{nome}</span><span>{_e(texto)}</span><b{' class=alta' if ruim else ''}>{_e(situacao)}</b></div>")
    nao_deu = "O Windows não informou"
    for d in saude.get("discos", []):
        nome = d["nome"] + (f" ({d['tipo']})" if d["tipo"] and d["tipo"] not in d["nome"] else "")
        texto = {"ok": "sem sinal de falha", "falha": "com sinal de falha", "atencao": "com sinal de desgaste"}.get(d["situacao"], "situação não informada")
        linha("Disco", f"{nome}, {texto}", {"ok": "Saudável", "falha": "Trocar", "atencao": "Trocar"}.get(d["situacao"], "-"), d["situacao"] in ("falha", "atencao"))
    if not saude.get("discos"):
        linha("Disco", nao_deu, "-")
    if saude.get("antivirus"):
        a = saude["antivirus"][0]
        quando = f", atualizado em {_data_br(a['assinatura'])}" if a["assinatura"] and a["ligado"] else "" if a["em_dia"] else ", com a lista de vírus desatualizada"
        linha("Antivírus", a["nome"] + quando, "Ligado" if a["ligado"] else "Desligado", not a["ligado"])
    else:
        linha("Antivírus", nao_deu, "-")
    dias = dias_sem_atualizar(saude) if saude else None
    if dias is None:
        linha("Windows Update", nao_deu, "-")
    else:
        atrasado = "windows" in dict(problemas_de_saude(saude))
        esperando = ". Falta reiniciar para terminar uma atualização" if saude["windows"]["reiniciar"] else ""
        linha("Windows Update", f"Última atualização em {_data_br(saude['windows']['ultima'])}{esperando}", "Atrasado" if atrasado else "Em dia", atrasado)
    este = programa and programa["este"]
    if este:
        garantia = fim_da_garantia(este)
        if garantia:
            fim, faltam = garantia
            linha("Garantia", f"Comprado em {_data_br(este['compra'])}, vale até {fim:%d/%m/%Y}", "Vencida" if faltam < 0 else f"Vence em {_quantos(faltam, 'dia', 'dias')}" if faltam <= AVISO_GARANTIA else "Em dia")
        else:
            linhas.append(f"<div><span>Garantia</span><span>Informe a data da compra e o prazo para receber o aviso antes de vencer</span><button class='link' data-ativo='{_e(json.dumps(este, ensure_ascii=False))}'>Informar a compra</button></div>")
    return f"<section class='saude'><h2>Saúde e segurança</h2>{''.join(linhas)}</section>"


def _mudancas(inv):
    historico = inv.get("historico")
    if historico is None:
        return ""
    itens = [f"<li>Disco {_e(_unidade(u))} passou de {r['de_pct']}% para {r['para_pct']}%<span>Nos últimos {r['dias']} dias</span></li>"
             for u, r in historico["ritmo"].items() if r["para_pct"] - r["de_pct"] >= 2]
    itens += [f"<li>{_e(m['texto'])}<span>{_data_br(m['data'])}</span></li>" for m in historico["mudancas"][:8]]
    return "<h2>O que mudou</h2>" + (f"<ul class='mudou'>{''.join(itens)}</ul>" if itens else "<p>Nada desde a primeira leitura. Memória, discos e programas que mudarem aparecem aqui.</p>")


def _painel(inv, programa=None):
    s, h, maquina, drivers = inv["sistema"], inv["hardware"], inv["maquina"], inv["drivers"]
    lista = pontos(inv, programa)
    resto = "".join(f"<article class='item'><div><h3>{_e(p['titulo'])}</h3><p class='suave'>{_e(p['texto'])}</p></div>{p['botao'] or _pedir(p, '', programa)}</article>" for p in lista[1:])
    if drivers["verificacao"] != "ok":
        espera = drivers["verificacao"] == "consultando"
        resto += (f"<article class='item'><div><h3>{'Procurando drivers novos' if espera else 'Drivers não verificados'}</h3>"
                  f"<p class='suave'>{'O Windows Update pode levar alguns minutos. Esta tela se atualiza sozinha.' if espera else _e(drivers['mensagem'])}</p></div></article>")
    ips = ", ".join(p["ip"] for p in inv["rede"]) or "sem rede"
    este = programa and programa["este"]
    dono = ", ".join(x for x in (este["responsavel"], este["setor"]) if x) if este else s["usuario"]
    ficha = [("Nome", s["maquina"]), ("Nº de série", maquina["serie"] or "não informado"), ("Responsável", dono), ("Processador", maquina["processador"] or h["processador"]),
             ("Memória", f"{_num(h['memoria_total_gb'])} GB, {_num(round(h['memoria_em_uso_pct']))}% em uso"), ("Sistema", f"{s['sistema']} {s['versao']} ({s['build']})"),
             ("Placa-mãe", drivers.get("placa") or ""), ("Endereço IP", ips), ("Usuário", s["usuario"]), ("Ligado desde", s["ligado_desde"]), ("Lido em", inv["coletado_em"])]
    lado = (f"<h2>{_e(maquina['fabricante'])} {_e(maquina['modelo'])}</h2><dl class='ficha'>" + "".join(f"<div><dt>{a}</dt><dd>{_e(b)}</dd></div>" for a, b in ficha if b) + "</dl>" + _mudancas(inv))
    return _tela(_destaque(lista[0] if lista else None, inv, programa)
                 + (f"<section class='linhas'><h2>Também precisa de atenção</h2>{resto}</section>" if resto else "") + _saude(inv, programa), lado)


# ---------- Drivers ----------

SITUACOES = {"problema": "Com problema", "desatualizado": "Versão nova", "conferir": "Conferir antes", "antigo": "Antigo", "ok": "Em dia"}


def _versao(versao, iso, vazio="sem driver"):
    if not versao and not iso:
        return vazio
    data = f"<small>{_data_br(iso)}</small>" if iso else ""
    return (_e(versao) or "versão nova") + data


def _instalada(d):
    """'sem driver' só quando o Windows confirma; senão, a versão não foi identificada."""
    return _versao(d["versao"], d["data"], "sem driver" if d["situacao"] == "problema" else "não identificada")


def _codigo(d):
    codigo = d.get("codigo_hardware", "")
    return f"<small>{_e(codigo)}</small>" if codigo and codigo not in d["dispositivo"] else ""


def _botoes_driver(d, programa):
    """O que dá para fazer com um driver pendente: instalar daqui, ir ao fabricante ou ao catálogo."""
    botoes = ""
    quem = do_aparelho(d)
    if quem:
        botoes += f"<a class='btn' href='{FERRAMENTAS[quem]['site']}' target='_blank' rel='noopener'>Site do fabricante</a>"
    codigo = d.get("codigo_hardware", "")
    if d["situacao"] == "problema" and "\\" in codigo:
        botoes += f"<a class='btn' href='{_e(catalogo_microsoft(codigo))}' target='_blank' rel='noopener'>Catálogo da Microsoft</a>"
    if programa and d.get("uid"):
        botoes += f"<button class='btn instalar-driver' data-uid='{_e(d['uid'])}' data-nome='{_e(d['dispositivo'])}'>Instalar</button>"
    return f"<div class='botoes'>{botoes}</div>" if botoes else ""


def _direto_do_fabricante(inv, programa):
    """Ferramentas oficiais que acham e instalam o driver mais novo deste computador."""
    itens = ""
    for f in sugerir(inv["maquina"], inv["drivers"]):
        aparelhos = ", ".join(f["aparelhos"][:3]) + (f" e mais {len(f['aparelhos']) - 3}" if len(f["aparelhos"]) > 3 else "")
        instala = programa and f.get("pacote")
        site = f"<a class='{'link' if instala else 'btn'}' href='{f['site']}' target='_blank' rel='noopener'>Abrir o site</a>"
        botao = f"<button class='btn ferramenta' data-id='{f['id']}' data-nome='{_e(f['nome'])}'>Baixar e instalar</button>" if instala else ""
        itens += f"<div class='fabricante'><div><h3>{_e(f['nome'])}</h3><p class='suave'>Para: {_e(aparelhos)}</p></div><div class='botoes'>{botao}{site}</div></div>"
    if not itens:
        return ""
    return ("<h2>Direto do fabricante</h2><p>As ferramentas e páginas oficiais têm o driver mais novo, mesmo quando ele ainda não chegou ao Windows Update.</p>"
            f"{itens}<p class='recado' id='r-ferramenta' role='status'></p>")


def _resumo_versoes(d):
    if not (d["versao_nova"] or d["data_nova"]):
        return ""
    def curta(versao, iso, vazio):
        return (_e(versao) or vazio) + (f" ({_data_br(iso)})" if iso else "")
    return f"De {curta(d['versao'], d['data'], 'versão não identificada')} para {curta(d['versao_nova'], d['data_nova'], 'versão nova')}. "


def _pendente(d, programa=None):
    texto = (_resumo_versoes(d) + _e(d["detalhe"])).strip()
    if d["situacao"] == "problema" and not (d["versao_nova"] or d["data_nova"]):
        texto += f"{'' if not texto else ' ' if texto.endswith('.') else '. '}O Windows Update não tem driver para ele. Tente o fabricante ou o catálogo da Microsoft"
    cor = {"problema": "alta", "desatualizado": "destaque"}.get(d["situacao"], "")
    return (f"<article class='item'><div><b class='situacao {cor}'>{SITUACOES[d['situacao']]}</b><h3>{_e(d['dispositivo'])}</h3>"
            f"<p class='suave'>{texto}{_codigo(d) if d['situacao'] == 'problema' else ''}</p></div>{_botoes_driver(d, programa)}</article>")


def _etiqueta(situacao, conferido):
    """Sem consulta ao Windows Update não dá para afirmar que o driver está em dia."""
    if situacao == "ok" and not conferido:
        return "Não verificado"
    return f"<span class='{ {'problema': 'alta', 'desatualizado': 'destaque'}.get(situacao, '') }'>{SITUACOES[situacao]}</span>"


def _linha_driver(d, conferido):
    site = FERRAMENTAS.get(do_aparelho(d), {}).get("site") if "microsoft" not in d["fabricante"].lower() else ""
    fabricante = f"<a href='{site}' target='_blank' rel='noopener'>{_e(d['fabricante'])}</a>" if site else _e(d["fabricante"])
    nova = _versao(d["versao_nova"], d["data_nova"]) if d["versao_nova"] or d["data_nova"] else ""
    return (f"<tr data-situacao='{d['situacao']}'><td class='fixo'>{_etiqueta(d['situacao'], conferido)}</td>"
            f"<td>{_e(d['dispositivo'])}{_codigo(d) if d['situacao'] in ('problema', 'conferir') else ''}</td><td>{fabricante}</td>"
            f"<td class='fixo'>{_instalada(d)}</td><td class='fixo'>{nova}</td></tr>")


def _topo_drivers(inv, instala, programa, instalaveis):
    """O destaque da tela: o que dá para instalar agora, ou por que não dá para dizer."""
    drivers, total = inv["drivers"], contar(inv["drivers"])
    verificar = "<button class='btn grande' id='verificar-drivers'>Verificar de novo</button>" if programa and drivers["verificacao"] != "consultando" else ""
    botao = ""
    if drivers["verificacao"] == "consultando":
        titulo, texto = "Procurando drivers novos", "O Windows Update pode levar alguns minutos. Você já pode usar o programa: esta tela se atualiza sozinha."
    elif drivers["verificacao"] != "ok":
        titulo = "Não deu para verificar os drivers"
        texto = drivers["mensagem"] + (" Por isso, os drivers abaixo podem ter atualização que não aparece aqui." if drivers["lista"] else "")
    elif instalaveis:
        titulo = _quantos(len(instalaveis), "driver pronto para instalar", "drivers prontos para instalar")
        texto = "Do Windows Update. O Windows pede permissão, e o programa tenta criar um ponto de restauração antes."
        nomes = _e("|".join(d["dispositivo"] for d in instalaveis))
        botao = (f"<button class='btn acao grande instalar-driver' data-uid='{_e(','.join(d['uid'] for d in instalaveis))}' data-nome='{nomes}'>"
                 f"{'Instalar' if len(instalaveis) == 1 else f'Instalar os {len(instalaveis)}'}</button>")
    elif total["com_atualizacao"]:
        titulo = _quantos(total["com_atualizacao"], "driver com versão nova", "drivers com versão nova")
        texto = "O Windows Update instala nesta máquina: abra Atualizações de driver, marque os que aparecem abaixo como Versão nova e clique em Baixar e instalar."
        botao = "<a class='btn acao grande' href='ms-settings:windowsupdate-optionalupdates'>Abrir atualizações opcionais</a>"
    elif total["problema"] or total["conferir"]:
        titulo, texto = "Nada para instalar pelo Windows Update", "O que falta resolver está abaixo, com o caminho do fabricante."
    else:
        titulo, texto = "Drivers em dia", "O Windows Update não tem driver mais novo para esta máquina e nenhum aparelho está com erro."
    botoes = f"<div class='botoes'>{botao}{verificar}</div>" if botao or verificar else ""
    marca = " id='consultando'" if drivers["verificacao"] == "consultando" else ""
    return f"<section class='foco'{marca}><div class='foco-topo'><div><h1>{titulo}</h1><p>{_e(texto)}</p></div></div>{botoes}</section>"


def _drivers(inv, programa=None):
    drivers = inv["drivers"]
    total, conferido = contar(drivers), drivers["verificacao"] == "ok"
    instala = programa if programa and not programa["loja"] else None  # a versão da loja não instala drivers
    instalaveis = [d for d in drivers["lista"] if d.get("uid")] if instala else []
    partes = [_topo_drivers(inv, instala, programa, instalaveis)]
    pendentes = [d for d in drivers["lista"] if d["situacao"] in ("problema", "desatualizado", "conferir")]
    placa = drivers.get("placa") or drivers.get("modelo")
    if pendentes:
        dica = (f"<p class='suave'>Para achar os que faltam, procure por <b>{_e(placa)}</b> no site do fabricante. Comece pelo pacote de chipset, que costuma resolver "
                "o Controlador de barramento SM e outros aparelhos sem nome.</p>" if total["problema"] and placa else "")
        partes.append(f"<section class='linhas'><h2>Para resolver</h2>{''.join(_pendente(d, instala) for d in pendentes)}</section>{dica}")
    if drivers["lista"]:
        chips = _chip("", f"Todos {len(drivers['lista'])}", True) + "".join(
            _chip(k, f"{v if conferido or k != 'ok' else 'Não verificado'} {total[k]}") for k, v in SITUACOES.items() if total[k])
        partes.append("<section><h2 style='padding-bottom:12px'>Todos os drivers</h2>" + _tabela(
            "driver", ["Situação", "Aparelho", "Fabricante", "Instalada", "Disponível"], "".join(_linha_driver(d, conferido) for d in drivers["lista"]), chips) + "</section>")
        partes.append("<p class='suave'>Os drivers da Microsoft costumam mostrar a data 21/06/2006. Isso é padrão do Windows, não quer dizer que estão velhos."
                      + (" Antigo não é erro: é um driver de vídeo, som, rede ou armazenamento com mais de 3 anos e sem versão nova no Windows Update." if total["antigo"] else "") + "</p>")
    return _tela("".join(partes), _direto_do_fabricante(inv, instala))


# ---------- Discos e programas ----------

def _discos(inv):
    fisicos = (inv.get("saude") or {}).get("discos", [])
    ritmo = (inv.get("historico") or {}).get("ritmo", {})
    lista = ""
    for d in inv["discos"]:
        r = ritmo.get(d["unidade"])
        passo = f" Encheu {r['encheu_gb']} GB em {r['dias']} dias." if r else ""
        lista += (f"<div class='disco'><div><strong>{_e(_unidade(d['unidade']))}</strong><b class='{'alta' if d['uso_pct'] >= LIMITE_DISCO_PCT else ''}'>{_num(d['uso_pct'])}% em uso</b></div>"
                  f"{_barra(d['uso_pct'])}<p class='suave'>{_num(d['livre_gb'])} GB livres de {_num(d['total_gb'])} GB.{passo}</p></div>")
    lado = ""
    if fisicos:
        nomes = {"ok": "Saudável", "falha": "Com sinal de falha", "atencao": "Com sinal de desgaste"}
        lado = "<h2>Discos instalados</h2><p>A situação que o próprio disco informa ao Windows.</p>" + "".join(
            f"<div class='pedido'><b class='{'alta' if f['situacao'] in ('falha', 'atencao') else ''}'>{nomes.get(f['situacao'], 'Não informada')}</b><h3>{_e(f['nome'])}</h3><span class='suave'>{f['tipo']}</span></div>" for f in fisicos)
    return _tela(_titulo("Discos", "Espaço usado em cada unidade. A partir de 90% vira problema.")
                 + (f"<section>{lista}</section>" if lista else "<p>Nenhum disco encontrado.</p>"), lado)


def _programas(inv):
    topo = _titulo(_quantos(len(inv["programas"]), "programa instalado", "programas instalados"))
    if not inv["programas"]:
        return _tela(topo + "<p>Lista de programas disponível só no Windows.</p>")
    return _tela(topo + _tabela("programa", ["Nome", "Versão", "Fabricante"], "".join(
        f"<tr><td>{_e(p['nome'])}</td><td>{_e(p['versao'])}</td><td>{_e(p['fabricante'])}</td></tr>" for p in inv["programas"])))


def _janelas(inv):
    """Janelas dos botões Atualizar e Enviar relatório, e as novidades depois de atualizar."""
    novidades = ""
    if inv.get("atualizado_de"):
        itens = "".join(f"<li>{_e(n)}</li>" for n in NOVIDADES)
        novidades = (f"<dialog id='d-novidades'><h2>Atualizado para a versão {__version__}</h2><p>Você estava na {_e(inv['atualizado_de'])}. "
                     f"O que mudou:</p><ul>{itens}</ul><div class='botoes'><button class='btn acao' data-fechar>Continuar</button></div></dialog>")
    return f"""<dialog id="d-atualizar"><h2>Atualizar o programa</h2><p>Versão instalada: <b>{__version__}</b></p>
<p id="t-atualizar" role="status"></p><div class="barra" id="barra-atualizar" hidden><i style="width:0"></i></div>
<div class="botoes"><button class="btn" data-fechar>Fechar</button><button class="btn acao" id="instalar" hidden>Atualizar agora</button></div></dialog>
<dialog id="d-relatorio"><h2>Enviar relatório</h2><div id="form-relatorio"><label>O que aconteceu?
<textarea id="descricao" maxlength="1500" placeholder="Ex.: o driver de vídeo aparece como desatualizado, mas acabei de atualizar"></textarea></label>
<p style="margin-top:12px">O relatório fica <b>público</b> no GitHub do projeto e pede uma conta do GitHub. Vão junto o modelo da placa-mãe, a versão do Windows
e os drivers pendentes. Nome do computador, usuário e IP não vão.</p></div>
<p id="t-relatorio" role="status"></p><img id="foto" alt="Print que será enviado" hidden>
<div class="botoes"><button class="btn" data-fechar>Fechar</button><button class="btn acao" id="enviar">Continuar no GitHub</button></div></dialog>{novidades}"""


def _janela_drivers():
    return """<dialog id="d-drivers"><h2 id="drv-titulo">Instalar drivers</h2><div id="drv-pergunta"><ul id="drv-lista"></ul>
<p>O programa tenta criar um ponto de restauração antes. O Windows vai pedir permissão de administrador. Durante a instalação a tela pode
piscar e a rede pode cair por alguns segundos, então salve o que estiver aberto.</p></div>
<p id="drv-situacao" role="status"></p><ul class="lista" id="drv-feitos"></ul>
<div class="botoes" style="margin-top:16px"><button class="btn" id="drv-fechar">Cancelar</button><button class="btn" id="drv-reiniciar" hidden>Reiniciar o computador</button>
<button class="btn acao" id="drv-instalar">Instalar</button></div></dialog>"""


def moldura(titulo, nav, corpo, scripts, config=None, acoes="", instalar=False):
    """Página completa: barra do topo, cores escolhidas e os scripts."""
    config = config or {"cor": "padrao", "modo": ""}
    codigo = "".join(f"<script>{s}</script>\n" for s in scripts)
    topo = "" if instalar else f"""<header class="barra-topo"><strong>Inventário de Máquinas</strong>
{nav}<div class="acoes-topo">{acoes}</div></header>"""
    return f"""<!DOCTYPE html>
<html lang="pt-BR" data-cor="{_e(config['cor'])}" data-modo="{_e(config['modo'])}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_e(titulo)}</title>
<link rel="icon" href="{FAVICON}">
<script>{SCRIPT_MODO}</script>
<style>{ESTILO}</style>
</head>
<body{' class="instalar"' if instalar else ''}>
{topo}
{corpo}
{codigo}</body>
</html>
"""


BOTAO_MODO = f"""<button class="modo" aria-label="Trocar entre modo claro e escuro" title="Modo claro ou escuro">{icone('modo')}</button>"""


def gerar_html(inv, programa=None):
    """Devolve o relatório em HTML como texto.

    'programa' só existe quando a página é aberta pelo programa: traz a configuração
    e os ativos, e liga Ativos, Ajustes e Pedir ajuda. O arquivo salvo não tem essas telas.
    """
    vistas = [("painel", "Esta máquina", _painel(inv, programa)), ("drivers", "Drivers", _drivers(inv, programa)),
              ("discos", "Discos", _discos(inv)), ("programas", "Programas", _programas(inv))]
    if programa:
        from .telas import ajuda, ajustes, ativos
        vistas += [("ativos", "Ativos", ativos(programa, inv)), ("ajustes", "Ajustes", ajustes(programa)), ("ajuda", "", ajuda(programa, inv))]
    abas = "".join(f"<button class='aba' role='tab' data-vista='{v}' aria-controls='v-{v}'>{nome}</button>" for v, nome, _ in vistas if nome)
    secoes = "".join(f"<main class='vista' role='tabpanel' id='v-{v}'>{corpo}</main>" for v, _, corpo in vistas)
    acoes = f"""<div class="icones"><button id="b-atualizar"{' hidden' if programa and programa["loja"] else ''} title="Procurar versão nova" aria-label="Procurar versão nova">{icone('atualizar')}<span></span></button>
<button id="b-relatorio" title="Enviar relatório de problema" aria-label="Enviar relatório de problema">{icone('enviar')}</button>{BOTAO_MODO}</div>"""
    if programa:
        acoes += "<button class='btn forte' data-vista='ajuda'>Pedir ajuda</button>"
    rodape = _janelas(inv) + (_janela_drivers() if programa else f"<footer>Inventário de Máquinas {__version__}, github.com/harryson012/inventario-de-maquinas</footer>")
    scripts = [SCRIPT_PROGRAMA] * bool(programa) + [SCRIPT, SCRIPT_BOTOES] + [SCRIPT_APP] * bool(programa)
    return moldura(f"Inventário de {inv['sistema']['maquina']}", f'<nav role="tablist">{abas}</nav>', secoes + rodape, scripts, programa and programa["config"], acoes)


def salvar_html(inv, caminho):
    Path(caminho).write_text(gerar_html(inv), encoding="utf-8")
