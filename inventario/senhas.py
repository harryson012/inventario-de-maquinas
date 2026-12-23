"""O código de senha que vai por e-mail, enviado deste computador ou pelo que tem o e-mail configurado."""

from . import config, contas, correio, recados

QUEM_ENVIA = "correio-da-equipe.json"  # na pasta da equipe: diz só qual computador envia, nunca a senha do e-mail
ESPERA = 35  # segundos


def _marca():
    return recados.pasta().with_name(QUEM_ENVIA)


def anunciar(computador):
    """Conta aos outros computadores que os códigos saem daqui. Vazio, que não saem mais."""
    if computador:
        config.gravar_json(_marca(), {"computador": computador})
    else:
        _marca().unlink(missing_ok=True)


def quem_envia():
    return str(config.ler_json(_marca()).get("computador") or "")


def disponivel():
    try:
        return correio.configurado() or bool(quem_envia())
    except RuntimeError:
        return False


def enviar(quem):
    """Manda o código para o e-mail da conta. Se ela não existe, não faz nada e não conta isso a ninguém."""
    conta = contas.achar(quem)
    if not conta or not conta["email"]:
        return
    try:
        conta, codigo = contas.preparar_codigo(conta["id"])
    except contas.MuitosCodigos:
        return  # o último ainda vale, e a tela já diz para esperar
    correio.mandar_codigo(conta["email"], conta["nome"], codigo, contas.VALE_MINUTOS)


def pedir(quem):
    quem = str(quem or "").strip()[:120]
    if not quem:
        raise ValueError("escreva o seu e-mail ou usuário")
    if correio.configurado():
        return enviar(quem)
    computador = quem_envia()
    if not computador:
        raise RuntimeError("o envio de e-mail ainda não foi configurado. Peça ao administrador para trocar a sua senha")
    feito = recados.mandar({"tipo": recados.SENHA, "quem": quem}, ESPERA, desistir=True)
    if feito is None:
        raise RuntimeError(f"o computador que envia os e-mails ({computador}) não respondeu. Ele precisa estar ligado, com o Inventário aberto ou ao lado do relógio")
    if feito["erro"]:
        raise RuntimeError(feito["erro"])


def atender():
    """Roda de tempos em tempos no computador que tem o e-mail."""
    if correio.tem_arquivo() and correio.configurado():
        recados.atender(recados.SENHA, lambda d: enviar(d.get("quem")))
