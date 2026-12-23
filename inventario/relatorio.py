"""Transforma o inventário em arquivos: JSON, CSV e HTML."""

import csv
import html
import json
from datetime import date
from pathlib import Path

from . import NOVIDADES, __version__
from . import bateria
from .ativos import AVISO_GARANTIA, fim_da_garantia
from .drivers import contar
from .fabricantes import FERRAMENTAS, catalogo_microsoft, do_aparelho, sugerir
from .historico import PRAZO_AVISO
from .saude import dias_sem_atualizar, problemas as problemas_de_saude
from .visual import ESTILO, FAVICON, LOGO, SCRIPT, SCRIPT_AJUDA, SCRIPT_APP, SCRIPT_BOTOES, SCRIPT_CONTAS, SCRIPT_MODO, SCRIPT_PROGRAMA, icone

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
    """Cor da barra: ok até 75%, atencao até 90%, critico acima."""
    if pct >= LIMITE_DISCO_PCT:
        return "critico"
    if pct >= 75:
        return "atencao"
    return "ok"


def _barra(pct):
    return f"<div class='barra'><i class='{nivel_de_uso(pct)}' style='width:{min(pct, 100)}%'></i></div>"


def _numero(cor, nome_icone, valor, texto):
    return (f"<div class='numero cartao'><span class='caixa {cor}'>{icone(nome_icone)}</span>"
            f"<strong>{_e(valor)}</strong><span>{_e(texto)}</span></div>")


def _topo(titulo, texto):
    return f"<div class='vista-topo'><h1>{_e(titulo)}</h1><p>{_e(texto)}</p></div>"


def _quantos(n, um, varios):
    return f"{n} {um if n == 1 else varios}"


def _unidade(texto):
    return texto.rstrip("\\")


def garantia_acabando(ativo):
    """'A garantia vence em 42 dias', ou '' se não está perto."""
    fim = fim_da_garantia(ativo) if ativo else None
    return f"A garantia vence em {_quantos(fim[1], 'dia', 'dias')} ({fim[0]:%d/%m/%Y})" if fim and 0 <= fim[1] <= AVISO_GARANTIA else ""


def _previsoes(inv):
    """Discos que enchem em pouco tempo, no ritmo das últimas semanas."""
    ritmo = (inv.get("historico") or {}).get("ritmo", {})
    return [f"Disco {_unidade(u)} encheu {r['encheu_gb']} GB em {r['dias']} dias e fica sem espaço em cerca de {_quantos(r['faltam'], 'dia', 'dias')}, nesse ritmo"
            for u, r in ritmo.items() if r["faltam"] <= PRAZO_AVISO]


# ---------- Painel ----------

def _abrir(qual, texto, endereco, programa):
    """Abre uma tela do Windows. No relatório salvo, é um link."""
    if programa:
        return f"<button class='btn claro mini' data-abrir='{qual}'>{texto}</button>"
    return f"<a class='btn claro mini' href='{endereco}'>{texto}</a>"


def _saude(inv, programa):
    saude, itens, nao_deu = inv.get("saude") or {}, [], "o Windows não informou"

    def item(nivel, nome, texto):
        itens.append(f"<li><span class='ponto {nivel}'></span><span><b>{nome}:</b> {_e(texto)}</span></li>")
    for d in saude.get("discos", []):
        texto = {"ok": "saudável", "falha": "com sinal de falha. Copie os arquivos importantes hoje e troque o disco", "atencao": "com sinal de desgaste. Planeje a troca"}.get(d["situacao"], nao_deu)
        item({"ok": "ok", "falha": "critico", "atencao": "critico"}.get(d["situacao"], ""), "Disco", f"{d['nome']}, {texto}")
    if not saude.get("discos"):
        item("", "Disco", nao_deu)
    if saude.get("bateria"):
        item(bateria.nivel(saude["bateria"]), "Bateria", bateria.texto(saude["bateria"]))
    if saude.get("antivirus"):
        a = saude["antivirus"][0]
        item("ok" if a["ligado"] and a["em_dia"] else "atencao" if a["ligado"] else "critico", "Antivírus",
             f"{a['nome']} {'ligado' if a['ligado'] else 'desligado'}" + ("" if a["em_dia"] or not a["ligado"] else ", com a lista de vírus desatualizada"))
    else:
        item("", "Antivírus", nao_deu)
    dias = dias_sem_atualizar(saude) if saude else None
    if dias is None:
        item("", "Windows Update", nao_deu)
    else:
        item("atencao" if "windows" in dict(problemas_de_saude(saude)) or saude["windows"]["reiniciar"] else "ok", "Windows Update",
             f"última atualização em {_data_br(saude['windows']['ultima'])}" + (". Falta reiniciar para terminar" if saude["windows"]["reiniciar"] else ""))
    este = programa and programa["este"]
    if este:
        fim = fim_da_garantia(este)
        if fim:
            item("atencao" if fim[1] <= AVISO_GARANTIA else "ok", "Garantia", f"{'venceu' if fim[1] < 0 else 'vale até'} {'em ' if fim[1] < 0 else ''}{fim[0]:%d/%m/%Y}")
        else:
            itens.append(f"<li><span class='ponto'></span><span><b>Garantia:</b> não informada</span>" + (f"<button class='btn claro mini' data-ativo='{_e(json.dumps(este, ensure_ascii=False))}'>Informar a compra</button>" if programa["conta"] else "") + "</li>")
    return f"<section><h3>Saúde e segurança</h3><ul class='lista'>{''.join(itens)}</ul></section>"


def _curva(unidade, pontos):
    """Uso do disco nas leituras guardadas. A escala vai de 0 a 100%, para a subida não parecer maior do que é."""
    dias = [date.fromisoformat(d).toordinal() for d, _ in pontos]
    largura = max(dias[-1] - dias[0], 1)
    xy = [(round(100 * (d - dias[0]) / largura, 2), 100 - v) for d, (_, v) in zip(dias, pontos)]
    linha = " ".join(f"{x},{y}" for x, y in xy)
    dicas = _e(json.dumps([[x, f"{_data_br(d)}: {_num(v)}%"] for (x, _), (d, v) in zip(xy, pontos)]))
    return (f"<div class='curva' data-pontos='{dicas}'><svg viewBox='0 0 100 100' preserveAspectRatio='none' role='img' aria-label='Uso do disco {_e(_unidade(unidade))}: de {_num(pontos[0][1])}% para {_num(pontos[-1][1])}%'>"
            f"<polygon class='area' points='0,100 {linha} 100,100'/><line class='limite' x1='0' x2='100' y1='{100 - LIMITE_DISCO_PCT}' y2='{100 - LIMITE_DISCO_PCT}'/><polyline class='traco' pathLength='1' points='{linha}'/></svg>"
            f"<i class='haste' hidden></i><span class='dica' hidden></span><p><span>{_data_br(pontos[0][0])}</span><span>Disco {_e(_unidade(unidade))}, linha em {LIMITE_DISCO_PCT}%</span><span>{_data_br(pontos[-1][0])}</span></p></div>")


def _mudancas(inv):
    historico = inv.get("historico")
    if historico is None:
        return ""
    series = historico.get("serie") or {}
    curva = _curva(*max(series.items(), key=lambda s: s[1][-1][1])) if series else ""  # o disco mais cheio
    itens = [f"<li>Disco {_e(_unidade(u))} passou de {r['de_pct']}% para {r['para_pct']}%<small>últimos {r['dias']} dias</small></li>" for u, r in historico["ritmo"].items() if r["para_pct"] - r["de_pct"] >= 2]
    itens += [f"<li>{_e(m['texto'])}<small>{_data_br(m['data'])}</small></li>" for m in historico["mudancas"][:6]]
    corpo = f"<ul class='lista mudou'>{''.join(itens)}</ul>" if itens else "<p>Nada desde a primeira leitura. Memória, discos e programas que mudarem aparecem aqui.</p>"
    return f"<section><h3>O que mudou</h3>{curva}{corpo}</section>"


def _pilha(inv, programa):
    """O computador montado: uma peça por componente, da cor da situação dela."""
    h, m, drivers, saude = inv["hardware"], inv["maquina"], inv["drivers"], inv.get("saude") or {}
    total, conferido, pecas = contar(drivers), drivers["verificacao"] == "ok", []

    def peca(desenho, nome, texto, valor, nivel="", vista="", pct=None):
        pecas.append((desenho, nome, texto, valor, nivel, vista, pct))
    peca("processador", "Processador", m["processador"] or h["processador"], f"{h['nucleos_logicos']} núcleos")
    pouca = h["memoria_total_gb"] < LIMITE_MEMORIA_GB
    peca("memoria", "Memória", f"{_num(h['memoria_em_uso_pct'])}% em uso agora" + (". É pouca para o Windows de hoje" if pouca else ""), f"{_num(h['memoria_total_gb'])} GB", "critico" if pouca else "", "", h["memoria_em_uso_pct"])
    falhas = {"falha", "atencao"} & {d["situacao"] for d in saude.get("discos", [])}
    for n, d in enumerate(inv["discos"][:4]):
        nivel = nivel_de_uso(d["uso_pct"])
        texto = f"{_num(d['livre_gb'])} GB livres de {_num(d['total_gb'])} GB" + (". O disco dá sinal de falha" if falhas and not n else "")
        peca("discos", f"Disco {_unidade(d['unidade'])}", texto, f"{_num(d['uso_pct'])}%", "critico" if falhas and not n else "" if nivel == "ok" else nivel, "discos", d["uso_pct"])
    if saude.get("bateria"):
        nivel = bateria.nivel(saude["bateria"])
        peca("bateria", "Bateria", "da capacidade original", f"{saude['bateria']['pct']}%", "" if nivel == "ok" else nivel, "", saude["bateria"]["pct"])
    n_problema, n_novos = total["problema"], total["com_atualizacao"]
    if not drivers["lista"]:
        peca("drivers", "Drivers", "O Windows não informou", "?", "semdado", "drivers")
    else:
        texto = (f"{_quantos(n_problema, 'aparelho com problema', 'aparelhos com problema')}. " if n_problema else "") + (
            _quantos(n_novos, "driver para atualizar", "drivers para atualizar") if conferido and n_novos else "Em dia" if conferido and not n_problema else "" if conferido else "Sem conferir no Windows Update")
        peca("drivers", "Drivers", texto, str(n_problema + n_novos) if n_problema + n_novos else "✓" if conferido else "?", "critico" if n_problema else "atencao" if n_novos else "" if conferido else "semdado", "drivers")
    if saude.get("lida"):
        achados = dict(problemas_de_saude(saude))
        antivirus = saude["antivirus"][0] if saude.get("antivirus") else None
        texto = f"{antivirus['nome']} {'ligado' if antivirus['ligado'] else 'desligado'}" if antivirus else "O Windows não informou o antivírus"
        nivel = "critico" if "antivirus" in achados else "atencao" if "windows" in achados else "" if antivirus else "semdado"
        peca("protecao", "Proteção", texto + (". Windows sem atualizar" if "windows" in achados else ""), "✓" if not nivel else "?" if nivel == "semdado" else _quantos(dias_sem_atualizar(saude), "dia", "dias") if nivel == "atencao" else "!", nivel)
    peca("programas", "Programas", "instalados", str(len(inv["programas"])), "", "programas")
    cores = {"critico": "var(--vermelho)", "atencao": "var(--laranja)", "semdado": "var(--neutro)"}
    html_ = ""
    for n, (desenho, nome, texto, valor, nivel, vista, pct) in enumerate(pecas):
        marca = {"critico": "com problema", "atencao": "pede atenção", "semdado": "sem informação"}.get(nivel, "")
        nivel_html = f"<i class='nivel'><i style='width:{min(pct, 100)}%'></i></i>" if pct is not None else ""
        tag, abre = ("button", f" data-vista='{vista}' title='Abrir {nome if vista != 'discos' else 'Discos'}'") if vista else ("div", "")
        html_ += (f"<{tag} class='tijolo {nivel}' style='--n:{n};--de:{len(pecas)}'{abre}>{icone(desenho)}<b>{_e(nome)}</b><span>{_e(texto)}{f'<span class=so-leitor>, {marca}</span>' if marca else ''}</span>"
                  f"<strong>{_e(valor)}</strong>{nivel_html}</{tag}>")
    return (f"<div><div class='pilha' style='--topo-da-pilha:{cores.get(pecas[0][4], 'var(--barra)')};--de:{len(pecas)}'>{html_}</div>"
            f"<div class='base'><b>{_e(m['fabricante'])} {_e(m['modelo'])}</b>{_e(m['tipo'])}, nº de série {_e(m['serie'] or 'não informado')}</div></div>")


def _resolver(texto, programa):
    """O botão que leva direto à solução de um aviso."""
    if texto.startswith("Disco") and ("% de uso" in texto or "sem espaço" in texto):
        return _abrir("espaco", "Liberar espaço", "ms-settings:storagesense", programa)
    if "Windows sem atualizar" in texto:
        return _abrir("atualizar", "Windows Update", "ms-settings:windowsupdate", programa)
    if "ntivírus" in texto:
        return _abrir("seguranca", "Segurança do Windows", "windowsdefender:", programa)
    return "<button class='btn claro mini' data-vista='drivers'>Ver driver</button>" if texto.startswith("Driver") else ""


def _painel(inv, programa=None):
    s, h, drivers = inv["sistema"], inv["hardware"], inv["drivers"]
    avisos = alertas(inv) + _previsoes(inv)
    vencendo = garantia_acabando(programa["este"]) if programa else ""
    if vencendo:
        avisos.append(vencendo)
    conferido = drivers["verificacao"] == "ok"
    itens = [f"<li><span class='ponto critico'></span><span>{_e(a)}</span>{_resolver(a, programa)}</li>" for a in avisos]
    if not conferido:
        itens.append(f"<li><span class='ponto atencao'></span><span>{_e(drivers['mensagem'])}</span></li>")
    if not itens:
        itens = ["<li><span class='ponto ok'></span><span>Tudo certo nesta máquina.</span></li>"]
    titulo = f"<b>{len(avisos)}</b> {'ponto' if len(avisos) == 1 else 'pontos'} de atenção" if avisos else "Nenhum alerta"
    pedir = f"<button class='btn' data-ajuda='{_e('. '.join(avisos))}'>Pedir ajuda com isso</button>" if programa and avisos else ""

    ips = ", ".join(f"{p['ip']} ({p['placa']})" for p in inv["rede"]) or "sem rede"
    maquina = inv["maquina"]
    ficha = [
        ("Hostname", s["maquina"]), ("Modelo", f"{maquina['fabricante']} {maquina['modelo']}"),
        ("Tipo", maquina["tipo"]), ("Nº de série", maquina["serie"] or "não informado"),
        ("Sistema", f"{s['sistema']} {s['versao']}"), ("Build", s["build"]),
        ("Processador", maquina["processador"] or h["processador"]), ("Núcleos", f"{h['nucleos_logicos']} lógicos"),
        ("Usuário", s["usuario"]), ("Rede", ips), ("Ligado desde", s["ligado_desde"]),
    ]
    if drivers.get("placa"):
        ficha.insert(6, ("Placa-mãe", drivers["placa"]))
    ficha_html = "".join(f"<dt>{_e(a)}</dt><dd>{_e(b)}</dd>" for a, b in ficha)
    return f"""<div class='quem'><h1>{_e(s['maquina'])}</h1><p>{_e(s['sistema'])} {_e(s['versao'])}, usuário {_e(s['usuario'])}. Lido em {_e(inv['coletado_em'])}</p></div>
<div class='montada'>{_pilha(inv, programa)}<section class='resolver'><h2>{titulo}</h2><ul class='lista'>{''.join(itens)}</ul>{pedir}<p class='recado' role='status'></p></section></div>
<div class='folha'>{_saude(inv, programa)}{_mudancas(inv)}<section><h3>Ficha da máquina</h3><dl>{ficha_html}</dl></section></div>"""


# ---------- Drivers ----------

SITUACOES = {"problema": "Com problema", "desatualizado": "Desatualizado", "conferir": "Conferir", "antigo": "Antigo", "ok": "Em dia"}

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
    if programa and d.get("uid"):
        nome = _e(d["dispositivo"])
        botoes += f"<button class='btn mini instalar-driver' data-uid='{_e(d['uid'])}' data-nome='{nome}'>Baixar e instalar</button>"
    quem = do_aparelho(d)
    if quem:
        botoes += f"<a class='btn claro mini' href='{FERRAMENTAS[quem]['site']}' target='_blank' rel='noopener'>Site do fabricante</a>"
    codigo = d.get("codigo_hardware", "")
    if d["situacao"] == "problema" and "\\" in codigo:
        botoes += f"<a class='btn claro mini' href='{_e(catalogo_microsoft(codigo))}' target='_blank' rel='noopener'>Catálogo da Microsoft</a>"
    return f"<div class='linha acoes-driver'>{botoes}</div>" if botoes else ""


def _direto_do_fabricante(inv, programa):
    """Ferramentas oficiais que acham e instalam o driver mais novo deste computador."""
    itens = ""
    for f in sugerir(inv["maquina"], inv["drivers"]):
        aparelhos = ", ".join(f["aparelhos"][:3]) + (f" e mais {len(f['aparelhos']) - 3}" if len(f["aparelhos"]) > 3 else "")
        site = f"<a class='btn {'claro ' if programa and f.get('pacote') else ''}mini' href='{f['site']}' target='_blank' rel='noopener'>Abrir site oficial</a>"
        botao = (f"<button class='btn mini ferramenta' data-id='{f['id']}' data-nome='{_e(f['nome'])}'>Baixar e instalar</button>"
                 if programa and f.get("pacote") else "")
        itens += (f"<li><div><b>{_e(f['nome'])}</b><small>Para: {_e(aparelhos)}</small></div>"
                  f"<div class='linha'>{botao}{site}</div></li>")
    if not itens:
        return ""
    return ("<section class='cartao'><h3>Direto do fabricante</h3><p>As ferramentas e páginas oficiais têm o driver mais novo, "
            f"mesmo quando ele ainda não chegou ao Windows Update.</p><ul class='lista fabricantes'>{itens}</ul>"
            "<p class='recado' id='r-ferramenta' role='status'></p></section>")


def _peca(d, programa=None):
    if d["versao_nova"] or d["data_nova"]:
        corpo = (f"<div class='troca'><div><small>Instalada</small><b>{_instalada(d)}</b></div>"
                 f"{icone('seta')}<div><small>Disponível</small><b>{_versao(d['versao_nova'], d['data_nova'])}</b></div></div>")
    else:
        corpo = "<p>O Windows Update não ofereceu driver para este aparelho. Tente o fabricante ou o catálogo da Microsoft.</p>"
    detalhe = f"<p>{_e(d['detalhe'])}</p>" if d["detalhe"] else ""
    return (f"<article class='peca cartao s-t-{d['situacao']}'><span class='etiqueta s-{d['situacao']}'>"
            f"{SITUACOES[d['situacao']]}</span><h2>{_e(d['dispositivo'])}{_codigo(d) if d['situacao'] == 'problema' else ''}</h2>{detalhe}{corpo}{_botoes_driver(d, programa)}</article>")


def _etiqueta(situacao, conferido):
    """Sem consulta ao Windows Update não dá para afirmar que o driver está em dia."""
    if situacao == "ok" and not conferido:
        return "<span class='etiqueta'>Não verificado</span>"
    return f"<span class='etiqueta s-{situacao}'>{SITUACOES[situacao]}</span>"


def _linha_driver(d, conferido):
    site = FERRAMENTAS.get(do_aparelho(d), {}).get("site") if "microsoft" not in d["fabricante"].lower() else ""
    fabricante = f"<a href='{site}' target='_blank' rel='noopener'>{_e(d['fabricante'])}</a>" if site else _e(d["fabricante"])
    nova = _versao(d["versao_nova"], d["data_nova"]) if d["versao_nova"] or d["data_nova"] else ""
    return (f"<tr data-situacao='{d['situacao']}'><td>{_etiqueta(d['situacao'], conferido)}</td>"
            f"<td>{_e(d['dispositivo'])}{_codigo(d) if d['situacao'] in ('problema', 'conferir') else ''}</td><td>{fabricante}</td>"
            f"<td class='fixo'>{_instalada(d)}</td><td class='fixo'>{nova}</td></tr>")


def _drivers(inv, programa=None):
    drivers = inv["drivers"]
    total = contar(drivers)
    conferido = drivers["verificacao"] == "ok"
    instala = programa if programa and not programa["loja"] else None  # a versão da loja não instala drivers
    partes = [_topo("Drivers", "Comparação dos drivers instalados com o que o Windows Update oferece para esta máquina.")]
    instalaveis = [d for d in drivers["lista"] if d.get("uid")] if instala else []
    if programa and drivers["verificacao"] != "consultando":
        nomes = _e("|".join(d["dispositivo"] for d in instalaveis))
        todos = (f"<button class='btn instalar-driver' data-uid='{_e(','.join(d['uid'] for d in instalaveis))}' data-nome='{nomes}'>"
                 f"{icone('baixar')}Instalar todos pelo Windows Update ({len(instalaveis)})</button>" if instalaveis else "")
        partes.append(f"<div class='linha'>{todos}<button class='btn claro' id='verificar-drivers'>Verificar de novo</button></div>")
    if drivers["verificacao"] == "consultando":
        partes.append(f"<div class='aviso' id='consultando'>{icone('atualizar')}<span>Consultando o Windows Update, o que pode levar "
                      "alguns minutos. Você já pode usar o programa: esta tela se atualiza sozinha.</span></div>")
    elif not conferido:
        partes.append(f"<div class='aviso duvida'>{icone('alerta')}<span>{_e(drivers['mensagem'])}"
                      + (" Por isso, os drivers abaixo podem ter atualização que não aparece aqui." if drivers["lista"] else "")
                      + "</span></div>")
    elif not total["com_atualizacao"] and not total["problema"] and not total["conferir"]:
        partes.append(f"<div class='aviso bom'>{icone('certo')}<span>O Windows Update não tem driver mais novo "
                      "para esta máquina e nenhum aparelho está com erro.</span></div>")

    pendentes = [d for d in drivers["lista"] if d["situacao"] in ("problema", "desatualizado", "conferir")]
    placa = drivers.get("placa") or drivers.get("modelo")
    if total["problema"] and placa:
        partes.append(f"<div class='aviso'>{icone('drivers')}<span>Para achar os drivers que faltam, procure por "
                      f"<b>{_e(placa)}</b> no site do fabricante. Comece pelo pacote de chipset, que costuma resolver "
                      "o Controlador de barramento SM e outros aparelhos sem nome.</span></div>")
    if pendentes:
        partes.append("<div class='pecas'>" + "".join(_peca(d, instala) for d in pendentes) + "</div>")
    partes.append(_direto_do_fabricante(inv, instala))
    if total["com_atualizacao"] and not instala:
        partes.append("""<section class='cartao'><h3>Como atualizar</h3><ol class='passos'>
<li>Nesta máquina, abra <b>Configurações &gt; Windows Update &gt; Opções avançadas &gt; Atualizações opcionais</b>.</li>
<li>Abra <b>Atualizações de driver</b>, marque os que aparecem acima como <b>Desatualizado</b> e clique em <b>Baixar e instalar</b>.</li>
<li>Reinicie o computador e rode o inventário de novo para conferir.</li></ol>
<a class='btn' href='ms-settings:windowsupdate-optionalupdates'>Abrir atualizações opcionais</a></section>""")
    if drivers["lista"]:
        chips = "<button class='chip' data-situacao='' aria-pressed='true'>Todos</button>" + "".join(
            f"<button class='chip' data-situacao='{k}' aria-pressed='false'>{v if conferido or k != 'ok' else 'Não verificado'} ({total[k]})</button>"
            for k, v in SITUACOES.items() if total[k])
        partes.append(_tabela("driver", ["Situação", "Aparelho", "Fabricante", "Instalada", "Disponível"],
                              "".join(_linha_driver(d, conferido) for d in drivers["lista"]), chips))
        partes.append("<p>Os drivers da Microsoft costumam mostrar a data 21/06/2006. Isso é padrão do Windows, "
                      "não quer dizer que estão velhos.</p>")
    if total["antigo"]:
        partes.append("<p><b>Antigo</b> não é erro: é um driver de vídeo, som, rede ou armazenamento com mais de 3 anos "
                      "e sem versão nova no Windows Update. Vale conferir no site do fabricante.</p>")
    return "".join(partes)


def _tabela(nome, colunas, corpo, chips=""):
    cabecalho = "".join(f"<th>{c}</th>" for c in colunas)
    return (f"<div class='filtravel'><div class='ferramentas'><input class='busca' type='search' "
            f"placeholder='Buscar {nome}' aria-label='Buscar {nome}'>{chips}</div>"
            f"<div class='cartao tabela' style='margin-top:14px'><table><thead><tr>{cabecalho}</tr></thead>"
            f"<tbody>{corpo}</tbody></table><p class='nada' hidden>Nenhum {nome} encontrado com esse filtro.</p></div></div>")


# ---------- Discos e programas ----------

def _espaco(programa):
    """Só com o programa aberto: medir e limpar precisa dele."""
    if not programa:
        return ""
    return """<section class='cartao'><h3>O que ocupa espaço</h3><p style='margin-top:0'>Mede as suas pastas, os programas e o Windows. Pode levar alguns minutos.</p>
<div class='linha'><button class='btn' id='medir'>Medir agora</button><button class='btn claro' id='limpar' hidden></button><button class='btn claro' id='lixeira' hidden></button></div>
<p class='recado' id='r-espaco' role='status'></p><div id='espaco' hidden><ul class='lista' id='e-pastas'></ul><h3 style='margin-top:22px'>Maiores arquivos</h3><ul class='lista fabricantes' id='e-maiores'></ul></div></section>"""


def _parede(pct, unidade):
    """O disco como uma parede de 100 peças: cada uma é 1% do espaço. Enche de baixo para cima."""
    cheias = max(0, min(100, round(pct)))
    pecas = "".join(f"<i style='--l:{4 - n // 20};--c:{n % 20}'{' class=vaga' if (4 - n // 20) * 20 + n % 20 >= cheias else ''}></i>" for n in range(100))
    return f"<div class='parede {nivel_de_uso(pct)}' role='img' aria-label='Disco {_e(_unidade(unidade))}: {_num(pct)}% usado'>{pecas}</div>"


def _discos(inv, programa=None):
    topo = _topo("Discos", f"Cada peça é 1% do espaço. A partir de {LIMITE_DISCO_PCT}% o disco vira alerta.")
    if not inv["discos"]:
        return topo + "<p>Nenhum disco encontrado.</p>"
    historico = inv.get("historico") or {}
    series, ritmos = historico.get("serie") or {}, historico.get("ritmo") or {}

    def disco(d):
        ritmo = ritmos.get(d["unidade"])
        frase = (f"Encheu {ritmo['encheu_gb']} GB em {ritmo['dias']} dias. Nesse ritmo, fica sem espaço em cerca de {_quantos(ritmo['faltam'], 'dia', 'dias')}." if ritmo and ritmo["faltam"] <= 365
                 else "Sem subida que preocupe nas últimas semanas." if d["unidade"] in series else "O ritmo aparece aqui depois de alguns dias de leituras.")
        curva = _curva(d["unidade"], series[d["unidade"]]) if d["unidade"] in series else ""
        return (f"<section class='disco'><div class='quanto'><h2>{_e(d['unidade'])}</h2><strong>{_num(d['uso_pct'])}%<small>usado</small></strong><p>{_num(d['livre_gb'])} GB livres de {_num(d['total_gb'])} GB</p></div>"
                f"{_parede(d['uso_pct'], d['unidade'])}<div class='ritmo'>{curva}<p>{frase}</p></div></section>")
    return topo + "<div class='discos'>" + "".join(map(disco, inv["discos"])) + "</div>" + _espaco(programa)


def _programas(inv, programa=None):
    topo = _topo("Programas", f"{len(inv['programas'])} programas instalados.")
    if not inv["programas"]:
        return topo + "<p>Lista de programas disponível só no Windows.</p>"
    daqui = _tabela("programa", ["Nome", "Versão", "Fabricante"], "".join(
        f"<tr><td>{_e(p['nome'])}</td><td>{_e(p['versao'])}</td><td>{_e(p['fabricante'])}</td></tr>"
        for p in inv["programas"]))
    if not programa or not programa["conta"]:
        return topo + daqui
    return topo + ("<div class='linha' id='de-quem'><button class='chip' data-parte='p-daqui' aria-pressed='true'>Esta máquina</button><button class='chip' data-parte='p-equipe' aria-pressed='false'>Programas da equipe</button></div>"
                   f"<div id='p-daqui'>{daqui}</div><div id='p-equipe' hidden><p>Lendo a lista dos computadores...</p></div>")


def _janelas(inv):
    """Janelas dos botões Atualizar e Enviar relatório, e as novidades depois de atualizar."""
    novidades = ""
    if inv.get("atualizado_de"):
        itens = "".join(f"<li>{_e(n)}</li>" for n in NOVIDADES)
        novidades = (f"<dialog id='d-novidades'><h2>Atualizado para a versão {__version__}</h2><p>Você estava na {_e(inv['atualizado_de'])}. "
                     f"O que mudou:</p><ul>{itens}</ul><div class='botoes'><button class='btn' data-fechar>Continuar</button></div></dialog>")
    return f"""<dialog id="d-atualizar"><h2>Atualizar o programa</h2><p>Versão instalada: <b>{__version__}</b></p>
<p id="t-atualizar" role="status"></p><div class="barra" id="barra-atualizar" hidden><i class="ok" style="width:0"></i></div>
<div class="botoes"><button class="btn claro" data-fechar>Fechar</button><button class="btn" id="instalar" hidden>Atualizar agora</button></div></dialog>
<dialog id="d-relatorio"><h2>Enviar relatório</h2><div id="form-relatorio"><label for="descricao">O que aconteceu?</label>
<textarea id="descricao" maxlength="1500" placeholder="Ex.: o driver de vídeo aparece como desatualizado, mas acabei de atualizar"></textarea>
<p style="margin-top:12px">O relatório fica <b>público</b> no GitHub do projeto e pede uma conta do GitHub. Vão junto o modelo da placa-mãe, a versão do Windows
e os drivers pendentes. Nome do computador, usuário e IP não vão.</p></div>
<p id="t-relatorio" role="status"></p><img id="foto" alt="Print que será enviado" hidden>
<div class="botoes"><button class="btn claro" data-fechar>Fechar</button><button class="btn" id="enviar">Continuar no GitHub</button></div></dialog>{novidades}"""


def _janela_drivers():
    return """<dialog id="d-drivers"><h2 id="drv-titulo">Instalar drivers</h2><div id="drv-pergunta"><ul id="drv-lista"></ul>
<p>O programa tenta criar um ponto de restauração antes. O Windows vai pedir permissão de administrador. Durante a instalação a tela pode
piscar e a rede pode cair por alguns segundos, então salve o que estiver aberto.</p></div>
<p id="drv-situacao" role="status"></p><ul class="lista" id="drv-feitos"></ul>
<div class="botoes" style="margin-top:16px"><button class="btn claro" id="drv-fechar">Cancelar</button><button class="btn claro" id="drv-reiniciar" hidden>Reiniciar o computador</button>
<button class="btn" id="drv-instalar">Instalar</button></div></dialog>"""


def _janela_avaliar():
    notas = "".join(f"<label class='chip nota'><input type='radio' name='nota' value='{n}'>{n}</label>" for n in range(1, 6))
    return f"""<dialog id="d-avaliar"><h2 id="av-titulo"></h2><form id="form-avaliar"><div id="av-notas"><p>De 1, muito ruim, a 5, muito bom.</p><div class="linha" style="margin-bottom:14px">{notas}</div></div>
<label><span id="av-rotulo"></span><textarea id="av-comentario" maxlength="1000"></textarea></label><p class="recado" id="r-avaliar" role="alert"></p>
<div class="botoes"><button type="button" class="btn claro" data-fechar>Cancelar</button><button class="btn">Enviar</button></div></form></dialog>"""


def _janelas_do_programa():
    """Excluir uma conta, quem tem um programa e a avaliação do atendimento."""
    return f"""
<dialog id="d-excluir-conta"><h2>Excluir a conta</h2><p id="ec-texto"></p><p class="recado" role="alert"></p><div class="botoes"><button class="btn claro" data-fechar>Cancelar</button><button class="btn" id="ec-sim">Excluir de vez</button></div></dialog>
<dialog id="d-quem"><h2 id="quem-titulo"></h2><ul class="lista mudou" id="quem-lista"></ul><div class="botoes" style="margin-top:16px"><button class="btn claro" data-fechar>Fechar</button></div></dialog>
<dialog id="d-lixeira"><h2>Esvaziar a lixeira</h2><p>Os arquivos que estão nela são apagados de vez e não dá para recuperar.</p><div class="botoes"><button class="btn claro" data-fechar>Cancelar</button><button class="btn" id="lixeira-sim">Esvaziar</button></div></dialog>
{_janela_avaliar()}"""


def _marca():
    return f'<div class="marca">{LOGO}<div><strong>Inventário</strong><span>de máquinas</span></div></div>'


def _menu(abas, acoes):
    """A placa com as abas. Só nas telas do relatório."""
    return (f"""<header class="nav">{_marca()}{abas}{acoes}</header><div class="procurar" role="search">{icone('buscar')}<input id="procura" type="search" placeholder="Procurar" aria-label="Procurar aparelho, programa ou ativo" autocomplete="off">"""
            """<div class="achados" id="achados" hidden></div></div>""")


def _faixa(acoes):
    """Telas soltas (abertura, instalação e painel das máquinas): só a marca."""
    return f'<header class="nav faixa">{_marca()}{acoes}</header>'


def moldura(titulo, meio, corpo, scripts, config=None, acoes="", solta=False):
    """Página completa: barra do topo, cores escolhidas e os scripts. 'solta' não tem barra: o corpo ocupa tudo."""
    config = config or {"cor": "padrao", "modo": ""}
    codigo = "".join(f"<script>{s}</script>\n" for s in scripts)
    if not solta:
        corpo = f"""{_menu(meio, acoes) if meio else _faixa(acoes)}<div class="{'quadro' if meio else ''}"><main>{corpo}</main></div>"""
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
<body>
{corpo}
{codigo}</body>
</html>
"""


def gerar_html(inv, programa=None):
    """Devolve o relatório em HTML como texto.

    'programa' só existe quando a página é aberta pelo programa: traz a configuração
    e os ativos, e liga as abas Ativos e Ajustes. O arquivo salvo não tem essas abas.
    """
    maquina = inv["sistema"]["maquina"]
    total = contar(inv["drivers"])
    pendentes = total["problema"] + total["desatualizado"]
    vistas = [("painel", "Painel", _painel(inv, programa)), ("drivers", "Drivers", _drivers(inv, programa)),
              ("discos", "Discos", _discos(inv, programa)), ("programas", "Programas", _programas(inv, programa))]
    numeros = {"drivers": pendentes}
    if programa:
        from .telas import ajuda, ajustes, ativos
        from .telas_chamados import pagina as pagina_chamados
        from .telas_estoque import avisos, pagina_estoque, pagina_licencas
        numeros.update(zip(("estoque", "licencas"), avisos(programa)))
        numeros["chamados"] = sum(c["status"] != "fechado" for c in programa["fila"]["lista"])
        numeros["ajustes"] = int(not programa["conta"]["email"] or (programa["conta"]["papel"] == "admin" and not programa["envia"]))  # falta o e-mail
        vistas += [("chamados", "Chamados", pagina_chamados(programa)), ("ativos", "Ativos", ativos(programa, inv)), ("estoque", "Estoque", pagina_estoque(programa)), ("licencas", "Licenças", pagina_licencas(programa)), ("ajustes", "Ajustes", ajustes(programa)), ("ajuda", "Pedir ajuda", ajuda(programa, inv))]
    def aba(v, nome):
        return (f"<button class='aba' role='tab' data-vista='{v}' aria-controls='v-{v}' aria-label='{nome}' title='{nome}'>{icone(v)}<span>{nome}</span>"
                + (f"<b>{numeros[v]}</b>" if numeros.get(v) else "") + "</button>")
    grupos = [(maquina, ("painel", "drivers", "discos", "programas", "ajuda")), ("Equipe de TI", ("chamados", "ativos", "estoque", "licencas", "ajustes"))] if programa else [(maquina, ("painel", "drivers", "discos", "programas"))]
    nomes = {v: nome for v, nome, _ in vistas}
    abas = "<i class='encaixe' aria-hidden='true'></i>" + "".join(
        f"<div class='grupo' role='presentation'><span>{_e(titulo)}</span></div>" + "".join(aba(v, nomes[v]) for v in quais) for titulo, quais in grupos)
    secoes = "".join(f"<div class='vista' role='tabpanel' id='v-{v}'>{corpo}</div>" for v, _, corpo in vistas)
    sair = f"""<button class="acao" id="sair-da-conta" title="Sair da conta de {_e(programa['conta']['nome'])}">{icone('sair')}<span>Sair, {_e(programa['conta']['nome'].split(' ')[0])}</span></button>\n""" if programa and programa["conta"] else ""
    acoes = f"""<div class="acoes"><button class="acao" id="b-relatorio" title="Enviar relatório de problema">{icone('enviar')}<span>Enviar relatório</span></button>
<button class="acao" id="b-atualizar"{' hidden' if programa and programa["loja"] else ''} title="Procurar versão nova">{icone('atualizar')}<span>Atualizar</span></button>
<button class="modo" aria-label="Trocar entre modo claro e escuro" title="Modo claro ou escuro">{icone('modo')}<span>Claro ou escuro</span></button>
{sair}<button class="acao" id="recolher" title="Recolher ou abrir o menu" aria-label="Recolher ou abrir o menu">{icone('recolher')}<span>Recolher menu</span></button></div>"""
    rodape = f"{_janelas(inv)}{_janela_drivers() + _janelas_do_programa() if programa else ''}\n<footer>Inventário de Máquinas {__version__}, github.com/harryson012/inventario-de-maquinas</footer>"
    scripts = [SCRIPT_PROGRAMA] * bool(programa) + [SCRIPT, SCRIPT_BOTOES] + [SCRIPT_AJUDA, SCRIPT_CONTAS, SCRIPT_APP] * bool(programa)
    return moldura(f"Inventário de {maquina}", f'<div class="abas" role="tablist">{abas}</div>', secoes, scripts,
                   programa and programa["config"], acoes).replace("</main></div>\n", f"</main>\n{rodape}\n</div>\n", 1)


def salvar_html(inv, caminho):
    Path(caminho).write_text(gerar_html(inv), encoding="utf-8")
