"""Liga os botões do relatório ao programa.

Uma página aberta do disco não consegue atualizar o .exe nem tirar print. Por isso,
enquanto o programa está aberto, ele mostra o relatório por um endereço local. Só este
computador acessa (127.0.0.1), e o endereço tem um código secreto que muda a cada abertura.
"""

import json
import os
import secrets
import tempfile
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import atualizar, enviar
from .relatorio import gerar_html


class Servidor:
    def __init__(self, inv, abrir_navegador=webbrowser.open, encerrar=None):
        self.inv = inv
        self.abrir_navegador = abrir_navegador
        self.encerrar = encerrar or self._reabrir_e_sair
        self.pagina = gerar_html(inv).encode("utf-8")
        self.estado = {"fase": "parado", "pct": 0, "mensagem": ""}
        self.trava = threading.Lock()
        self.print = Path(tempfile.mkdtemp(prefix="inventario-")) / "print.png"
        self.codigo = secrets.token_urlsafe(24)
        self.http = ThreadingHTTPServer(("127.0.0.1", 0), self._criar_tratador())
        self.http.daemon_threads = True
        self.host = f"127.0.0.1:{self.http.server_address[1]}"
        self.endereco = f"http://{self.host}/{self.codigo}/"

    def iniciar(self):
        threading.Thread(target=self.http.serve_forever, daemon=True).start()
        return self.endereco

    # ---------- o que os botões fazem ----------

    def versao(self, _dados):
        info = atualizar.procurar()
        return {"versao": info["versao"], "nova": info["nova"]}

    def atualizar(self, _dados):
        with self.trava:
            if self.estado["fase"] == "baixando":
                return self.estado
            self.estado = {"fase": "baixando", "pct": 0, "mensagem": ""}
        threading.Thread(target=self._instalar, daemon=True).start()
        return self.estado

    def _instalar(self):
        try:
            nova = atualizar.instalar(lambda pct: self.estado.update(pct=pct))
        except Exception as erro:  # qualquer falha precisa aparecer na tela
            self.estado = {"fase": "erro", "pct": 0, "mensagem": str(erro)}
            return
        if nova is None:
            self.estado = {"fase": "em-dia", "pct": 100, "mensagem": ""}
            return
        self.estado = {"fase": "pronto", "pct": 100, "mensagem": nova}
        threading.Timer(2.5, self.encerrar).start()  # dá tempo de a página mostrar o aviso

    @staticmethod
    def _reabrir_e_sair():
        atualizar.reabrir()
        os._exit(0)

    def progresso(self, _dados):
        return self.estado

    def tirar_print(self, dados):
        enviar.tirar_print(self.inv, str(dados.get("vista", "")), self.print)
        return {"ok": True}

    def enviar_relatorio(self, dados):
        copiado = False
        if self.print.is_file():
            try:
                enviar.copiar_imagem(self.print)
                copiado = True
            except Exception:
                pass  # a página avisa e o relatório segue sem o print
        self.abrir_navegador(enviar.endereco_github(self.inv, str(dados.get("descricao", ""))))
        return {"copiado": copiado}

    # ---------- HTTP ----------

    def _criar_tratador(self):
        servidor = self
        acoes = {"versao": self.versao, "atualizar": self.atualizar, "progresso": self.progresso,
                 "print": self.tirar_print, "relatorio": self.enviar_relatorio}

        class Tratador(BaseHTTPRequestHandler):
            def _rota(self):
                """Parte depois do código secreto, ou None se o pedido não veio da nossa página."""
                if self.headers.get("Host") != servidor.host:
                    return None
                partes = self.path.split("?")[0].split("/", 2)
                if len(partes) < 3 or not secrets.compare_digest(partes[1].encode(), servidor.codigo.encode()):
                    return None
                return partes[2]

            def _responder(self, corpo, tipo="application/json", codigo=200):
                self.send_response(codigo)
                self.send_header("Content-Type", tipo)
                self.send_header("Content-Length", str(len(corpo)))
                self.send_header("Cache-Control", "no-store")
                self.send_header("Referrer-Policy", "no-referrer")
                self.end_headers()
                self.wfile.write(corpo)

            def do_GET(self):
                rota = self._rota()
                if rota == "":
                    self._responder(servidor.pagina, "text/html; charset=utf-8")
                elif rota == "print.png" and servidor.print.is_file():
                    self._responder(servidor.print.read_bytes(), "image/png")
                else:
                    self._responder(b"{}", codigo=404)

            def do_POST(self):
                acao = acoes.get(self._rota())
                if not acao:
                    return self._responder(b"{}", codigo=404)
                try:
                    tamanho = min(int(self.headers.get("Content-Length") or 0), 20000)
                    resposta, codigo = acao(json.loads(self.rfile.read(tamanho) or b"{}")), 200
                except Exception as erro:
                    resposta, codigo = {"erro": str(erro)}, 500
                self._responder(json.dumps(resposta).encode(), codigo=codigo)

            def log_message(self, *_):
                pass

        return Tratador
