"""Painel HTML com todas as máquinas juntas, a partir da pasta da equipe ou do inventario.csv."""

import csv
from datetime import datetime
from pathlib import Path

from .ativos import DIAS_SEM_CONTATO, dias_sem_contato
from .relatorio import LIMITE_DISCO_PCT, LIMITE_MEMORIA_GB, _barra, _e, _num, _numero, _quantos, _tabela, moldura
from .saude import DIAS_SEM_ATUALIZAR
from .visual import SCRIPT


def _inteiro(texto):
    try:
        return int(float(str(texto).replace(",", ".")))
    except ValueError:
        return None


def _decimal(texto):
    try:
        return float(str(texto).replace(",", "."))
    except ValueError:
        return None


def do_csv(caminho):
    """Uma linha por máquina. O CSV ganha uma linha a cada coleta, então vale a última de cada uma."""
    ultimas = {}
    with Path(caminho).open(newline="", encoding="utf-8-sig") as arquivo:
        for linha in csv.DictReader(arquivo, delimiter=";"):
            linha = {k: (v or "") for k, v in linha.items() if k}
            if not linha.get("maquina"):
                continue
            try:
                quando = datetime.strptime(linha.get("coletado_em", ""), "%d/%m/%Y %H:%M").isoformat(timespec="seconds")
            except ValueError:
                quando = ""
            chave = (linha.get("serie") or linha["maquina"]).lower()
            maquina = {
                "nome": linha["maquina"], "tipo": linha.get("tipo") or "Computador", "modelo": linha.get("modelo") or "",
                "serie": linha.get("serie") or "", "responsavel": linha.get("usuario") or "", "setor": "", "atualizado": quando,
                "origem": "automatico",
                "saude": {
                    "sistema": f"{linha.get('sistema', '')} {linha.get('versao', '')}".strip(), "memoria_gb": _decimal(linha.get("memoria_total_gb")),
                    "disco_livre_gb": _decimal(linha.get("disco_livre_gb")), "disco_uso_pct": _decimal(linha.get("disco_uso_pct")),
                    "drivers_problema": _inteiro(linha.get("drivers_com_problema")),
                    "drivers_atualizar": _inteiro(linha.get("drivers_desatualizados")),
                },
            }
            if chave not in ultimas or quando >= ultimas[chave]["atualizado"]:
                ultimas[chave] = maquina
    return sorted(ultimas.values(), key=lambda m: m["nome"].lower())


def dos_ativos(ativos):
    """Só os computadores que rodam o programa: os outros aparelhos não têm disco nem drivers para mostrar."""
    from . import programas
    from .bateria import RUIM
    try:
        indevidos = programas.indevidos(programas.da_equipe(ativos))
    except (OSError, RuntimeError):
        indevidos = {}

    def extras(a):
        """Avisos só para quem cuida do inventário: não viram chamado sozinhos."""
        nomes, b = indevidos.get(a["id"], []), a["saude"].get("bateria_pct")
        return ([("Programas", "Não deveria estar instalado: " + ", ".join(nomes[:5]))] if nomes else []) + (
            [("Bateria", f"Bateria com {b}% da capacidade original")] if b and b < RUIM else [])
    return [dict(a, modelo=f"{a['fabricante']} {a['modelo']}".strip(), extras=extras(a)) for a in ativos
            if a["origem"] == "automatico" and not a["baixado"]]


def alertas_da_maquina(maquina):
    """Lista de (tipo, texto) do que precisa de atenção."""
    s, avisos = maquina["saude"], []
    if s.get("disco_falha"):
        avisos.append(("Disco falhando", "Saúde do disco: com sinal de falha"))
    if s.get("antivirus_desligado"):
        avisos.append(("Segurança", "Antivírus desligado"))
    if (s.get("disco_uso_pct") or 0) >= LIMITE_DISCO_PCT:
        avisos.append(("Disco cheio", f"Disco com {_num(s['disco_uso_pct'])}% de uso"))
    if s.get("memoria_gb") and s["memoria_gb"] < LIMITE_MEMORIA_GB:
        avisos.append(("Pouca memória", f"Memória de {_num(s['memoria_gb'])} GB"))
    if s.get("drivers_problema"):
        avisos.append(("Drivers", f"Drivers com problema: {s['drivers_problema']}"))
    if s.get("drivers_atualizar"):
        avisos.append(("Drivers", f"Drivers para atualizar: {s['drivers_atualizar']}"))
    if (s.get("windows_dias") or 0) > DIAS_SEM_ATUALIZAR:
        avisos.append(("Segurança", f"Windows sem atualizar há {s['windows_dias']} dias"))
    dias = dias_sem_contato(maquina)
    if dias > DIAS_SEM_CONTATO:
        avisos.append(("Sem contato", f"Sem contato há {dias} dias"))
    return avisos


def _linha(maquina, avisos):
    s = maquina["saude"]
    disco = "-"
    if s.get("disco_uso_pct") is not None:
        disco = _barra(s["disco_uso_pct"]) + f"<small>{_num(s['disco_uso_pct'])}% usado, {_num(s.get('disco_livre_gb') or 0)} GB livres</small>"
    elif s.get("disco_livre_gb") is not None:
        disco = f"{_num(s['disco_livre_gb'])} GB livres"
    memoria = f"{_num(s['memoria_gb'])} GB" if s.get("memoria_gb") else "-"
    lista = "".join(f"<li>{_e(t)}</li>" for _, t in avisos)
    dono = _e(maquina["responsavel"]) + (f"<small>{_e(maquina['setor'])}</small>" if maquina["setor"] else "")
    quando = _e("/".join(reversed(maquina["atualizado"][:10].split("-")))) or "-"
    return (f"<tr data-situacao='{'alerta' if avisos else 'ok'}'><td><b>{_e(maquina['nome'])}</b><small>{_e(maquina['tipo'])}</small></td>"
            f"<td>{_e(maquina['modelo'] or '-')}<small>{_e(maquina['serie'])}</small></td><td>{_e(s.get('sistema') or '-')}</td><td>{dono}</td>"
            f"<td class='fixo'>{memoria}</td><td class='col-disco'>{disco}</td>"
            f"<td>{f'<ul class=avisos>{lista}</ul>' if lista else 'Nenhum'}</td><td class='fixo'>{quando}</td></tr>")


def gerar_painel(maquinas, config=None):
    """Página completa, que também funciona salva em arquivo."""
    avisos = [alertas_da_maquina(m) + m.get("extras", []) for m in maquinas]
    def com(tipo):
        return sum(any(t == tipo for t, _ in a) for a in avisos)
    com_alerta = sum(bool(a) for a in avisos)
    agora = datetime.now().strftime("%d/%m/%Y %H:%M")
    ordem = sorted(range(len(maquinas)), key=lambda n: (-len(avisos[n]), maquinas[n]["nome"].lower()))
    situacao = f"{com_alerta} com alerta" if com_alerta else "nenhuma com alerta"
    paredes = "".join(f"<button type='button' class='maquina{' alerta' if avisos[n] else ''}' style='--n:{k}' data-procurar='{_e(maquinas[n]['nome'])}' title='{_e(maquinas[n]['nome'])}: {_e('; '.join(t for _, t in avisos[n]) or 'nenhum alerta')}'>"
                      f"<b>{_e(maquinas[n]['nome'])}</b><span>{_quantos(len(avisos[n]), 'alerta', 'alertas') if avisos[n] else 'em dia'}</span></button>" for k, n in enumerate(ordem))
    tipos = (("Disco cheio", "com disco cheio"), ("Pouca memória", "com pouca memória"), ("Drivers", "com drivers para resolver"), ("Sem contato", f"sem contato há mais de {DIAS_SEM_CONTATO} dias"))
    corpo = f"""<div class='vista entra' id='v-painel'><div class='vista-topo'><h1>{len(maquinas)} {'máquina' if len(maquinas) == 1 else 'máquinas'}</h1><p>{situacao[:1].upper() + situacao[1:]}. Último dado que cada uma enviou, em {agora}.</p></div>
<div class='paredao'>{paredes}</div>
<section class='numeros'>{''.join(_numero('', 'alerta', com(t), texto) for t, texto in tipos)}</section>"""
    if maquinas:
        chips = (f"<button class='chip' data-situacao='' aria-pressed='true'>Todas ({len(maquinas)})</button>"
                 f"<button class='chip' data-situacao='alerta' aria-pressed='false'>Com alerta ({com_alerta})</button>"
                 f"<button class='chip' data-situacao='ok' aria-pressed='false'>Sem alerta ({len(maquinas) - com_alerta})</button>")
        corpo += _tabela("máquina", ["Nome", "Modelo", "Sistema", "Responsável", "Memória", "Disco", "Alertas", "Último contato"],
                         "".join(_linha(maquinas[n], avisos[n]) for n in ordem), chips)
    else:
        corpo += "<p>Nenhum computador na lista ainda.</p>"
    modo = ("<button class='modo' style='margin-left:auto' aria-label='Trocar entre modo claro e escuro' title='Modo claro ou escuro'>"
            "<svg class='ic' viewBox='0 0 24 24' aria-hidden='true'><circle cx='12' cy='12' r='9'/><path d='M12 3v18a9 9 0 0 0 0-18z' fill='currentColor'/></svg></button>")
    return moldura("Painel das máquinas", "", corpo + "</div>", [SCRIPT], config, modo)
