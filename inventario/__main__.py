"""Ponto de entrada: python -m inventario"""

import argparse
import os
import subprocess
import sys
import time
import traceback
import webbrowser
from pathlib import Path

from . import ativos, chamados, config, instalar, instalar_drivers, loja
from .atualizar import VARIAVEL, limpar_antigo
from .coleta import coletar_basico, coletar_tudo
from .drivers import coletar_drivers, contar
from .enviar import achar_edge
from .janelas import fechar_anteriores
from .painel import do_csv, gerar_painel
from .relatorio import alertas, salvar_csv, salvar_html, salvar_json
from .servidor import Servidor, anotar_sessao, ja_aberto, salvar_relatorios


def main(argv=None):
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
    parser.add_argument("--painel", metavar="CSV",
                        help="não coleta nada: junta as máquinas de um inventario.csv num painel.html ao lado dele")
    args = parser.parse_args(argv)

    if args.painel:
        destino = Path(args.painel).with_name("painel.html")
        maquinas = do_csv(args.painel)
        destino.write_text(gerar_painel(maquinas), encoding="utf-8")
        print(f"Painel com {len(maquinas)} máquinas salvo em {destino.resolve()}")
        if args.abrir:
            abrir_janela(destino.resolve().as_uri())
        return 0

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
    return 0


def abrir_janela(endereco):
    """Abre o relatório numa janela própria do Edge, sem abas. Sem Edge, usa o navegador padrão."""
    edge = achar_edge()
    if edge:
        try:
            subprocess.Popen([str(edge), f"--app={endereco}", "--window-size=1440,900"], stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return
        except OSError:
            pass
    webbrowser.open(endereco)


def segundo_plano():
    """Usado ao ligar o Windows: atualiza este computador na lista de ativos e fecha, sem abrir janela."""
    inv = coletar_basico()
    inv["drivers"] = coletar_drivers(inv["maquina"], consultar_internet=False)
    for _ in range(20):  # a rede pode demorar um pouco depois de ligar
        try:
            ativos.registrar_este_computador(inv)
            chamados.enviar_sozinho(config.carregar(), ativos.ler_todos())
            return
        except (OSError, RuntimeError):
            time.sleep(15)


def adotar_pasta_da_equipe():
    """Aberto de dentro da pasta da equipe, o programa já se configura para usá-la."""
    origem = Path(sys.executable).parent
    if (origem / ativos.MARCA_EQUIPE).is_file() and not config.carregar()["pasta_equipe"]:
        ativos.escolher_pasta(str(origem))


def abrir_programa():
    if not loja.na_loja():
        limpar_antigo()
    veio_de = os.environ.pop(VARIAVEL, None)  # existe (mesmo vazio) quando foi o próprio programa que abriu este
    if veio_de is not None:
        fechar_anteriores()  # a versão anterior já fechou; falta a janela dela
    aberto = ja_aberto()
    if aberto and instalar.esta_instalado() and veio_de is None:
        return abrir_janela(aberto)  # já está aberto: só mostra outra janela
    if loja.na_loja():
        pass  # a loja instala, registra e atualiza
    elif instalar.esta_instalado():
        instalar.registrar(sys.executable)  # mantém a versão certa em Aplicativos instalados
    elif instalar.no_exe():
        adotar_pasta_da_equipe()

    perguntar = instalar.no_exe() and not instalar.esta_instalado()
    servidor = Servidor(perguntar_instalar=perguntar, veio_de=veio_de or "")
    endereco = servidor.iniciar()
    if not (perguntar and aberto):  # não esconde o instalado, que precisa ser fechado antes de instalar por cima
        anotar_sessao(endereco)
    if not perguntar:
        servidor.coletar()
    teste = os.environ.get("INVENTARIO_TESTE")  # o teste automático usa o endereço sem abrir janela
    if teste:
        Path(teste).write_text(endereco, encoding="utf-8")
    else:
        abrir_janela(endereco)
    servidor.esperar_fechar()


def rodar_executavel():
    """Usado pelo .exe. Dois cliques abrem o programa; com argumentos de relatório, funciona como a linha de comando."""
    argumentos = sys.argv[1:]
    if Path(sys.executable).stem == loja.EXE_SEGUNDO_PLANO:  # é o que a loja abre junto com o Windows
        argumentos = [instalar.SEGUNDO_PLANO]
    try:
        loja.preparar()
        if loja.na_loja() and argumentos and argumentos != [instalar.SEGUNDO_PLANO]:
            raise RuntimeError(loja.RECUSA)
        if "--desinstalar" in argumentos:
            instalar.desinstalar(perguntar="--sem-perguntar" not in argumentos)
        elif argumentos[:1] == [instalar_drivers.ARGUMENTO]:
            instalar_drivers.rodar_como_administrador(argumentos)
        elif instalar.SEGUNDO_PLANO in argumentos:
            segundo_plano()
        elif argumentos:
            return main(argumentos)
        else:
            abrir_programa()
    except Exception as erro:  # sem a tela preta, o erro precisa aparecer em algum lugar
        (config.pasta_dados() / "erro.log").write_text(traceback.format_exc(), encoding="utf-8")
        if sys.platform == "win32" and not os.environ.get("INVENTARIO_TESTE") and instalar.SEGUNDO_PLANO not in argumentos:
            instalar.mensagem(f"O programa não conseguiu continuar.\n\n{erro}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
