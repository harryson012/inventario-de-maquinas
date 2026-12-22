"""Ponto de entrada: python -m inventario"""

import argparse
import os
import subprocess
import sys
import webbrowser
from pathlib import Path

from . import __version__
from .atualizar import VARIAVEL, limpar_antigo
from .coleta import coletar_tudo
from .drivers import contar
from .enviar import achar_edge
from .relatorio import alertas, salvar_csv, salvar_html, salvar_json
from .servidor import Servidor


def main(argv=None):
    executar(argv)
    return 0


def executar(argv=None):
    """Coleta, salva os relatórios e devolve o inventário."""
    parser = argparse.ArgumentParser(
        prog="inventario",
        description="Coleta dados desta máquina e gera relatórios em JSON, CSV e HTML.",
    )
    parser.add_argument("--saida", default="relatorios",
                        help="pasta onde os relatórios são salvos (padrão: relatorios)")
    parser.add_argument("--formatos", default="json,csv,html",
                        help="formatos separados por vírgula (padrão: json,csv,html)")
    parser.add_argument("--abrir", action="store_true",
                        help="abre o relatório HTML no navegador no final")
    parser.add_argument("--sem-internet", action="store_true",
                        help="não consulta o Windows Update (mais rápido, mas não acha driver desatualizado)")
    args = parser.parse_args(argv)

    pasta = Path(args.saida)
    pasta.mkdir(parents=True, exist_ok=True)
    formatos = {f.strip().lower() for f in args.formatos.split(",")}

    print("Coletando os dados da máquina...")
    if sys.platform == "win32" and not args.sem_internet:
        print("A consulta de drivers no Windows Update pode levar alguns minutos.", flush=True)
    inv = coletar_tudo(consultar_internet=not args.sem_internet)
    nome = inv["sistema"]["maquina"]

    if "json" in formatos:
        salvar_json(inv, pasta / f"{nome}.json")
    if "csv" in formatos:
        salvar_csv(inv, pasta / "inventario.csv")
    if "html" in formatos:
        salvar_html(inv, pasta / f"{nome}.html")

    print(f"Inventário de {nome} salvo em {pasta.resolve()}")
    for aviso in alertas(inv):
        print(f"  Atenção: {aviso}")
    total = contar(inv["drivers"])
    if inv["drivers"]["verificacao"] == "ok":
        print(f"  Drivers: {len(inv['drivers']['lista'])} verificados, "
              f"{total['com_atualizacao']} para atualizar, {total['problema']} com problema.")
    else:
        print(f"  Drivers: {inv['drivers']['mensagem']}")

    if args.abrir and "html" in formatos:
        abrir_janela((pasta / f"{nome}.html").resolve().as_uri())
    return inv


def abrir_janela(endereco):
    """Abre o relatório numa janela própria do Edge, sem abas. Sem Edge, usa o navegador padrão."""
    edge = achar_edge()
    if edge:
        try:
            subprocess.Popen([str(edge), f"--app={endereco}", "--window-size=1320,880"])
            return
        except OSError:
            pass
    webbrowser.open(endereco)


def rodar_executavel():
    """Usado pelo .exe. Com argumentos, funciona como a linha de comando.

    Com dois cliques, salva ao lado do programa, abre o relatório e fica aberto,
    porque os botões Atualizar e Enviar relatório dependem dele.
    """
    limpar_antigo()
    if sys.argv[1:] and sys.argv[1:] != ["--so-servidor"]:
        return main(sys.argv[1:])

    print(f"Inventário de Máquinas {__version__}")
    inv = executar(["--saida", str(Path(sys.executable).parent / "relatorios")])
    inv["atualizado_de"] = os.environ.pop(VARIAVEL, "")
    endereco = Servidor(inv).iniciar()
    if sys.argv[1:]:  # usado no teste automático: mostra o endereço em vez de abrir a janela
        print(f"ENDERECO {endereco}", flush=True)
    else:
        abrir_janela(endereco)
    print("\nDeixe esta janela aberta enquanto usa os botões Atualizar e Enviar relatório.")
    try:
        input("Aperte Enter para fechar o programa.")
    except EOFError:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
