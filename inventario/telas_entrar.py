"""A porta do programa: entrar, criar a conta e trocar a senha com o código do e-mail. Nada do inventário aparece antes disso.

Quem cria a conta aqui é cliente: abre chamados, acompanha os dele e pode reabrir. A tela dele também fica neste arquivo.
"""

import socket

from . import __version__, contas
from .config import NOME  # o título: é por ele que o programa reconhece a própria janela
from .relatorio import _janela_avaliar, _marca, _e, moldura
from .telas import ajuda, minha_conta
from .visual import SCRIPT, SCRIPT_ABERTURA, SCRIPT_AJUDA, SCRIPT_CONTAS, SCRIPT_ENTRAR, SCRIPT_PROGRAMA, icone

PRIVACIDADE = "https://github.com/harryson012/inventario-de-maquinas/blob/main/PRIVACIDADE.md"
MODO = f"<button class='modo' title='Modo claro ou escuro' aria-label='Trocar entre modo claro e escuro'>{icone('modo')}</button>"

# Um monitor feito de peças: v moldura, t tela, c marca de certo, p pé.
DESENHO = """
vvvvvvvvvvvvvv
vttttttttttttv
vttttttttttctv
vtttttttttcctv
vtctttttcccttv
vtccttcccttttv
vttccccctttttv
vtttcctttttttv
vttttttttttttv
vvvvvvvvvvvvvv
.....pppp.....
.....pppp.....
...pppppppp...
"""


def _montado():
    """As peças caem de baixo para cima, uma fileira de cada vez."""
    linhas = DESENHO.split()
    pecas = "".join(f"<i class='{'' if c == '.' else 'b-' + c}' style='--l:{len(linhas) - y};--c:{x}'></i>" for y, linha in enumerate(linhas) for x, c in enumerate(linha))
    return f"<div class='montado' aria-hidden='true'>{pecas}</div>"


def _campo(nome, rotulo, tipo="text", extra="", ao_lado="", chave="", falta=True):
    ver = f"<button type='button' class='ver' aria-label='Mostrar a senha' aria-pressed='false'>{icone('olho')}</button>" if tipo == "password" else ""
    chave = f"l-{nome}{chave}"
    return (f"<div class='linha-campo'><div class='rotulo'><label for='{chave}'>{rotulo}</label>{ao_lado}</div><div class='com-ver'><input class='campo' id='{chave}' name='{nome}' type='{tipo}'{' required' if falta else ''} maxlength='200' {extra}>{ver}</div>"
            + ("<p class='maiusculas' hidden>A tecla Caps Lock está ligada.</p>" if tipo == "password" else "") + "</div>")


def _form(acao, titulo, texto, campos, botao, fim="", escondido=False):
    return (f"<form data-login='{acao}'{' hidden' if escondido else ''}><h1>{titulo}</h1><p class='conta-de'>{texto}</p><p class='recado' role='alert'></p>{campos}<button class='btn largo'><span>{botao}</span></button>{fim}</form>")


def _forca(chave=""):
    return f"<div class='forca' data-forca='l-senha{chave}' aria-live='polite'><i></i><i></i><i></i><span>Use 8 caracteres ou mais</span></div>"


def _corpo(programa):
    minimo = f"minlength='{contas.MINIMO_SENHA}' autocomplete='new-password'"
    if programa["erro_contas"]:
        erro = programa["erro_contas"]
        return (f"<div><h1>Não deu para abrir as contas</h1><p class='conta-de'>{_e(erro[:1].upper() + erro[1:])}.</p>"
                "<button class='btn largo' type='button' data-de-novo><span>Tentar de novo</span></button></div>")
    sem_corretor = "autocapitalize='none' spellcheck='false'"
    if not programa["tem_conta"]:
        return _form("criar", "Crie a sua conta", "É a primeira da equipe neste inventário, então ela será a do administrador, que cuida das outras.",
                     _campo("nome", "Seu nome", extra="autocomplete='name' autofocus") + _campo("email", "E-mail", "email", f"{sem_corretor} autocomplete='email'") + _campo("usuario", "Usuário", extra=f"{sem_corretor} autocomplete='username' placeholder='Ex.: harry'")
                     + _campo("senha", "Senha", "password", minimo) + _forca() + _campo("repetir", "Repita a senha", "password", "autocomplete='new-password'"), "Criar conta")
    voltar = "<button type='button' class='elo centro' data-ir='entrar'>Voltar para entrar</button>"
    lembrar = f"<label class='marcar'><input type='checkbox' name='lembrar'>Continuar conectado por {contas.DIAS_LEMBRADO} dias</label>"
    entrar = _form("entrar", "Entre na sua conta", "Para abrir um chamado, acompanhar a resposta ou cuidar das máquinas.",
                   _campo("usuario", "E-mail ou usuário", extra=f"{sem_corretor} autocomplete='username' autofocus") + _campo("senha", "Senha", "password", "autocomplete='current-password'", "<button type='button' class='elo' data-ir='esqueci'>Esqueci a senha</button>") + lembrar, "Entrar",
                   "<p class='sem-conta'>Ainda não tem conta? <button type='button' class='elo' data-ir='cadastrar'>Criar conta</button></p>")
    cadastrar = _form("cadastrar", "Crie a sua conta", "Com ela você abre chamados, vê a resposta da equipe e reabre o que não ficou resolvido.",
                      _campo("nome", "Seu nome", extra="autocomplete='name'", chave="-c") + _campo("email", "E-mail", "email", f"{sem_corretor} autocomplete='email'", chave="-c") + _campo("setor", "Setor, se quiser", extra="autocomplete='off'", chave="-c", falta=False)
                      + _campo("senha", "Senha", "password", minimo, chave="-c") + _forca("-c") + _campo("repetir", "Repita a senha", "password", "autocomplete='new-password'", chave="-c"), "Criar conta",
                      "<p class='sem-conta'>Já tem conta? <button type='button' class='elo' data-ir='entrar'>Entrar</button></p>", True)
    esqueci = _form("esqueci", "Esqueceu a senha?", "Escreva o seu e-mail ou usuário. O código para criar uma senha nova chega no e-mail da conta.",
                    _campo("usuario", "E-mail ou usuário", extra=f"{sem_corretor} autocomplete='username'", chave="-e"), "Enviar código", voltar, True)
    redefinir = _form("redefinir", "Confira o seu e-mail", f"Se existe uma conta com e-mail para <b id='para-quem'></b>, o código acabou de ser enviado. Ele vale por {contas.VALE_MINUTOS} minutos. Não achou? Olhe também no spam.",
                      "<input type='hidden' name='usuario'>" + _campo("codigo", "Código do e-mail", extra="autocomplete='one-time-code' placeholder='000000'", ao_lado="<button type='button' class='elo' data-reenviar>Enviar outro</button>")
                      + _campo("senha", "Senha nova", "password", minimo, chave="-r") + _forca("-r"), "Trocar a senha e entrar", voltar, True)
    return entrar + cadastrar + esqueci + redefinir


def pagina_entrar(programa):
    corpo = f"""<div class='porta'><section class='entrada'><header>{_marca()}{MODO}</header><main>{_corpo(programa)}</main>
<footer>Versão {__version__}. <a href='{PRIVACIDADE}' target='_blank' rel='noopener'>Privacidade</a></footer></section>
<aside class='vitrine'>{_montado()}<p>Cada computador da equipe,<br>peça por peça.</p><small>Este computador: {_e(socket.gethostname())}</small></aside></div>"""
    return moldura(NOME, "", corpo, [SCRIPT_PROGRAMA, SCRIPT, SCRIPT_ENTRAR], programa["config"], solta=True)


def pagina_cliente(programa, inv):
    """Tudo o que o cliente vê: abrir um chamado, os chamados dele e a própria conta."""
    eu = programa["conta"]
    sair = f"<button class='btn claro mini' id='sair-da-conta' style='margin-left:auto'>Sair, {_e(eu['nome'].split(' ')[0])}</button>{MODO}"
    if inv is None:
        corpo = "<div class='palco'><section class='cartao'><h1>Só um instante</h1><p id='situacao' role='status'>Lendo os dados deste computador, que vão junto com o chamado.</p><ul class='etapas' id='etapas'></ul></section></div>"
        return moldura(NOME, "", corpo, [SCRIPT_PROGRAMA, SCRIPT, SCRIPT_CONTAS, SCRIPT_ABERTURA], programa["config"], sair)
    corpo = f"<div class='vista entra' id='v-ajuda'>{ajuda(programa, inv)}<div class='ajustes' style='margin-top:var(--e6)'><h2>Sua conta</h2><div class='folhas'>{minha_conta(programa)}</div></div></div>{_janela_avaliar()}"
    return moldura(NOME, "", corpo, [SCRIPT_PROGRAMA, SCRIPT, SCRIPT_AJUDA, SCRIPT_CONTAS], programa["config"], sair)
