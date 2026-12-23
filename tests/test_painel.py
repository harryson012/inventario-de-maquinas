import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from inventario import ativos, chamados, config
from inventario.__main__ import main
from inventario.painel import alertas_da_maquina, do_csv, dos_ativos, gerar_painel
from inventario.relatorio import salvar_csv
from inventario.servidor import Servidor
from tests.test_ativos import pc
from tests.test_botoes import logado, post
from tests.test_relatorio import INVENTARIO_FALSO


@pytest.fixture
def sistema_de_chamados():
    recebido = {"codigo": 200, "pedidos": []}

    class Falso(BaseHTTPRequestHandler):
        def do_PUT(self):
            corpo = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            recebido["pedidos"].append((self.path, corpo["maquinas"]))
            resposta = json.dumps({"recebidas": len(corpo["maquinas"]), "total": 9}).encode()
            self.send_response(recebido["codigo"])
            self.send_header("Content-Length", str(len(resposta)))
            self.end_headers()
            self.wfile.write(resposta)

        def log_message(self, *_):
            pass
    servidor = HTTPServer(("127.0.0.1", 0), Falso)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    recebido["endereco"] = f"http://127.0.0.1:{servidor.server_address[1]}"
    yield recebido
    servidor.shutdown()


def test_painel_do_csv_usa_a_ultima_linha_de_cada_maquina(tmp_path):
    arquivo = tmp_path / "inventario.csv"
    salvar_csv(dict(pc("PC-VELHO", "AAA1"), coletado_em="01/12/2026 10:00"), arquivo)
    salvar_csv(dict(pc("PC-NOVO", "AAA1"), coletado_em="22/12/2026 10:00"), arquivo)
    salvar_csv(dict(pc("<b>PC-2</b>", "BBB2"), coletado_em="22/12/2026 11:00"), arquivo)
    assert [m["nome"] for m in do_csv(arquivo)] == ["<b>PC-2</b>", "PC-NOVO"]
    assert main(["--painel", str(arquivo)]) == 0
    pagina = (tmp_path / "painel.html").read_text(encoding="utf-8")
    assert "2 máquinas" in pagina and "PC-VELHO" not in pagina and "<b>PC-2</b>" not in pagina and "Disco com 95,8% de uso" in pagina


def test_csv_antigo_tambem_vira_painel(tmp_path):
    arquivo = tmp_path / "inventario.csv"
    arquivo.write_text("coletado_em;maquina;usuario;sistema;versao;memoria_total_gb;disco_livre_gb\n01/12/2026 10:00;PC-1;ana;Windows;10;3.9;50.0\n", encoding="utf-8-sig")
    maquina = do_csv(arquivo)[0]
    assert "Memória de 3,9 GB" in [t for _, t in alertas_da_maquina(maquina)]
    assert "50 GB livres" in gerar_painel([maquina])
    assert "Nenhum computador" in gerar_painel([])


def test_segundo_plano_nao_apaga_o_resultado_dos_drivers():
    ativos.registrar_este_computador(pc("PC-1", "AAA1"))
    sem_consulta = dict(pc("PC-1", "AAA1"), drivers={"verificacao": "pulada", "mensagem": "", "lista": INVENTARIO_FALSO["drivers"]["lista"]})
    ativos.registrar_este_computador(sem_consulta)
    maquina = dos_ativos(ativos.ler_todos())[0]
    assert maquina["saude"]["drivers_atualizar"] == 1
    assert {t for t, _ in alertas_da_maquina(maquina)} == {"Disco cheio", "Pouca memória", "Drivers"}


def test_dado_estranho_na_pasta_da_equipe_nao_quebra_o_painel():
    ativos.registrar_este_computador(pc("PC-1", "AAA1"))
    arquivo = next(ativos.pasta().glob("*.json"))
    config.gravar_json(arquivo, dict(config.ler_json(arquivo), saude={"disco_uso_pct": "<script>", "memoria_gb": [1], "sistema": "<i>"}))
    pagina = gerar_painel(dos_ativos(ativos.ler_todos()))
    assert "<i>" not in pagina and "'<script>'" not in pagina


def test_envio_para_o_sistema_de_chamados(sistema_de_chamados):
    ativos.registrar_este_computador(pc("PC-1", "AAA1"))
    ativos.salvar_ativo({"tipo": "Celular", "modelo": "iPhone 13", "serie": "3567"})
    ativos.salvar_ativo({"tipo": "Celular", "modelo": "Galaxy A15", "quantidade": 6})  # lote: não vai
    url = logado(INVENTARIO_FALSO).iniciar()
    assert post(url + "chamados", {"endereco": sistema_de_chamados["endereco"] + "/", "sozinho": True})["enviadas"] == 2
    caminho, maquinas = sistema_de_chamados["pedidos"][0]
    assert caminho == "/maquinas" and {m["modelo"] for m in maquinas} == {"OptiPlex 3080", "iPhone 13"}
    assert any("Disco com" in a for m in maquinas for a in m["alertas"])
    assert "Drivers para atualizar: 1. Intel UHD Graphics 630 (nova: 31.0.101.2111)" in [a for m in maquinas for a in m["alertas"]]
    assert config.carregar()["chamados"] == sistema_de_chamados["endereco"] and config.carregar()["chamados_auto"] == "sim"
    Servidor._enviar_sozinho()
    assert len(sistema_de_chamados["pedidos"]) == 2


def test_erros_do_envio_sao_explicados(sistema_de_chamados):
    with pytest.raises(RuntimeError, match="não há máquinas"):
        chamados.enviar("", [])
    ativos.registrar_este_computador(pc("PC-1", "AAA1"))
    lista = ativos.ler_todos()
    sistema_de_chamados["codigo"] = 404
    with pytest.raises(RuntimeError, match="1.2.0"):
        chamados.enviar(sistema_de_chamados["endereco"], lista)
    with pytest.raises(RuntimeError, match="não respondeu"):
        chamados.enviar("http://127.0.0.1:1", lista)
    for ruim in ("ftp://x", "http://", "http://a:b@c", "file:///c:/x"):
        with pytest.raises(ValueError):
            chamados.arrumar_endereco(ruim)
    assert chamados.arrumar_endereco("servidor:8000/") == "http://servidor:8000"


def test_painel_pelo_programa():
    import urllib.request
    ativos.registrar_este_computador(pc("PC-1", "AAA1"))
    url = logado(INVENTARIO_FALSO).iniciar()
    assert "1 máquina</h1>" in urllib.request.urlopen(url + "painel.html").read().decode()
