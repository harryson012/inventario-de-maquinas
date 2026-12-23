"""Liga os botões do relatório ao programa.

Uma página aberta do disco não consegue atualizar o .exe nem tirar print. Por isso,
enquanto o programa está aberto, ele mostra o relatório por um endereço local. Só este
computador acessa (127.0.0.1), e o endereço tem um código secreto que muda a cada abertura.
"""

import json
import os
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from . import ativos, atualizar, chamados, coleta, config, contas, correio, drivers, enviar, espaco, etiqueta, fabricantes, estoque, fila, historico, instalar, instalar_drivers, janelas, licencas, loja, pedidos, programas, senhas, telas, telas_chamados, telas_entrar, termo
from .bandeja import Bandeja
from .painel import dos_ativos, gerar_painel
from .relatorio import gerar_html, salvar_csv, salvar_html, salvar_json

ESPERA_ABRIR = 90   # segundos para a janela aparecer
LEITURA_VELHA = 30 * 60    # segundos: ao abrir a janela depois disso, lê a máquina de novo
ENTRE_ATIVOS = 3600        # segundos entre uma atualização da lista de ativos e outra, com a janela fechada
ENTRE_BUSCAS = 6 * 3600    # segundos entre uma procura de versão nova e outra
ESPERA_AVISO = 1    # segundos sem janela até avisar que o programa continua aberto
ENTRE_RECADOS = 3   # segundos entre uma olhada e outra em quem pediu código de senha, no computador que envia os e-mails
ENTRE_PEDIDOS = 30  # segundos entre uma olhada nas respostas da equipe e outra
ESPERA_FECHAR = 8   # segundos sem janela até o programa fechar (recarregar a página leva menos que isso)

# O que funciona sem conta: a própria porta e o que o programa precisa para instalar, atualizar e saber se está aberto.
SEM_LOGIN = {"entrar", "criar", "cadastrar", "esqueci", "redefinir", "coleta", "config", "instalar", "so-abrir", "sair", "versao", "atualizar", "progresso"}
# Tudo o que o cliente alcança: pedir ajuda, ver e reabrir o que é dele, e a própria conta.
DO_CLIENTE = {"pedir", "pedidos", "avaliar", "conta-sair", "conta-senha", "conta-codigo", "conta-redefinir", "conta-dados"}
SO_ADMIN = {"conta-nova", "conta-mudar", "conta-trocar", "conta-excluir", "correio", "correio-apagar", "pasta"}
PAGINAS_COM_LOGIN = {"painel.html", "ativos.xlsx", "termo.pdf", "etiquetas.pdf", "print.png"}


class SemLogin(Exception):
    pass


class SemPermissao(Exception):
    pass


class Servidor:
    def __init__(self, inv=None, abrir_navegador=webbrowser.open, encerrar=None, perguntar_instalar=False, veio_de="", abrir_janela=None, em_fundo=False):
        self.inv = inv
        self.veio_de = veio_de
        self.abrir_navegador = abrir_navegador
        self.encerrar = encerrar or self._reabrir_e_sair
        self.perguntar_instalar = perguntar_instalar
        self.abrir_janela = abrir_janela or abrir_navegador
        self.ler_ao_abrir = False  # ligado pelo programa: a leitura começa quando a janela aparece
        self.lido_em = time.monotonic() if inv else None
        self.em_fundo = em_fundo
        self.avisar_ao_fechar = False  # ligado quando a janela abre, para avisar uma vez a cada vez que ela fecha
        self.coleta = {"fase": "pronto" if inv else "coletando", "etapas": [], "mensagem": ""}
        self.estado = {"fase": "parado", "pct": 0, "mensagem": ""}
        self.estado_espaco = {"fase": "parado"}
        self.sessao = contas.lembrada()
        self.estado_drivers = self.estado_ferramenta = {"fase": "fim"}
        self.trava = threading.Lock()
        self.trava_pedidos = threading.Lock()
        self.trava_recados = threading.Lock()
        self.instalando = False  # drivers ou ferramenta em instalação: não pode fechar no meio
        self.janelas = 0
        self.sem_janela_desde = time.monotonic() + ESPERA_ABRIR - ESPERA_FECHAR
        self.fim = threading.Event()
        self.print = Path(tempfile.mkdtemp(prefix="inventario-")) / "print.png"
        self.codigo = secrets.token_urlsafe(24)
        self.http = ThreadingHTTPServer(("127.0.0.1", 0), self._criar_tratador())
        self.http.daemon_threads = True
        self.host = f"127.0.0.1:{self.http.server_address[1]}"
        self.endereco = f"http://{self.host}/{self.codigo}/"
        self.bandeja = Bandeja(config.NOME, "InventarioDeMaquinasRelogio", self.mostrar_janela, self.fim.set)

    def iniciar(self):
        threading.Thread(target=self.http.serve_forever, daemon=True).start()
        return self.endereco

    def mostrar_janela(self):
        self.esperar_janela()
        if not janelas.mostrar():
            self.abrir_janela(self.endereco)

    def esperar_janela(self):
        self.sem_janela_desde = time.monotonic() + ESPERA_ABRIR - ESPERA_FECHAR

    def fica_no_relogio(self):
        return config.carregar()["relogio"] == "sim" and not self.perguntar_instalar

    def esperar_fechar(self):
        """Segura o programa aberto: até a última janela fechar, ou até 'Sair' se ele fica ao lado do relógio."""
        if self.fica_no_relogio():
            self.bandeja.mostrar()
        tentativas = 20 if self.em_fundo else 1  # ao ligar o Windows, a rede demora um pouco
        proximos_ativos = time.monotonic() + (0 if self.em_fundo else ENTRE_ATIVOS)
        proxima_busca, proximos_pedidos, proximos_recados = time.monotonic() + 60, time.monotonic() + 5, 0
        while not self.fim.wait(1):
            ocupado = self.estado["fase"] in ("baixando", "pronto") or self.instalando
            if time.monotonic() > proximos_recados:
                proximos_recados = time.monotonic() + ENTRE_RECADOS
                threading.Thread(target=self._enviar_codigos, daemon=True).start()
            if time.monotonic() > proximos_pedidos:
                proximos_pedidos = time.monotonic() + ENTRE_PEDIDOS
                threading.Thread(target=self._avisar_respostas, daemon=True).start()
            if self.estado["fase"] not in ("baixando", "pronto"):
                self._avisar_que_continua()
            if self.janelas or ocupado or time.monotonic() - self.sem_janela_desde <= ESPERA_FECHAR:
                continue
            if self.sessao and self.sessao != contas.lembrada():
                self.sessao = ""  # fechou a janela sem pedir para continuar conectado: na próxima vez, entra de novo
            if not self.bandeja.visivel:
                break
            if time.monotonic() > proximos_ativos:
                proximos_ativos = time.monotonic() + ENTRE_ATIVOS
                threading.Thread(target=atualizar_ativos, args=(tentativas,), daemon=True).start()
                tentativas = 1
            elif time.monotonic() > proxima_busca:
                proxima_busca = time.monotonic() + ENTRE_BUSCAS
                if config.carregar()["atualizar_sozinho"] == "sim" and instalar.esta_instalado() and not loja.na_loja():
                    self.atualizar({})
        self.bandeja.esconder()
        janelas.fechar_anteriores()
        time.sleep(0.5)  # dá tempo de o ícone sumir
        shutil.rmtree(self.print.parent, ignore_errors=True)

    def _avisar_que_continua(self):
        """Toda vez que a pessoa fecha a janela. Recarregar a página também derruba a conexão, mas aí a janela continua lá."""
        if (self.avisar_ao_fechar and self.bandeja.visivel and not self.janelas
                and time.monotonic() - self.sem_janela_desde > ESPERA_AVISO and not janelas.abertas()):
            self.avisar_ao_fechar = False
            texto = "Ele continua aberto, minimizado aqui ao lado do relógio."
            if self.instalando:
                texto += " A instalação continua."
            self.bandeja.avisar("O Inventário de Máquinas ainda está aberto",
                                texto + "\nClique no ícone para abrir. Para sair de vez: botão direito no ícone > Sair.")

    def _enviar_codigos(self):
        """Se o e-mail está configurado aqui, manda os códigos de senha que os outros computadores pediram."""
        if self.trava_recados.acquire(blocking=False):
            try:
                senhas.atender()
            except (OSError, RuntimeError):
                pass  # pasta da equipe fora do ar
            finally:
                self.trava_recados.release()

    def _avisar_respostas(self):
        """Avisa quando a equipe recebe, atende ou resolve um pedido de ajuda feito neste computador."""
        if self.trava_pedidos.acquire(blocking=False):  # rede lenta: a olhada anterior pode não ter terminado
            try:
                if pedidos.esperando():
                    for p in pedidos.meus()[1][:3]:
                        self.bandeja.avisar(*pedidos.aviso(p))
                        self.fim.wait(7)
            except OSError:
                pass
            finally:
                self.trava_pedidos.release()

    # ---------- coleta e páginas ----------

    def coletar(self):
        """Lê a máquina em segundo plano. A tela aparece antes de o Windows Update responder."""
        self.lido_em = time.monotonic()
        threading.Thread(target=self._coletar, daemon=True).start()

    def _coletar(self):
        def avisar(etapa):
            self.coleta = dict(self.coleta, etapas=[*self.coleta["etapas"], etapa])
        try:
            inv = coleta.coletar_basico(avisar)
            inv["atualizado_de"] = self.veio_de
            inv["historico"] = historico.anotar(inv)
            avisar("Lendo os drivers")
            inv["drivers"], instalados = drivers.ler_instalados(inv["maquina"])
            avisar("Atualizando a lista de ativos")
            try:
                ativos.registrar_este_computador(inv)
            except (OSError, RuntimeError):
                pass  # pasta da equipe fora do ar: a aba Ativos mostra o motivo
            self.inv = inv
            if instalados is not None:
                self.coleta = dict(self.coleta, fase="drivers")
                completo = drivers.consultar_windows_update(inv["drivers"], instalados, inv["maquina"])
                self.inv = dict(inv, drivers=completo)
                try:
                    ativos.registrar_este_computador(self.inv)  # agora com o resultado dos drivers
                except (OSError, RuntimeError):
                    pass
            self._enviar_sozinho()
            salvar_relatorios(self.inv)
        except Exception as erro:  # qualquer falha precisa aparecer na tela
            if self.inv is None:
                self.coleta = dict(self.coleta, fase="erro", mensagem=str(erro))
                return
            if self.inv["drivers"]["verificacao"] == "consultando":
                self.inv = dict(self.inv, drivers=dict(self.inv["drivers"], verificacao="falhou",
                                                       mensagem=f"A verificação parou: {erro}"))
        self.coleta = dict(self.coleta, fase="pronto")

    @staticmethod
    def _enviar_sozinho():
        try:
            chamados.enviar_sozinho(config.carregar(), ativos.ler_todos())
        except (OSError, RuntimeError):
            pass  # pasta da equipe fora do ar

    def pagina(self):
        """Sem conta, só a porta. A leitura da máquina começa mesmo assim, para não esperar depois."""
        preferencias = config.carregar()
        if self.perguntar_instalar:
            return telas.instalacao(preferencias, instalar.exe_instalado().exists(), preferencias["pasta_equipe"])
        if self.ler_ao_abrir:
            self._ler_se_precisar()
        programa = {"config": preferencias, "ativos": [], "erro_ativos": "", "inicio": instalar.ler_inicio(), "pedidos": [],
                    "instalado": instalar.esta_instalado(), "no_exe": instalar.no_exe(),
                    "loja": loja.na_loja(), "conta": None, "contas": [], "tem_conta": True, "erro_contas": "", "envia": senhas.disponivel()}
        try:
            programa["conta"], programa["contas"], programa["tem_conta"] = self.conta(), contas.listar(), contas.tem_conta()
        except (OSError, RuntimeError) as erro:
            programa["erro_contas"] = str(erro)
        eu = programa["conta"]
        if not eu:
            return telas_entrar.pagina_entrar(programa)
        cliente = eu["papel"] == contas.CLIENTE
        if cliente:
            programa["contas"] = []
        if self.inv is None:
            return telas_entrar.pagina_cliente(programa, None) if cliente else telas.abertura(preferencias)
        programa["pedidos"] = pedidos.da_conta(eu["id"]) if cliente else pedidos.meus()[0]
        try:
            programa["ativos"] = ativos.ler_todos()
        except (OSError, RuntimeError) as erro:
            programa["erro_ativos"] = str(erro)
        codigo = ativos.codigo_deste(self.inv)
        programa["este"] = next((a for a in programa["ativos"] if a["id"] == codigo), None)
        if cliente:
            return telas_entrar.pagina_cliente(dict(programa, ativos=[]), self.inv)
        try:
            programa["fila"], programa["correio"] = fila.ler(), correio.ler()
        except (OSError, RuntimeError) as erro:
            programa["fila"], programa["correio"] = {"lista": [], "categorias": [], "achou": False, "erro": str(erro)}, None
        pagina = gerar_html(self.inv, programa)
        self.inv.pop("atualizado_de", None)  # as novidades aparecem uma vez só
        return pagina

    def _ler_se_precisar(self):
        """Aberto ao lado do relógio desde cedo, mostra os dados de agora, e não os da manhã."""
        with self.trava:
            comecar = self.lido_em is None or (self.inv is None and self.coleta["fase"] == "erro")
            if comecar:
                self.coleta = {"fase": "coletando", "etapas": [], "mensagem": ""}
                self.lido_em = time.monotonic()
        if comecar:
            self.coletar()
        elif self.inv and time.monotonic() - self.lido_em > LEITURA_VELHA:
            self.verificar_drivers({})

    # ---------- login ----------

    def conta(self):
        return contas.da_sessao(self.sessao)

    def exigir_conta(self, rota=""):
        """A conta conectada, se ela pode usar essa rota."""
        conta = self.conta()
        if not conta:
            raise SemLogin("entre com a sua conta")
        if conta["papel"] == contas.CLIENTE and rota not in DO_CLIENTE:
            raise SemPermissao("a sua conta é de cliente e só cuida dos seus chamados")
        if rota in SO_ADMIN and conta["papel"] != contas.ADMIN:
            raise SemPermissao("só o administrador pode fazer isso")
        return conta

    def entrar(self, dados):
        self.sessao = contas.entrar(contas.conferir_acesso(dados.get("usuario"), dados.get("senha"))["id"], bool(dados.get("lembrar")))
        return {"ok": True}

    @staticmethod
    def _iguais(dados):
        if dados.get("senha") != dados.get("repetir"):
            raise ValueError("as duas senhas estão diferentes")

    def criar_primeira(self, dados):
        self._iguais(dados)
        conta = contas.criar(dados.get("nome"), dados.get("usuario"), dados.get("senha"), contas.ADMIN, primeira=True, email=dados.get("email"))
        self.sessao = contas.entrar(conta["id"])
        return {"ok": True}

    def cadastrar(self, dados):
        """Qualquer pessoa cria a própria conta, e ela é sempre de cliente. Quem muda o papel é o administrador."""
        if not contas.tem_conta():
            raise RuntimeError("primeiro, o administrador precisa criar a conta dele")
        self._iguais(dados)
        conta = contas.criar(dados.get("nome"), "", dados.get("senha"), contas.CLIENTE, email=dados.get("email"), setor=dados.get("setor"))
        self.sessao = contas.entrar(conta["id"])
        return {"ok": True}

    def esqueci(self, dados):
        senhas.pedir(dados.get("usuario"))
        return {"enviado": True}

    def redefinir(self, dados):
        self.sessao = contas.entrar(contas.usar_codigo(dados.get("usuario"), dados.get("codigo"), dados.get("senha"))["id"])
        return {"ok": True}

    def sair_da_conta(self, _dados):
        antes, self.sessao = self.sessao, ""
        contas.sair(antes)
        return {"ok": True}

    def codigo_para_mim(self, _dados):
        eu = self.conta()
        if not eu["email"]:
            raise ValueError("cadastre o seu e-mail primeiro")
        senhas.pedir(eu["email"])
        return {"recado": f"Código enviado para {eu['email']}. Ele vale por {contas.VALE_MINUTOS} minutos.", "manter": True}

    def redefinir_minha(self, dados):
        contas.usar_codigo(self.conta()["usuario"], dados.get("codigo"), dados.get("nova"), manter=self.sessao)
        return {"recado": "Senha trocada."}

    def mudar_minha_senha(self, dados):
        """Com a senha atual: vale enquanto não dá para mandar o código por e-mail."""
        eu = self.conta()
        if eu["email"] and senhas.disponivel():
            raise ValueError("use o código que vai para o seu e-mail")
        try:
            contas.conferir_acesso(eu["usuario"], dados.get("atual"))
        except contas.Bloqueado:
            raise
        except ValueError:
            raise ValueError("a senha atual está errada") from None
        contas.trocar_senha(eu["id"], dados.get("nova"), manter=self.sessao)
        return {"recado": "Senha trocada."}

    def mudar_meus_dados(self, dados):
        """O e-mail recebe o código de senha, então mudar pede a senha atual."""
        eu = self.conta()
        try:
            contas.conferir_acesso(eu["usuario"], dados.get("atual"))
        except contas.Bloqueado:
            raise
        except ValueError:
            raise ValueError("a senha atual está errada") from None
        contas.mudar_dados(eu["id"], dados.get("email"), dados.get("setor"))
        return {"ok": True}

    def nova_conta(self, dados):
        contas.criar(dados.get("nome"), dados.get("usuario"), dados.get("senha"), dados.get("papel"), email=dados.get("email"))
        return {"ok": True}

    def mudar_conta(self, dados):
        contas.mudar(dados.get("id"), dados.get("papel"), dados.get("ativa"))
        return {"ok": True}

    def trocar_senha_de(self, dados):
        contas.trocar_senha(dados.get("id"), dados.get("nova"))
        return {"recado": "Senha trocada."}

    def excluir_conta(self, dados):
        contas.excluir(dados.get("id"), self.conta()["id"])
        return {"ok": True}

    def salvar_correio(self, dados):
        """Só guarda depois que o teste sai de verdade."""
        novo = correio.montar(dados)
        correio.mandar_teste(self.conta()["email"] or novo["de"], novo)
        correio.salvar(novo)
        senhas.anunciar(socket.gethostname())
        return {"ok": True}

    def apagar_correio(self, _dados):
        correio.apagar()
        if not correio.configurado() and senhas.quem_envia() == socket.gethostname():
            senhas.anunciar("")
        return {"ok": True}

    # ---------- chamados da equipe ----------

    def ver_fila(self, _dados):
        return {"lista": telas_chamados.lista(fila.ler())}

    def fechar_chamado(self, dados):
        return fila.fechar(dados, self.conta()["nome"])

    def editar_chamado(self, dados):
        return fila.editar(dados, self.conta()["nome"])

    def reabrir_chamado(self, dados):
        return fila.reabrir(dados, self.conta()["nome"])

    # ---------- programas da equipe e espaço em disco ----------

    def programas_equipe(self, _dados):
        todos = ativos.ler_todos()
        lista = programas.da_equipe(todos)
        return {"lista": telas.programas_da_equipe(lista, len({o["id"] for p in lista for o in p["onde"]}))}

    def programa_quem(self, dados):
        programa = next((p for p in programas.da_equipe(ativos.ler_todos()) if p["chave"] == dados.get("chave")), None)
        if not programa:
            raise ValueError("esse programa não está mais na lista")
        return {"nome": programa["nome"], "onde": [{k: o[k] for k in ("maquina", "responsavel", "versao")} for o in programa["onde"]]}

    def programa_permitir(self, dados):
        programas.permitir(dados.get("chave"), bool(dados.get("permitido")))
        return {"ok": True}

    def medir_espaco(self, _dados):
        with self.trava:
            if self.estado_espaco["fase"] != "medindo":
                self.estado_espaco = {"fase": "medindo", "etapa": "Começando"}
                threading.Thread(target=self._medir_espaco, daemon=True).start()
        return {"ok": True}

    def _medir_espaco(self):
        try:
            self.estado_espaco = dict(espaco.medir(lambda etapa: self.estado_espaco.update(etapa=etapa)), fase="fim")
        except Exception as erro:  # qualquer falha precisa aparecer na tela
            self.estado_espaco = {"fase": "erro", "mensagem": str(erro)}

    def ver_espaco(self, _dados):
        return self.estado_espaco

    def limpar_temporarios(self, _dados):
        return espaco.limpar()

    def esvaziar_lixeira(self, _dados):
        return espaco.esvaziar_lixeira()

    # ---------- o que os botões fazem ----------

    def ver_coleta(self, _dados):
        return dict(self.coleta, aviso=self.bandeja.ultimo_aviso)

    def verificar_drivers(self, _dados):
        """Lê tudo de novo, mantendo a tela aberta."""
        with self.trava:
            if self.coleta["fase"] == "pronto":
                self.coleta = {"fase": "drivers", "etapas": [], "mensagem": ""}
                self.inv = dict(self.inv, drivers=dict(self.inv["drivers"], verificacao="consultando"))
                self.coletar()
        return {"ok": True}

    def instalar_drivers(self, dados):
        """Só aceita drivers que o Windows Update ofereceu nesta verificação."""
        oferecidos = {d["uid"] for d in self.inv["drivers"]["lista"] if d.get("uid")}
        codigos = [c for c in dados.get("codigos", []) if c in oferecidos]
        if not codigos:
            raise RuntimeError("esses drivers não estão mais na lista. Clique em Verificar de novo")
        with self.trava:
            if self.instalando:
                raise RuntimeError("já existe uma instalação em andamento")
            self.instalando = True
        self.estado_drivers = {"fase": "permissao"}
        threading.Thread(target=self._instalar_drivers, args=(codigos,), daemon=True).start()
        return {"ok": True}

    def _instalar_drivers(self, codigos):
        try:
            self.estado_drivers = dict(instalar_drivers.pedir(codigos))
        except Exception as erro:  # qualquer falha precisa aparecer na tela
            self.estado_drivers = {"fase": "fim", "erro": f"Não deu para instalar: {erro}."}
        else:
            self.verificar_drivers({})
        finally:
            self.instalando = False

    def ver_drivers(self, _dados):
        if self.instalando and self.estado_drivers["fase"] != "fim":
            anotado = instalar_drivers.ler_estado()
            # 'fim' só vale quando a cópia com permissão terminou de verdade
            return dict(anotado, fase="instalando") if anotado.get("fase") == "fim" else anotado or self.estado_drivers
        return self.estado_drivers

    def instalar_ferramenta(self, dados):
        qual = str(dados.get("id"))
        with self.trava:
            if self.instalando:
                raise RuntimeError("já existe uma instalação em andamento")
            self.instalando = True
        self.estado_ferramenta = {"fase": "instalando"}
        threading.Thread(target=self._instalar_ferramenta, args=(qual,), daemon=True).start()
        return {"ok": True}

    def _instalar_ferramenta(self, qual):
        try:
            aviso = fabricantes.instalar_ferramenta(qual)
            self.estado_ferramenta = {"fase": "fim", "erro": "", "aviso": aviso, "aberta": fabricantes.abrir_ferramenta(qual)}
        except Exception as erro:  # qualquer falha precisa aparecer na tela
            self.estado_ferramenta = {"fase": "fim", "erro": str(erro)}
        finally:
            self.instalando = False

    def ver_ferramenta(self, _dados):
        return self.estado_ferramenta

    def pedir_ajuda(self, dados):
        if self.inv is None:
            raise RuntimeError("espere a leitura da máquina terminar")
        return pedidos.enviar(dados, ativos.codigo_deste(self.inv), self.inv["sistema"]["maquina"], self.conta())

    def avaliar_pedido(self, dados):
        eu = self.conta()
        return pedidos.avaliar(dados.get("id"), dados, eu["id"] if eu["papel"] == contas.CLIENTE else None)

    def ver_pedidos(self, _dados):
        eu = self.conta()
        return {"lista": telas.lista_pedidos(pedidos.da_conta(eu["id"]) if eu["papel"] == contas.CLIENTE else pedidos.meus()[0])}

    def abrir_no_windows(self, dados):
        """Telas do Windows que resolvem um problema. Só estas: o endereço nunca vem da página."""
        onde = {"espaco": "ms-settings:storagesense", "seguranca": "windowsdefender:", "atualizar": "ms-settings:windowsupdate"}.get(dados.get("qual"))
        if not onde or not hasattr(os, "startfile"):
            raise RuntimeError("só funciona no Windows")
        os.startfile(onde)
        return {"ok": True}

    def reiniciar(self, _dados):
        if sys.platform != "win32":
            raise RuntimeError("só funciona no Windows")
        subprocess.run(["shutdown", "/r", "/t", "30"], check=True, stdin=subprocess.DEVNULL, capture_output=True,
                       creationflags=subprocess.CREATE_NO_WINDOW)
        return {"ok": True}

    def mudar_config(self, dados):
        if set(dados) - {"modo"}:  # claro ou escuro tem botão na barra, para todo mundo
            self.exigir_conta()
        novo = config.salvar(**{k: str(v) for k, v in dados.items() if k in ("cor", "modo", "chamados_auto", "relogio", "atualizar_sozinho")})
        if "relogio" in dados and instalar.no_exe():
            self.bandeja.mostrar() if self.fica_no_relogio() else self.bandeja.esconder()
        return novo

    def mudar_inicio(self, dados):
        if not instalar.esta_instalado():
            raise RuntimeError("instale o programa primeiro")
        instalar.mudar_inicio(dados.get("quando"))
        return {"ok": True}

    def escolher_pasta(self, dados):
        contas.trocar_pasta(lambda: ativos.escolher_pasta(dados.get("caminho")))
        if correio.configurado() and not senhas.quem_envia():
            senhas.anunciar(socket.gethostname())
        if self.inv:
            ativos.registrar_este_computador(self.inv)
        self._enviar_sozinho()
        return {"ok": True}

    def enviar_chamados(self, dados):
        endereco = chamados.arrumar_endereco(dados.get("endereco"))
        enviadas = chamados.enviar(endereco, ativos.ler_todos())
        config.salvar(chamados=endereco, chamados_auto="sim" if dados.get("sozinho") else "")
        return {"enviadas": enviadas, "endereco": endereco}

    def distribuir(self, _dados):
        """Deixa o programa na pasta da equipe, para instalar nos outros computadores."""
        if not instalar.no_exe():
            raise RuntimeError("só funciona no .exe")
        destino = Path(config.carregar()["pasta_equipe"]) / atualizar.ARQUIVO
        provisorio = destino.with_suffix(".tmp")
        shutil.copyfile(sys.executable, provisorio)
        provisorio.replace(destino)
        return {"caminho": str(destino)}

    def abrir_relatorios(self, _dados):
        if not hasattr(os, "startfile"):
            raise RuntimeError(f"os relatórios estão em {pasta_relatorios()}")
        os.startfile(pasta_relatorios())
        return {"ok": True}

    def salvar_ativo(self, dados):
        ativos.salvar_ativo(dados)
        self._enviar_sozinho()
        return {"ok": True}

    def dar_baixa(self, dados):
        ativos.dar_baixa(dados.get("id"), dados.get("baixado"))
        self._enviar_sozinho()
        return {"ok": True}

    def entregar(self, dados):
        ativos.entregar(dados.get("id"), dados)
        self._enviar_sozinho()
        return {"ok": True}

    def devolver(self, dados):
        ativos.devolver(dados.get("id"), dados)
        self._enviar_sozinho()
        return {"ok": True}

    # ---------- estoque e licenças ----------

    def salvar_peca(self, dados):
        estoque.salvar_peca(dados, self.exigir_conta()["nome"])
        return {"ok": True}

    def arquivar_peca(self, dados):
        estoque.arquivar(dados.get("id"))
        return {"ok": True}

    def movimentar_peca(self, dados):
        estoque.movimentar(dados, self.exigir_conta()["nome"])
        self._enviar_sozinho()
        return {"ok": True}

    def anotar_servico(self, dados):
        estoque.anotar_servico(dados, self.exigir_conta()["nome"])
        self._enviar_sozinho()
        return {"ok": True}

    def ver_manutencao(self, dados):
        lista = estoque.da_maquina(dados.get("id"))
        return {"lista": [dict(m, custo=estoque.reais(m["custo"]) if m["custo"] else "") for m in lista], "total": estoque.reais(sum(m["custo"] for m in lista))}

    def salvar_licenca(self, dados):
        licencas.salvar(dados)
        self._enviar_sozinho()
        return {"ok": True}

    def excluir_licenca(self, dados):
        licencas.excluir(dados.get("id"))
        self._enviar_sozinho()
        return {"ok": True}

    def importar(self, dados):
        resultado = ativos.importar(str(dados.get("nome", "")), str(dados.get("conteudo", "")))
        self._enviar_sozinho()
        return resultado

    def instalar_programa(self, dados):
        fechar_outro(self.endereco)
        exe = instalar.instalar(bool(dados.get("area")), str(dados.get("inicio", "nao")))
        atualizar.reabrir(exe, self.veio_de)
        threading.Timer(3, self.fim.set).start()
        return {"ok": True}

    def so_abrir(self, _dados):
        with self.trava:
            if self.perguntar_instalar:
                self.perguntar_instalar = False
                self.coletar()
        if self.fica_no_relogio():
            self.bandeja.mostrar()
        return {"ok": True}

    def sair(self, _dados):
        self.fim.set()
        return {"ok": True}

    def versao(self, _dados):
        info = atualizar.procurar()
        return {"versao": info["versao"], "nova": info["nova"]}

    def atualizar(self, _dados):
        with self.trava:
            if self.estado["fase"] == "baixando":
                return self.estado
            self.estado = {"fase": "baixando", "pct": 0, "mensagem": ""}
        # A janela se fecha sozinha antes do fim, então quem estava aberto é decidido agora.
        self.reabrir_com = [] if self.janelas or not self.bandeja.visivel else [instalar.SEGUNDO_PLANO]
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

    def _reabrir_e_sair(self):
        self.bandeja.esconder()
        time.sleep(0.5)
        atualizar.reabrir(argumentos=self.reabrir_com)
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
        acoes = {"coleta": self.ver_coleta, "config": self.mudar_config, "inicio": self.mudar_inicio,
                 "pasta": self.escolher_pasta, "distribuir": self.distribuir, "abrir-relatorios": self.abrir_relatorios,
                 "ativo": self.salvar_ativo, "baixa": self.dar_baixa, "entregar": self.entregar, "devolver": self.devolver, "importar": self.importar,
                 "instalar": self.instalar_programa, "so-abrir": self.so_abrir, "sair": self.sair, "chamados": self.enviar_chamados,
                 "drivers-instalar": self.instalar_drivers, "drivers-estado": self.ver_drivers, "reiniciar": self.reiniciar,
                 "verificar-drivers": self.verificar_drivers, "ferramenta": self.instalar_ferramenta,
                 "ferramenta-estado": self.ver_ferramenta, "pedir": self.pedir_ajuda, "pedidos": self.ver_pedidos, "abrir": self.abrir_no_windows,
                 "versao": self.versao, "atualizar": self.atualizar, "progresso": self.progresso,
                 "print": self.tirar_print, "relatorio": self.enviar_relatorio,
                 "entrar": self.entrar, "criar": self.criar_primeira, "cadastrar": self.cadastrar, "esqueci": self.esqueci, "redefinir": self.redefinir, "conta-sair": self.sair_da_conta, "conta-senha": self.mudar_minha_senha,
                 "conta-nova": self.nova_conta, "conta-mudar": self.mudar_conta, "conta-trocar": self.trocar_senha_de, "conta-excluir": self.excluir_conta, "conta-codigo": self.codigo_para_mim, "conta-redefinir": self.redefinir_minha, "conta-dados": self.mudar_meus_dados,
                 "correio": self.salvar_correio, "correio-apagar": self.apagar_correio, "fila": self.ver_fila, "fila-fechar": self.fechar_chamado, "fila-editar": self.editar_chamado, "fila-reabrir": self.reabrir_chamado, "avaliar": self.avaliar_pedido,
                 "programas-equipe": self.programas_equipe, "programa-quem": self.programa_quem, "programa-permitir": self.programa_permitir,
                 "peca": self.salvar_peca, "peca-arquivar": self.arquivar_peca, "movimento": self.movimentar_peca, "servico": self.anotar_servico, "manutencao": self.ver_manutencao,
                 "licenca": self.salvar_licenca, "licenca-excluir": self.excluir_licenca, "espaco": self.medir_espaco, "espaco-estado": self.ver_espaco, "limpar": self.limpar_temporarios, "lixeira": self.esvaziar_lixeira}

        if loja.na_loja():
            def recusar(_dados):
                raise RuntimeError(loja.RECUSA)
            acoes.update(dict.fromkeys(("atualizar", "distribuir", "drivers-instalar", "ferramenta", "inicio", "instalar"), recusar))
            acoes["versao"] = lambda _dados: {"versao": "", "nova": False}

        self.acoes = acoes

        class Tratador(BaseHTTPRequestHandler):
            def _rota(self):
                """Parte depois do código secreto, ou None se o pedido não veio da nossa página."""
                if self.headers.get("Host") != servidor.host:
                    return None
                partes = self.path.split("?")[0].split("/", 2)
                if len(partes) < 3 or not secrets.compare_digest(partes[1].encode(), servidor.codigo.encode()):
                    return None
                return partes[2]

            def _responder(self, corpo, tipo="application/json", codigo=200, anexo=""):
                self.send_response(codigo)
                self.send_header("Content-Type", tipo)
                self.send_header("Content-Length", str(len(corpo)))
                self.send_header("Cache-Control", "no-store")
                self.send_header("Referrer-Policy", "no-referrer")
                if anexo:
                    self.send_header("Content-Disposition", f'attachment; filename="{anexo}"')
                self.end_headers()
                self.wfile.write(corpo)

            def do_GET(self):
                rota = self._rota()
                if rota in PAGINAS_COM_LOGIN:
                    try:
                        servidor.exigir_conta()
                    except (OSError, RuntimeError, SemLogin, SemPermissao) as erro:
                        return self._responder(f"Não deu para abrir: {erro}.".encode(), "text/plain; charset=utf-8", 401)
                if rota == "":
                    self._responder(servidor.pagina().encode("utf-8"), "text/html; charset=utf-8")
                elif rota == "vivo":
                    self._acompanhar_janela()
                elif rota == "painel.html":
                    pagina = gerar_painel(dos_ativos(ativos.ler_todos()), config.carregar())
                    self._responder(pagina.encode("utf-8"), "text/html; charset=utf-8")
                elif rota == "ativos.xlsx":
                    self._responder(ativos.planilha(ativos.ler_todos()), anexo="inventario-de-ativos.xlsx",
                                    tipo="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
                elif rota == "termo.pdf":
                    self._termo()
                elif rota == "etiquetas.pdf":
                    self._etiquetas()
                elif rota == "print.png" and servidor.print.is_file():
                    self._responder(servidor.print.read_bytes(), "image/png")
                else:
                    self._responder(b"{}", codigo=404)

            def _termo(self):
                pedido = {k: v[0] for k, v in parse_qs(urlsplit(self.path).query).items()}
                try:
                    ativo, entrega = ativos.buscar_entrega(pedido.get("id"), int(pedido.get("n", "0")))
                    devolucao = pedido.get("tipo") == "devolucao" and bool(entrega["devolvido"])
                    corpo = termo.pdf(termo.pagina(ativo, entrega, devolucao))
                except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as erro:
                    return self._responder(f"Não deu para gerar o termo: {erro}.".encode(), "text/plain; charset=utf-8", 500)
                self._responder(corpo, "application/pdf", anexo=f"termo-de-{'devolucao' if devolucao else 'entrega'}-{entrega['entregue']}.pdf")

            def _etiquetas(self):
                codigo = parse_qs(urlsplit(self.path).query).get("id", [""])[0]
                try:
                    escolhidos = [a for a in ativos.ler_todos() if (a["id"] == codigo if codigo else not a["baixado"] and a["quantidade"] == 1)]
                    corpo = termo.pdf(etiqueta.pagina(escolhidos))
                except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as erro:
                    return self._responder(f"Não deu para gerar as etiquetas: {erro}.".encode(), "text/plain; charset=utf-8", 500)
                self._responder(corpo, "application/pdf", anexo="etiqueta.pdf" if codigo else "etiquetas.pdf")

            def _acompanhar_janela(self):
                """Conexão que fica aberta enquanto a janela existir. Quando ela cai, a janela fechou."""
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                with servidor.trava:
                    servidor.janelas += 1
                    servidor.avisar_ao_fechar = True
                try:
                    while not servidor.fim.wait(1.5):
                        self.wfile.write(b": aberto\n\n")
                        self.wfile.flush()
                except OSError:
                    pass
                finally:
                    with servidor.trava:
                        servidor.janelas -= 1
                        servidor.sem_janela_desde = time.monotonic()

            def do_POST(self):
                rota = self._rota()
                acao = acoes.get(rota)
                # Lê antes de recusar: responder com dados por ler faz o Windows derrubar a conexão.
                tamanho = min(int(self.headers.get("Content-Length") or 0), {"importar": 12_000_000, "pedir": 14_000_000}.get(rota, 20000))
                enviado = self.rfile.read(tamanho)
                if not acao:
                    return self._responder(b"{}", codigo=404)
                try:
                    if rota not in SEM_LOGIN:
                        servidor.exigir_conta(rota)
                    resposta, codigo = acao(json.loads(enviado or b"{}")), 200
                except SemLogin as erro:
                    resposta, codigo = {"erro": str(erro)}, 401
                except SemPermissao as erro:
                    resposta, codigo = {"erro": str(erro)}, 403
                except Exception as erro:
                    resposta, codigo = {"erro": str(erro)}, 500
                self._responder(json.dumps(resposta).encode(), codigo=codigo)

            def log_message(self, *_):
                pass

        return Tratador


def atualizar_ativos(tentativas):
    """Lê o básico deste computador e atualiza a lista de ativos, sem consultar a internet nem abrir janela."""
    inv = coleta.coletar_basico()
    historico.anotar(inv)
    inv["drivers"] = drivers.coletar_drivers(inv["maquina"], consultar_internet=False)
    for n in range(tentativas):  # a rede pode demorar um pouco depois de ligar
        try:
            ativos.registrar_este_computador(inv)
            chamados.enviar_sozinho(config.carregar(), ativos.ler_todos())
            return
        except (OSError, RuntimeError):
            if n + 1 < tentativas:
                time.sleep(15)


def pasta_relatorios():
    pasta = config.pasta_dados() / "relatorios"
    pasta.mkdir(exist_ok=True)
    return pasta


def salvar_relatorios(inv, com_csv=True):
    pasta, nome = pasta_relatorios(), inv["sistema"]["maquina"]
    salvar_json(inv, pasta / f"{nome}.json")
    salvar_html(inv, pasta / f"{nome}.html")
    if com_csv:
        salvar_csv(inv, pasta / "inventario.csv")


# ---------- uma janela só ----------

def _chamar(endereco, acao):
    pedido = urllib.request.Request(endereco + acao, b"{}")
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(pedido, timeout=3) as resposta:
        return json.load(resposta)


def ja_aberto():
    """Endereço do programa que já está aberto, ou ''."""
    endereco = str(config.ler_json(config.pasta_dados() / "sessao.json").get("endereco") or "")
    if not endereco.startswith("http://127.0.0.1:"):
        return ""
    try:
        _chamar(endereco, "coleta")
        return endereco
    except (OSError, ValueError):
        return ""


def fechar_outro(meu):
    """Antes de instalar por cima, fecha o programa que estiver aberto."""
    outro = ja_aberto()
    if outro and outro != meu:
        _chamar(outro, "sair")
        for _ in range(20):
            time.sleep(0.5)
            if not ja_aberto():
                break
        time.sleep(3)  # o arquivo do programa ainda demora um pouco para ser solto


def anotar_sessao(endereco):
    config.gravar_json(config.pasta_dados() / "sessao.json", {"endereco": endereco})
