"""A porta do programa: entrar, criar a primeira conta e recuperar a senha. Nada do inventário aparece antes disso.

Quem só precisa de suporte não tem conta: dali mesmo dá para pedir ajuda e ver a resposta.
"""

import socket

from . import __version__, contas
from .config import NOME  # o título: é por ele que o programa reconhece a própria janela
from .relatorio import _janela_avaliar, _marca, _e, moldura
from .telas import ajuda
from .visual import SCRIPT, SCRIPT_AJUDA, SCRIPT_ENTRAR, SCRIPT_PROGRAMA, icone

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


def _campo(nome, rotulo, tipo="text", extra="", ao_lado=""):
    ver = f"<button type='button' class='ver' aria-label='Mostrar a senha' aria-pressed='false'>{icone('olho')}</button>" if tipo == "password" else ""
    return (f"<div class='linha-campo'><div class='rotulo'><label for='l-{nome}'>{rotulo}</label>{ao_lado}</div><div class='com-ver'><input class='campo' id='l-{nome}' name='{nome}' type='{tipo}' required maxlength='200' {extra}>{ver}</div>"
            + ("<p class='maiusculas' hidden>A tecla Caps Lock está ligada.</p>" if tipo == "password" else "") + "</div>")


def _form(acao, titulo, texto, campos, botao, fim="", escondido=False):
    return (f"<form data-login='{acao}'{' hidden' if escondido else ''}><h1>{titulo}</h1><p class='conta-de'>{texto}</p><p class='recado' role='alert'></p>{campos}<button class='btn largo'><span>{botao}</span></button>{fim}</form>")


def _forca():
    return "<div class='forca' data-forca='l-senha' aria-live='polite'><i></i><i></i><i></i><span>Use 8 caracteres ou mais</span></div>"


def _corpo(programa):
    minimo = f"minlength='{contas.MINIMO_SENHA}' autocomplete='new-password'"
    if programa["erro_contas"]:
        erro = programa["erro_contas"]
        return (f"<div><h1>Não deu para abrir as contas</h1><p class='conta-de'>{_e(erro[:1].upper() + erro[1:])}.</p>"
                "<button class='btn largo' type='button' data-de-novo><span>Tentar de novo</span></button></div>")
    if not programa["tem_conta"]:
        return _form("criar", "Crie a sua conta", "É a primeira deste inventário, então ela será a do administrador, que cadastra as outras.",
                     _campo("nome", "Seu nome", extra="autocomplete='name' autofocus") + _campo("usuario", "Usuário", extra="autocapitalize='none' autocomplete='username' placeholder='Ex.: harry'")
                     + _campo("senha", "Senha", "password", minimo) + _forca() + _campo("repetir", "Repita a senha", "password", "autocomplete='new-password'"), "Criar conta")
    lembrar = f"<label class='marcar'><input type='checkbox' name='lembrar'>Continuar conectado por {contas.DIAS_LEMBRADO} dias</label>"
    entrar = _form("entrar", "Entre na sua conta", "Use o usuário que o administrador criou para você.",
                   _campo("usuario", "Usuário", extra="autocapitalize='none' autocomplete='username' autofocus") + _campo("senha", "Senha", "password", "autocomplete='current-password'", "<button type='button' class='elo' data-trocar>Esqueci a senha</button>") + lembrar, "Entrar")
    recuperar = _form("recuperar", "Crie uma senha nova", "Use o código que apareceu quando a conta foi criada. Se não tem o código, um administrador pode trocar a sua senha em Ajustes.",
                      _campo("usuario", "Usuário", extra="autocapitalize='none' autocomplete='username'").replace("l-usuario", "l-usuario-r") + _campo("codigo", "Código de recuperação", extra="autocomplete='off' placeholder='XXXXX-XXXXX-XXXXX-XXXXX'")
                      + _campo("senha", "Senha nova", "password", minimo).replace("l-senha", "l-senha-r"), "Trocar a senha", "<button type='button' class='elo centro' data-trocar>Voltar para entrar</button>", True)
    return entrar + recuperar


def pagina_entrar(programa):
    corpo = f"""<div class='porta'><section class='entrada'><header>{_marca()}{MODO}</header><main>{_corpo(programa)}
<div id='codigo-novo' hidden><h1>Guarde este código</h1><p class='conta-de'>Ele troca a senha da conta se ela for esquecida, e aparece só esta vez. Anote num lugar seguro, fora deste computador.</p>
<p class='codigo' id='codigo'></p><button type='button' class='btn claro largo' id='copiar-codigo'><span>Copiar</span></button><button type='button' class='btn largo' id='codigo-ok'><span>Já guardei, continuar</span></button></div>
<p class='sem-conta'>Só precisa de suporte? <a href='?ajuda'>Peça ajuda sem entrar</a></p></main>
<footer>Versão {__version__}. <a href='{PRIVACIDADE}' target='_blank' rel='noopener'>Privacidade</a></footer></section>
<aside class='vitrine'>{_montado()}<p>Cada computador da equipe,<br>peça por peça.</p><small>Este computador: {_e(socket.gethostname())}</small></aside></div>"""
    return moldura(NOME, "", corpo, [SCRIPT_PROGRAMA, SCRIPT, SCRIPT_ENTRAR], programa["config"], solta=True)


def pagina_ajuda(programa, inv):
    """Pedir ajuda sem conta: só o pedido e as respostas deste computador."""
    if inv is None:
        corpo = "<div class='palco'><section class='cartao'><h1>Só um instante</h1><p id='situacao' role='status'>Lendo os dados deste computador, que vão junto com o pedido.</p><ul class='etapas' id='etapas'></ul></section></div>"
        from .visual import SCRIPT_ABERTURA
        return moldura(NOME, "", corpo, [SCRIPT_PROGRAMA, SCRIPT, SCRIPT_ABERTURA], programa["config"], _voltar())
    return moldura(NOME, "", f"<div class='vista entra' id='v-ajuda'>{ajuda(programa, inv)}</div>{_janela_avaliar()}", [SCRIPT_PROGRAMA, SCRIPT, SCRIPT_AJUDA], programa["config"], _voltar())


def _voltar():
    return f"<a class='btn claro mini' href='?' style='margin-left:auto'>Entrar na conta</a>{MODO}"
