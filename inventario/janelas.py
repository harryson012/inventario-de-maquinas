"""Fecha as janelas que a versão anterior deixou abertas, depois de atualizar ou instalar."""

import socket
import sys

CLASSE = "Chrome_WidgetWin_1"  # janelas do Edge
FECHAR = 0x0010  # WM_CLOSE, o mesmo que clicar no X


def titulos():
    """Títulos exatos das janelas do programa. Uma aba comum do navegador tem mais texto no título e não é tocada."""
    return {f"Inventário de {socket.gethostname()}", "Inventário de Máquinas", "Instalar o Inventário de Máquinas"}


def abertas():
    if sys.platform != "win32":
        return []
    import ctypes
    from ctypes import wintypes
    usuario = ctypes.WinDLL("user32")
    achadas, procurados = [], titulos()

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def ver(janela, _):
        texto, classe = ctypes.create_unicode_buffer(300), ctypes.create_unicode_buffer(100)
        usuario.GetClassNameW(janela, classe, 100)
        if classe.value == CLASSE and usuario.IsWindowVisible(janela):
            usuario.GetWindowTextW(janela, texto, 300)
            if texto.value in procurados:
                achadas.append(janela)
        return True
    usuario.EnumWindows(ver, 0)
    return achadas


def fechar_anteriores():
    janelas = abertas()
    if janelas:
        import ctypes
        from ctypes import wintypes
        enviar = ctypes.WinDLL("user32").PostMessageW
        enviar.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
        for janela in janelas:
            enviar(janela, FECHAR, 0, 0)
    return len(janelas)
