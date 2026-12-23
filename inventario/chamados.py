"""Envia as máquinas e os problemas de cada uma para o Sistema de Chamados (github.com/harryson012/sistema-de-chamados)."""

import json
import urllib.error
import urllib.request
from urllib.parse import urlsplit

from . import config as preferencias
from . import licencas, troca
from .painel import alertas_da_maquina

PADRAO = "http://127.0.0.1:8000"
ARQUIVO = "para-chamados.json"  # o Sistema de Chamados deste computador lê daqui, sem precisar configurar nada
LOCAIS = ("127.0.0.1", "localhost", "::1")


def arrumar_endereco(texto):
    """'servidor:8000/' vira 'http://servidor:8000'."""
    texto = str(texto or "").strip().rstrip("/") or PADRAO
    if "://" not in texto:
        texto = "http://" + texto
    partes = urlsplit(texto)
    if partes.scheme not in ("http", "https") or not partes.hostname or partes.netloc.endswith(":") or partes.username or partes.query or partes.fragment:
        raise ValueError("endereço inválido. Use algo como http://127.0.0.1:8000")
    return texto


def alertas_detalhados(ativo):
    """Os alertas do painel, com o nome dos drivers, para o chamado já sair explicado."""
    nomes = {"Drivers com problema": ativo["saude"].get("nomes_problema"), "Drivers para atualizar": ativo["saude"].get("nomes_atualizar")}
    textos = []
    for _, texto in alertas_da_maquina(ativo):
        lista = next((n for inicio, n in nomes.items() if texto.startswith(inicio)), None)
        textos.append(f"{texto}. {'; '.join(lista)}" if lista else texto)
    return textos


def montar(ativos):
    """Ativos em uso que são um aparelho só. Lotes sem número de série não servem para abrir chamado."""
    lista = []
    for a in ativos:
        if a["baixado"] or a["quantidade"] > 1:
            continue
        avisos = alertas_detalhados(a) if a["origem"] == "automatico" else []
        lista.append(dict({k: a[k] for k in ("nome", "tipo", "fabricante", "modelo", "serie", "responsavel", "setor", "patrimonio",
                                             "detalhes", "atualizado")}, identidade=a["id"], alertas=avisos,
                         automatica=a["origem"] == "automatico"))
    return lista


def compras(ativos):
    """O que precisa ser comprado, para o aviso e o resumo do mês do Sistema de Chamados. O estoque ele lê direto da pasta."""
    lista = [{"codigo": f"{l['id']}-{tipo}-{l['vence'] if tipo != 'falta' else l['usadas']}", "tipo": "licenca", "texto": f"{l['nome']}: {texto}"[:300]} for l in licencas.ler_todas(ativos) for tipo, texto in l["avisos"]]
    return lista + [{"codigo": f"troca-{a['id']}", "tipo": "troca", "texto": f"Trocar {a['nome'] or a['modelo']} ({a['fabricante']} {a['modelo']}): {', '.join(t['motivos'])}"[:300]}
                    for a, t in troca.lista(ativos) if t["situacao"] == troca.AGORA]


def anotar(ativos):
    """Deixa a lista na pasta do programa, para o Sistema de Chamados ler quando abrir."""
    preferencias.gravar_json(preferencias.pasta_dados() / ARQUIVO, {"maquinas": montar(ativos), "compras": compras(ativos)})


def enviar_sozinho(config, ativos):
    """Anota sempre. Envia pelo endereço se a pessoa ligou a opção: ele pode estar fechado, e isso não é erro da leitura."""
    anotar(ativos)
    if config["chamados_auto"]:
        try:
            enviar(config["chamados"], ativos)
        except (OSError, RuntimeError, ValueError):
            pass


def enviar(endereco, ativos):
    """Devolve quantas máquinas foram enviadas."""
    maquinas = montar(ativos)
    if not maquinas:
        raise RuntimeError("não há máquinas para enviar")
    endereco = arrumar_endereco(endereco)
    pedido = urllib.request.Request(endereco + "/maquinas", json.dumps({"maquinas": maquinas}).encode(),
                                    {"Content-Type": "application/json"}, method="PUT")
    # O proxy da empresa não alcança o próprio computador.
    locais = urlsplit(endereco).hostname in LOCAIS
    abridor = urllib.request.build_opener(*([urllib.request.ProxyHandler({})] if locais else []))
    try:
        with abridor.open(pedido, timeout=15) as resposta:
            return int(json.load(resposta)["recebidas"])
    except urllib.error.HTTPError as erro:
        if erro.code in (404, 405):
            raise RuntimeError("esse sistema de chamados ainda não recebe máquinas. Atualize para a versão 1.2.0") from erro
        raise RuntimeError(f"o sistema de chamados recusou o envio (erro {erro.code})") from erro
    except (KeyError, ValueError, TypeError) as erro:
        raise RuntimeError("esse endereço não é do Sistema de Chamados") from erro
    except OSError as erro:
        raise RuntimeError("o Sistema de Chamados não respondeu. Veja se ele está aberto neste endereço") from erro
