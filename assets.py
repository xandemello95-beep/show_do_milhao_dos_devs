import pygame
import os
import sys

# ---------------- CONFIGURAÇÕES -----------------
ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")
FONTES_DIR = os.path.join(ASSETS_DIR, "fontes")
IMAGENS_DIR = os.path.join(ASSETS_DIR, "imagens")
SONS_DIR = os.path.join(ASSETS_DIR, "sons")

FONTES = {}
IMAGENS = {}
SONS = {}

# ---------------- FUNÇÕES -----------------
def caminho(*partes):
    """Cria caminho absoluto seguro."""
    return os.path.join(*partes).replace("\\", "/")


def criar_fontes():
    """Cria e armazena todas as fontes utilizadas no jogo."""
    global FONTES

    # Se quiser usar fontes .ttf personalizadas, coloque-as em assets/fontes/
    # e troque None pelo caminho (ex: caminho(FONTES_DIR, "milhao.ttf")).
    FONTES = {
        "grande": pygame.font.Font(None, 72),
        "media": pygame.font.Font(None, 48),
        "pequena": pygame.font.Font(None, 28),
        "titulo_placar": pygame.font.Font(None, 36),
        "ajuda": pygame.font.Font(None, 32),
    }
    print("[OK] Fontes carregadas com sucesso.")


def carregar_imagens():
    """Carrega e redimensiona as imagens principais."""
    global IMAGENS

    def carregar(nome, fallback_color=(50, 50, 50)):
        caminho_img = caminho(IMAGENS_DIR, nome)
        if os.path.exists(caminho_img):
            return pygame.image.load(caminho_img).convert_alpha()
        else:
            print(f"[AVISO] Imagem não encontrada: {caminho_img}")
            # Gera imagem sólida de fallback
            surf = pygame.Surface((200, 200))
            surf.fill(fallback_color)
            return surf

    IMAGENS = {
        "fundo_menu": carregar("fundo_menu.png"),
        "fundo_jogo": carregar("fundo_jogo.png"),
        "tick": carregar("tick.png"),
        "wrong": carregar("wrong.png"),
        "logo": carregar("logo.png") if os.path.exists(caminho(IMAGENS_DIR, "logo.png")) else None
    }

    print("[OK] Imagens carregadas.")


def carregar_sons():
    """Carrega todos os efeitos sonoros e música de fundo."""
    global SONS

    def carregar_som(nome):
        caminho_som = caminho(SONS_DIR, nome)
        if os.path.exists(caminho_som):
            return pygame.mixer.Sound(caminho_som)
        else:
            print(f"[AVISO] Som não encontrado: {caminho_som}")
            return None

    SONS = {
        "fundo": caminho(SONS_DIR, "musica_fundo.mp3"),
        "acerto": carregar_som("tick.wav"),
        "erro": carregar_som("wrong.wav"),
        "click": carregar_som("click.wav"),
    }

    print("[OK] Sons carregados.")


def tocar_musica_fundo(loop=True):
    """Toca a música de fundo em loop."""
    caminho_musica = SONS.get("fundo")
    if caminho_musica and os.path.exists(caminho_musica):
        pygame.mixer.music.load(caminho_musica)
        pygame.mixer.music.set_volume(0.4)
        pygame.mixer.music.play(-1 if loop else 0)
        print("[OK] Música de fundo tocando...")
    else:
        print(f"[AVISO] Ficheiro de música não encontrado: {caminho_musica}")


def inicializar_assets():
    """Inicializa todos os assets do jogo."""
    try:
        criar_fontes()
        carregar_imagens()
        carregar_sons()
    except Exception as e:
        print(f"[ERRO FATAL] Falha ao carregar assets: {e}")
        pygame.quit()
        sys.exit()
