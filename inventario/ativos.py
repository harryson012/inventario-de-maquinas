"""Lista de ativos: computadores, tablets e celulares, com a contagem por modelo.

Cada ativo é um arquivo .json numa pasta. Se for uma pasta compartilhada, cada
computador grava só o seu arquivo, e todos veem a lista inteira. O número de série
evita contar o mesmo aparelho duas vezes.
"""

import base64
import csv
import hashlib
import io
import re
import uuid
from calendar import monthrange
from collections import Counter
from datetime import date, datetime
from pathlib import Path

from .config import carregar, gravar_json, ler_json, pasta_dados
from .maquina import TIPOS, nome_fabricante, util

MARCA_EQUIPE = "inventario-equipe.json"  # numa pasta com este arquivo, o programa já sabe que ela é a da equipe
TEXTOS = ("nome", "fabricante", "modelo", "serie", "responsavel", "setor", "patrimonio")
DO_USUARIO = ("responsavel", "setor", "patrimonio", "compra", "garantia_meses", "valor")  # a coleta automática nunca apaga estes
DIAS_SEM_CONTATO = 30
AVISO_GARANTIA = 60  # dias antes de vencer


def pasta():
    """Pasta dos ativos: a da equipe, se foi escolhida, ou a deste computador."""
    equipe = carregar()["pasta_equipe"]
    destino = (Path(equipe) if equipe else pasta_dados()) / "ativos"
    if equipe and not Path(equipe).is_dir():
        raise RuntimeError(f"A pasta da equipe não está acessível: {equipe}")
    destino.mkdir(exist_ok=True)
    return destino


def _agora():
    return datetime.now().isoformat(timespec="seconds")


def _codigo(prefixo, *partes):
    return prefixo + hashlib.sha256("|".join(partes).lower().encode()).hexdigest()[:20]


def _data_iso(texto):
    """'02/02/2024' e '2024-02-02 00:00:00' viram '2024-02-02'. O que não é data vira ''."""
    texto = str(texto or "").strip().split(" ")[0].split("T")[0]
    for formato in ("%Y-%m-%d", "%d/%m/%Y", "%d/%m/%y"):
        try:
            data = datetime.strptime(texto, formato).date()
            return data.isoformat() if data.year >= 1990 else ""
        except ValueError:
            pass
    return ""


def fim_da_garantia(ativo, hoje=None):
    """(último dia, dias que faltam), ou None se a compra ou o prazo não foi informado."""
    if not ativo["compra"] or not ativo["garantia_meses"]:
        return None
    compra = date.fromisoformat(ativo["compra"])
    meses = compra.month - 1 + ativo["garantia_meses"]
    ano, mes = compra.year + meses // 12, meses % 12 + 1
    fim = date(ano, mes, min(compra.day, monthrange(ano, mes)[1]))
    return fim, (fim - (hoje or date.today())).days


MAXIMO_ENTREGAS = 50


def _ler_entregas(bruto):
    """Com quem o aparelho já esteve, do mais novo para o mais antigo. O arquivo pode ter vindo de outra máquina."""
    lista = []
    for e in bruto[:MAXIMO_ENTREGAS] if isinstance(bruto, list) else []:
        if isinstance(e, dict) and e.get("pessoa") and _data_iso(e.get("entregue")):
            lista.append({"pessoa": str(e["pessoa"])[:120], "setor": str(e.get("setor") or "")[:120], "entregue": _data_iso(e["entregue"]), "devolvido": _data_iso(e.get("devolvido")),
                          "obs": str(e.get("obs") or "")[:500], "obs_devolucao": str(e.get("obs_devolucao") or "")[:500]})
    return lista


def _limpar(dados):
    """Só os campos conhecidos, com tamanho limitado e nomes padronizados."""
    ativo = {k: " ".join(str(dados.get(k) or "").split())[:120] for k in TEXTOS}
    ativo["fabricante"] = nome_fabricante(ativo["fabricante"])
    ativo["serie"] = util(ativo["serie"])
    ativo["tipo"] = dados.get("tipo") if dados.get("tipo") in TIPOS else "Outro"
    try:
        quantidade = int(float(str(dados.get("quantidade") or 1).replace(",", ".")))
    except (ValueError, OverflowError):
        quantidade = 1
    ativo["compra"] = _data_iso(dados.get("compra"))
    try:
        ativo["garantia_meses"] = max(0, min(int(float(str(dados.get("garantia_meses") or 0).replace(",", "."))), 240))
    except (ValueError, OverflowError):
        ativo["garantia_meses"] = 0
    from .estoque import dinheiro
    try:
        ativo["valor"] = dinheiro(dados.get("valor"))
    except ValueError:
        ativo["valor"] = 0.0
    # Com número de série só pode ser um aparelho.
    ativo["quantidade"] = 1 if ativo["serie"] else max(1, min(quantidade, 100000))
    return ativo


def _chave_serie(ativo):
    return re.sub(r"[\s-]", "", str(ativo.get("serie") or "")).lower()


# ---------- ler e gravar ----------

def ler_todos():
    """Todos os ativos da pasta, sem repetir aparelho com o mesmo número de série."""
    unicos = {}
    for arquivo in sorted(pasta().glob("*.json")):
        bruto = ler_json(arquivo)
        if not bruto.get("modelo"):
            continue
        ativo = _limpar(bruto)
        ativo.update(id=arquivo.stem, origem="automatico" if bruto.get("origem") == "automatico" else "manual",
                     atualizado=str(bruto.get("atualizado") or ""), baixado=bool(bruto.get("baixado")),
                     detalhes=str(bruto.get("detalhes") or "")[:200], saude=_ler_saude(bruto.get("saude")), entregas=_ler_entregas(bruto.get("entregas")))
        chave = _chave_serie(ativo) or ativo["id"]
        outro = unicos.get(chave)
        if outro:
            # O coletado no próprio computador vale mais; o outro completa o que faltar.
            melhor, resto = sorted((ativo, outro), key=lambda a: (a["origem"] != "automatico", a["baixado"]))
            ativo = dict(melhor, **{k: melhor[k] or resto[k] for k in (*TEXTOS, "compra", "garantia_meses", "valor")})
        unicos[chave] = ativo
    return sorted(unicos.values(), key=lambda a: (TIPOS.index(a["tipo"]), a["fabricante"].lower(),
                                                  a["modelo"].lower(), a["nome"].lower()))


NOMES_SAUDE = ("nomes_problema", "nomes_atualizar")
MAXIMO_NOMES = 8
NUMEROS_SAUDE = ("memoria_gb", "disco_uso_pct", "disco_livre_gb", "drivers_problema", "drivers_atualizar",
                 "disco_falha", "antivirus_desligado", "windows_dias", "disco_hd", "bateria_pct", "bateria_ciclos")


def _ler_saude(bruto):
    """Situação do computador, só com números de verdade: o arquivo pode ter vindo de outra máquina."""
    bruto = bruto if isinstance(bruto, dict) else {}
    saude = {k: bruto[k] if isinstance(bruto.get(k), (int, float)) and not isinstance(bruto[k], bool) else None for k in NUMEROS_SAUDE}
    nomes = {k: [str(n)[:120] for n in bruto[k][:MAXIMO_NOMES]] if isinstance(bruto.get(k), list) else [] for k in NOMES_SAUDE}
    return dict(saude, sistema=str(bruto.get("sistema") or "")[:80], **nomes)


def _saude(inv, antes):
    """Resumo para o painel das máquinas. Sem consulta ao Windows Update, mantém o último número conhecido."""
    from .drivers import contar
    from .saude import dias_sem_atualizar, problemas as problemas_de_saude
    disco = max(inv["discos"], key=lambda d: d["uso_pct"], default={})
    drivers = inv.get("drivers") or {"lista": [], "verificacao": "pulada"}
    total = contar(drivers)
    com_erro = [f"{d['dispositivo']} ({d['detalhe']})" for d in drivers["lista"] if d["situacao"] == "problema"]
    velhos = [f"{d['dispositivo']} (nova: {d['versao_nova'] or d['data_nova']})" for d in drivers["lista"] if d["tem_atualizacao"]]
    seguranca = inv.get("saude") or {}
    if seguranca.get("lida"):
        achados = {codigo for codigo, _ in problemas_de_saude(seguranca)}
        nova = {"disco_falha": int("disco_falha" in achados), "antivirus_desligado": int("antivirus" in achados), "windows_dias": dias_sem_atualizar(seguranca),
                "disco_hd": int(bool(seguranca["discos"]) and all(d["tipo"] == "HD" for d in seguranca["discos"]))}
    else:
        nova = {k: antes.get(k) for k in ("disco_falha", "antivirus_desligado", "windows_dias", "disco_hd")}
    bateria = seguranca.get("bateria") or {"pct": antes.get("bateria_pct"), "ciclos": antes.get("bateria_ciclos")}
    return {
        **nova, "bateria_pct": bateria["pct"], "bateria_ciclos": bateria["ciclos"],
        "nomes_problema": com_erro[:MAXIMO_NOMES] if drivers["lista"] else antes.get("nomes_problema", []),
        "nomes_atualizar": velhos[:MAXIMO_NOMES] if drivers["verificacao"] == "ok" else antes.get("nomes_atualizar", []),
        "sistema": f"{inv['sistema']['sistema']} {inv['sistema']['versao']}", "memoria_gb": inv["hardware"]["memoria_total_gb"],
        "disco_uso_pct": disco.get("uso_pct"), "disco_livre_gb": disco.get("livre_gb"),
        "drivers_problema": total["problema"] if drivers["lista"] else antes.get("drivers_problema"),
        "drivers_atualizar": total["com_atualizacao"] if drivers["verificacao"] == "ok" else antes.get("drivers_atualizar"),
    }


def codigo_deste(inv):
    """Nome do arquivo deste computador na pasta de ativos."""
    return _codigo("pc-", inv["maquina"]["serie"] or inv["maquina"]["uuid"] or inv["sistema"]["maquina"])


def registrar_este_computador(inv):
    """Grava ou atualiza o arquivo deste computador. O nome é sempre o hostname."""
    maquina, sistema, hardware = inv["maquina"], inv["sistema"], inv["hardware"]
    arquivo = pasta() / f"{codigo_deste(inv)}.json"
    antes = ler_json(arquivo)
    ativo = _limpar(dict(maquina, nome=sistema["maquina"], responsavel=sistema["usuario"]))
    for campo in DO_USUARIO:
        ativo[campo] = antes.get(campo) or ativo[campo]
    if antes.get("entregas"):
        ativo["entregas"] = antes["entregas"]
    if antes.get("tipo_corrigido"):
        ativo.update(tipo=antes["tipo"], tipo_corrigido=True)
    ativo.update(
        origem="automatico", atualizado=_agora(), baixado=False, saude=_saude(inv, _ler_saude(antes.get("saude"))),
        detalhes=f"{sistema['sistema']} {sistema['versao']}, {maquina['processador'] or hardware['processador']}, "
                 + f"{hardware['memoria_total_gb']:g} GB".replace(".", ","))
    gravar_json(arquivo, ativo)
    from . import programas
    programas.registrar(inv)
    return ativo


def _arquivo_existente(codigo):
    if not re.fullmatch(r"[a-z]{1,3}-[0-9a-f]{8,40}", str(codigo)):
        raise ValueError("ativo inválido")
    arquivo = pasta() / f"{codigo}.json"
    if not arquivo.is_file():
        raise ValueError("este ativo não existe mais")
    return arquivo


def salvar_ativo(dados):
    """Cadastra um ativo ou muda um que já existe."""
    ativo = _limpar(dados)
    if not ativo["modelo"]:
        raise ValueError("preencha o modelo")
    codigo = dados.get("id")
    if codigo:
        arquivo = _arquivo_existente(codigo)
        antes = ler_json(arquivo)
        if antes.get("origem") == "automatico":
            # O modelo, a série e o nome vêm do próprio computador; aqui só muda o que é da empresa.
            novo = dict(antes, **{k: ativo[k] for k in DO_USUARIO})
            if ativo["tipo"] != antes.get("tipo"):
                novo.update(tipo=ativo["tipo"], tipo_corrigido=True)
            return gravar_json(arquivo, novo)
        ativo = dict(antes, **ativo)
    else:
        arquivo = pasta() / f"m-{uuid.uuid4().hex}.json"
    if _chave_serie(ativo):
        for outro in ler_todos():
            if _chave_serie(outro) == _chave_serie(ativo) and outro["id"] != arquivo.stem:
                raise ValueError(f"já existe um ativo com esse número de série: {outro['modelo']} {outro['nome']}".strip())
    ativo.update(origem="manual", atualizado=_agora(), baixado=bool(ativo.get("baixado")))
    gravar_json(arquivo, ativo)


def entregar(codigo, dados):
    """Anota quem recebeu o aparelho. Se ele estava com alguém, a devolução entra na mesma data."""
    arquivo = _arquivo_existente(codigo)
    pessoa, setor = (" ".join(str(dados.get(k) or "").split())[:120] for k in ("pessoa", "setor"))
    quando = _data_iso(dados.get("data")) or date.today().isoformat()
    if len(pessoa) < 2:
        raise ValueError("escreva quem recebeu")
    if quando > date.today().isoformat():
        raise ValueError("a data não pode ser no futuro")
    antes = ler_json(arquivo)
    entregas = _ler_entregas(antes.get("entregas"))
    if entregas and quando < entregas[0]["entregue"]:
        raise ValueError("a data é anterior à última entrega")
    if entregas and not entregas[0]["devolvido"]:
        entregas[0]["devolvido"] = quando
    entregas.insert(0, {"pessoa": pessoa, "setor": setor, "entregue": quando, "devolvido": "", "obs": str(dados.get("obs") or "").strip()[:500], "obs_devolucao": ""})
    gravar_json(arquivo, dict(antes, responsavel=pessoa, setor=setor, entregas=entregas[:MAXIMO_ENTREGAS]))


def devolver(codigo, dados):
    arquivo = _arquivo_existente(codigo)
    antes = ler_json(arquivo)
    entregas = _ler_entregas(antes.get("entregas"))
    if not entregas or entregas[0]["devolvido"]:
        raise ValueError("este aparelho não está com ninguém")
    quando = _data_iso(dados.get("data")) or date.today().isoformat()
    if not entregas[0]["entregue"] <= quando <= date.today().isoformat():
        raise ValueError("a data da devolução precisa ficar entre a entrega e hoje")
    entregas[0].update(devolvido=quando, obs_devolucao=str(dados.get("obs") or "").strip()[:500])
    gravar_json(arquivo, dict(antes, responsavel="", setor="", entregas=entregas))


def buscar_entrega(codigo, posicao):
    """(ativo, entrega) para o termo."""
    ativo = next((a for a in ler_todos() if a["id"] == codigo), None)
    if not ativo or not 0 <= posicao < len(ativo["entregas"]):
        raise ValueError("essa entrega não existe mais")
    return ativo, ativo["entregas"][posicao]


def dar_baixa(codigo, baixado=True):
    """Tira da contagem sem apagar o histórico."""
    arquivo = _arquivo_existente(codigo)
    gravar_json(arquivo, dict(ler_json(arquivo), baixado=bool(baixado)))


# ---------- contagem ----------

def contagem(ativos):
    """{'total', 'tipos': {tipo: n}, 'modelos': [{tipo, fabricante, modelo, quantidade}]}, sem os baixados."""
    tipos, modelos, nomes = Counter(), Counter(), {}
    for a in ativos:
        if a["baixado"]:
            continue
        modelo = a["modelo"]
        if a["fabricante"] and modelo.lower().startswith(a["fabricante"].lower() + " "):
            modelo = modelo[len(a["fabricante"]) + 1:]  # 'Dell OptiPlex 3080' e 'OptiPlex 3080' são o mesmo
        chave = (a["tipo"], a["fabricante"].lower(), modelo.lower())
        nomes.setdefault(chave, (a["fabricante"], modelo))
        tipos[a["tipo"]] += a["quantidade"]
        modelos[chave] += a["quantidade"]
    lista = [{"tipo": c[0], "fabricante": nomes[c][0], "modelo": nomes[c][1], "quantidade": n} for c, n in modelos.items()]
    lista.sort(key=lambda m: (TIPOS.index(m["tipo"]), -m["quantidade"], m["fabricante"].lower(), m["modelo"].lower()))
    return {"total": sum(tipos.values()), "tipos": {t: tipos[t] for t in TIPOS if tipos[t]}, "modelos": lista}


def dias_sem_contato(ativo):
    """Dias desde a última coleta de um computador, ou 0 se não se aplica."""
    if ativo["origem"] != "automatico":
        return 0
    try:
        return max(0, (datetime.now() - datetime.fromisoformat(ativo["atualizado"])).days)
    except ValueError:
        return 0


# ---------- planilhas ----------

COLUNAS = {
    "tipo": ("tipo", "categoria", "equipamento"), "fabricante": ("fabricante", "marca"),
    "modelo": ("modelo",), "serie": ("serie", "série", "n serie", "nº de série", "numero de serie", "número de série",
                                      "nº de série ou imei", "imei", "serial", "service tag"),
    "nome": ("nome", "hostname", "host"), "responsavel": ("responsavel", "responsável", "usuario", "usuário", "colaborador"),
    "setor": ("setor", "departamento", "local", "localização"), "patrimonio": ("patrimonio", "patrimônio", "plaqueta"),
    "quantidade": ("quantidade", "qtd", "qtde"),
    "compra": ("compra", "data da compra", "comprado em"), "garantia_meses": ("garantia (meses)", "garantia em meses", "meses de garantia"),
}
SINONIMOS_TIPO = {
    "smartphone": "Celular", "telefone": "Celular", "iphone": "Celular", "laptop": "Notebook", "computador": "Desktop",
    "pc": "Desktop", "ipad": "Tablet", "server": "Servidor", "vm": "Máquina virtual",
}


def _tipo(texto):
    limpo = str(texto or "").strip().lower()
    return next((t for t in TIPOS if t.lower() == limpo), SINONIMOS_TIPO.get(limpo, "Outro"))


def _linhas_da_planilha(nome, conteudo):
    if nome.lower().endswith(".xlsx"):
        from openpyxl import load_workbook
        folha = load_workbook(io.BytesIO(conteudo), read_only=True, data_only=True).worksheets[0]
        return [["" if c is None else (int(c) if isinstance(c, float) and c.is_integer() else c) for c in linha]
                for linha in folha.iter_rows(values_only=True)]
    try:
        texto = conteudo.decode("utf-8-sig")
    except UnicodeDecodeError:
        texto = conteudo.decode("cp1252", "replace")
    primeira = texto.split("\n", 1)[0]
    return list(csv.reader(io.StringIO(texto), delimiter=";" if primeira.count(";") >= primeira.count(",") else ","))


def importar(nome, conteudo_base64):
    """Importa uma planilha. Importar a mesma de novo atualiza, não duplica."""
    linhas = [l for l in _linhas_da_planilha(nome, base64.b64decode(conteudo_base64)) if any(str(c).strip() for c in l)]
    if not linhas:
        raise ValueError("a planilha está vazia")
    cabecalho = [str(c).strip().lower() for c in linhas[0]]
    posicao = {campo: next((cabecalho.index(n) for n in nomes if n in cabecalho), None) for campo, nomes in COLUNAS.items()}
    if posicao["modelo"] is None:
        raise ValueError("a planilha precisa ter uma coluna chamada Modelo")

    iguais, ignoradas = {}, 0
    for linha in linhas[1:]:
        dados = {campo: linha[p] for campo, p in posicao.items() if p is not None and p < len(linha)}
        dados["tipo"] = _tipo(dados.get("tipo"))
        ativo = _limpar(dados)
        if not ativo["modelo"]:
            ignoradas += 1
            continue
        chave = _chave_serie(ativo) or ativo["patrimonio"].lower() or "|".join(
            ativo[k].lower() for k in ("tipo", "fabricante", "modelo", "nome", "responsavel", "setor"))
        if chave in iguais and not (_chave_serie(ativo) or ativo["patrimonio"]):
            iguais[chave]["quantidade"] += ativo["quantidade"]  # duas linhas iguais sem série são dois aparelhos
        else:
            iguais[chave] = ativo

    existentes = {_chave_serie(a): a for a in ler_todos() if _chave_serie(a)}
    for chave, ativo in iguais.items():
        outro = existentes.get(_chave_serie(ativo))
        if outro:
            arquivo = _arquivo_existente(outro["id"])
            antes = ler_json(arquivo)
            campos = DO_USUARIO if outro["origem"] == "automatico" else TEXTOS + ("tipo", "compra", "garantia_meses")
            gravar_json(arquivo, dict(antes, **{k: ativo[k] for k in campos if ativo[k]}))
        else:
            gravar_json(pasta() / (_codigo("i-", chave) + ".json"),
                        dict(ativo, origem="manual", atualizado=_agora(), baixado=False))
    return {"importados": len(iguais), "ignoradas": ignoradas}


def _data_br(iso):
    return "/".join(reversed(iso.split("-"))) if iso else ""


def planilha(ativos):
    """Relatório em Excel: contagem por modelo, por tipo e a lista completa."""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils import get_column_letter

    from . import estoque, licencas
    livro, total, gastos = Workbook(), contagem(ativos), estoque.custos()

    def folha(titulo, colunas, linhas, somar=False):
        f = livro.create_sheet(titulo)
        for n, linha in enumerate([colunas, *linhas], 1):
            for m, valor in enumerate(linha, 1):
                celula = f.cell(n, m, valor)
                if isinstance(valor, str):
                    celula.data_type = "s"  # texto que começa com = não vira fórmula
        if somar:
            fim, letra = len(linhas) + 1, get_column_letter(len(colunas))
            f.cell(fim + 1, 1, "Total").font = Font(bold=True)
            f.cell(fim + 1, len(colunas), f"=SUM({letra}2:{letra}{max(fim, 2)})").font = Font(bold=True)
        for celula in f[1]:
            celula.font, celula.fill = Font(bold=True), PatternFill("solid", fgColor="FFC928")
        for m in range(1, len(colunas) + 1):
            largura = max(len(str(l[m - 1])) for l in [colunas, *linhas])
            f.column_dimensions[get_column_letter(m)].width = min(max(largura + 3, 12), 50)
        f.freeze_panes = "A2"
        f.auto_filter.ref = f"A1:{get_column_letter(len(colunas))}{len(linhas) + 1}"

    livro.remove(livro.active)
    folha("Por modelo", ["Tipo", "Fabricante", "Modelo", "Quantidade"],
          [[m["tipo"], m["fabricante"], m["modelo"], m["quantidade"]] for m in total["modelos"]], somar=True)
    folha("Por tipo", ["Tipo", "Quantidade"], [[t, n] for t, n in total["tipos"].items()], somar=True)
    folha("Ativos", ["Nome", "Tipo", "Fabricante", "Modelo", "Número de série", "Quantidade", "Responsável", "Setor",
                     "Patrimônio", "Comprado em", "Valor pago", "Peças e serviços", "Garantia até", "Situação", "Origem", "Última atualização", "Detalhes"],
          [[a["nome"], a["tipo"], a["fabricante"], a["modelo"], a["serie"], a["quantidade"], a["responsavel"], a["setor"],
            a["patrimonio"], _data_br(a["compra"]), a["valor"] or "", gastos.get(a["id"], ""), f"{fim_da_garantia(a)[0]:%d/%m/%Y}" if fim_da_garantia(a) else "", "Baixado" if a["baixado"] else "Em uso",
            "Coletado no computador" if a["origem"] == "automatico" else "Cadastrado",
            a["atualizado"].replace("T", " "), a["detalhes"]] for a in ativos])
    folha("Entregas", ["Aparelho", "Número de série", "Patrimônio", "Pessoa", "Setor", "Entregue em", "Devolvido em", "Acessórios e estado", "Na devolução"],
          [[f"{a['nome']} {a['fabricante']} {a['modelo']}".strip(), a["serie"], a["patrimonio"], e["pessoa"], e["setor"], _data_br(e["entregue"]), _data_br(e["devolvido"]), e["obs"], e["obs_devolucao"]]
           for a in ativos for e in a["entregas"]])
    from . import programas, troca
    folha("Quando trocar", ["Computador", "Modelo", "Responsável", "Setor", "Situação", "Pontos", "Motivos", "Conselho", "Comprado em"],
          [[a["nome"], f"{a['fabricante']} {a['modelo']}".strip(), a["responsavel"], a["setor"], t["situacao"], t["nota"], ", ".join(t["motivos"]), t["conselho"], _data_br(a["compra"])]
           for a, t in troca.lista(ativos)])
    folha("Programas", ["Programa", "Fabricante", "Versão", "Computador", "Responsável", "Permitido"],
          [[p["nome"], p["fabricante"], o["versao"], o["maquina"], o["responsavel"], "Não" if p["proibido"] else "Sim"] for p in programas.da_equipe(ativos) for o in p["onde"]])
    nomes, pecas = {a["id"]: a["nome"] or a["modelo"] for a in ativos}, estoque.pecas(arquivadas=True)
    folha("Estoque", ["Peça", "Quantidade", "Mínimo", "Custo de cada"], [[p["nome"], p["quantidade"], p["minimo"], p["custo"]] for p in pecas if not p["arquivada"]])
    da_peca = {p["id"]: p["nome"] for p in pecas}
    folha("Movimentos", ["Data", "Tipo", "Peça", "Quantidade", "Custo", "Máquina", "Chamado", "Quem", "Descrição"],
          [[_data_br(m["data"]), estoque.TIPOS[m["tipo"]], da_peca.get(m["peca"], ""), m["quantidade"] or "", m["custo"] or "", nomes.get(m["maquina"], "Máquina removida") if m["maquina"] else "", m["chamado"] or "", m["quem"], m["descricao"]]
           for m in estoque.movimentos()])
    folha("Licenças", ["Programa", "Fornecedor", "Compradas", "Em uso", "Vence em", "Custo", "Cobrança", "Situação", "Observação"],
          [[l["nome"], l["fornecedor"], l["quantidade"], l["usadas"], _data_br(l["vence"]), l["custo"], licencas.CICLOS[l["ciclo"]], "; ".join(t for _, t in l["avisos"]) or "Em dia", l["obs"]] for l in licencas.ler_todas(ativos)])
    saida = io.BytesIO()
    livro.save(saida)
    return saida.getvalue()


# ---------- pasta da equipe ----------

def escolher_pasta(caminho):
    """Passa a usar uma pasta compartilhada e leva para lá o que já estava neste computador."""
    from . import config
    caminho = str(caminho or "").strip().strip('"')
    antiga = pasta_dados() / "ativos"
    if caminho:
        destino = Path(caminho)
        if not destino.is_absolute() or not destino.is_dir():
            raise ValueError("essa pasta não existe ou não está acessível")
        try:
            gravar_json(destino / MARCA_EQUIPE, {"programa": config.NOME})
            (destino / "ativos").mkdir(exist_ok=True)
            for arquivo in antiga.glob("*.json") if antiga.is_dir() else []:
                novo = destino / "ativos" / arquivo.name
                if not novo.exists():
                    gravar_json(novo, ler_json(arquivo))
            for parte in ("estoque/pecas", "estoque/movimentos", "licencas"):
                for arquivo in (pasta_dados() / parte).glob("*.json"):
                    novo = destino / parte / arquivo.name
                    novo.parent.mkdir(parents=True, exist_ok=True)
                    if not novo.exists():
                        gravar_json(novo, ler_json(arquivo))
        except OSError as erro:
            raise ValueError("não tenho permissão para gravar nessa pasta") from erro
    config.salvar(pasta_equipe=caminho)
