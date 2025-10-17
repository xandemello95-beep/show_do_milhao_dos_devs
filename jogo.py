import pygame
import sys
import json
import random
import os

# ---------------- CONFIG -----------------
W, H = 1280, 720
FPS = 60
ASSETS_DIR = os.path.join(os.path.dirname(__file__), 'assets')

# ---------------- INIT -----------------
pygame.init()
pygame.mixer.init()
tela = pygame.display.set_mode((W, H))
pygame.display.set_caption("Show do Milhão - Ultimate Edition")
relogio = pygame.time.Clock()

# ---------------- FUNÇÕES AUXILIARES -----------------
def carregar_imagem(nome, fallback_cor=(0, 0, 0)):
    caminho = os.path.join(ASSETS_DIR, nome)
    if os.path.exists(caminho):
        img = pygame.image.load(caminho).convert()
        return pygame.transform.scale(img, (W, H))
    else:
        superficie = pygame.Surface((W, H))
        superficie.fill(fallback_cor)
        return superficie

def carregar_som(nome):
    caminho = os.path.join(ASSETS_DIR, nome)
    if os.path.exists(caminho):
        return pygame.mixer.Sound(caminho)
    return None

# ---------------- CARREGAR ASSETS -----------------
fundo_menu = carregar_imagem('fundo_menu.png', (25, 25, 25))
fundo_jogo = carregar_imagem('fundo_jogo.png', (0, 0, 40))

som_fundo = carregar_som('fundo_musical.mp3')
som_tick = carregar_som('tick.wav')
som_correto = carregar_som('correct.wav')
som_errado = carregar_som('wrong.wav')

if som_fundo:
    som_fundo.set_volume(0.3)
    som_fundo.play(loops=-1)

# ---------------- CARREGAR PERGUNTAS -----------------
def carregar_perguntas():
    try:
        with open('perguntas.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print('Erro ao carregar perguntas:', e)
        return []

perguntas = carregar_perguntas()

# ---------------- CLASSE JOGO -----------------
class Jogo:
    def __init__(self):
        self.estado = 'menu'
        self.pergunta_atual = None
        self.indice_pergunta = 0
        self.tempo_restante = 30
        self.pontuacao = 0
        self.nome = ''
        self.clock_tick = 0
        self.respondeu = False
        self.resposta_certa = False

    def nova_pergunta(self):
        if self.indice_pergunta < len(perguntas):
            self.pergunta_atual = perguntas[self.indice_pergunta]
            self.indice_pergunta += 1
            self.tempo_restante = 30
            self.respondeu = False
        else:
            self.estado = 'resultado'

    def desenhar_menu(self):
        tela.blit(fundo_menu, (0, 0))
        fonte = pygame.font.SysFont('arial', 60, True)
        texto = fonte.render('SHOW DO MILHÃO', True, (255, 215, 0))
        tela.blit(texto, (W//2 - texto.get_width()//2, 100))

        fonte2 = pygame.font.SysFont('arial', 40)
        jogar = fonte2.render('Pressione ENTER para jogar', True, (255, 255, 255))
        tela.blit(jogar, (W//2 - jogar.get_width()//2, 400))

    def desenhar_jogo(self):
        tela.blit(fundo_jogo, (0, 0))
        if not self.pergunta_atual:
            self.nova_pergunta()

        fonte = pygame.font.SysFont('arial', 28)
        texto = fonte.render(self.pergunta_atual['texto'], True, (255, 255, 255))
        tela.blit(texto, (100, 100))

        for i, opc in enumerate(self.pergunta_atual['opcoes']):
            cor = (30, 30, 80)
            if self.respondeu:
                if i == self.pergunta_atual['correta']:
                    cor = (0, 150, 0)
                elif i == self.opcao_escolhida and not self.resposta_certa:
                    cor = (150, 0, 0)
            pygame.draw.rect(tela, cor, (100, 200 + i * 70, 1000, 50), border_radius=10)
            opctxt = fonte.render(opc, True, (255, 255, 255))
            tela.blit(opctxt, (120, 210 + i * 70))

        fonte_tempo = pygame.font.SysFont('arial', 40, True)
        tempo_txt = fonte_tempo.render(f"⏱ {self.tempo_restante}s", True, (255, 255, 0))
        tela.blit(tempo_txt, (W - 250, 20))

    def update_tempo(self):
        self.clock_tick += 1
        if self.clock_tick >= FPS:
            self.clock_tick = 0
            if not self.respondeu:
                self.tempo_restante -= 1
                if som_tick: som_tick.play()
            if self.tempo_restante <= 0:
                self.estado = 'resultado'

    def tratar_clique(self, pos):
        if self.estado != 'jogando' or self.respondeu:
            return
        x, y = pos
        for i in range(len(self.pergunta_atual['opcoes'])):
            if 100 <= x <= 1100 and 200 + i * 70 <= y <= 250 + i * 70:
                self.opcao_escolhida = i
                self.respondeu = True
                if i == self.pergunta_atual['correta']:
                    self.pontuacao += 1000
                    self.resposta_certa = True
                    if som_correto: som_correto.play()
                else:
                    self.resposta_certa = False
                    if som_errado: som_errado.play()

    def desenhar_resultado(self):
        tela.blit(fundo_menu, (0, 0))
        fonte = pygame.font.SysFont('arial', 50, True)
        texto = fonte.render(f'Pontuação final: {self.pontuacao}', True, (255, 255, 255))
        tela.blit(texto, (W//2 - texto.get_width()//2, H//2 - 50))

        fonte2 = pygame.font.SysFont('arial', 40)
        texto2 = fonte2.render('Pressione ENTER para voltar ao menu', True, (255, 255, 255))
        tela.blit(texto2, (W//2 - texto2.get_width()//2, H//2 + 50))

# ---------------- LOOP PRINCIPAL -----------------
jogo = Jogo()
rodando = True
while rodando:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            rodando = False
        elif e.type == pygame.KEYDOWN:
            if e.key == pygame.K_RETURN:
                if jogo.estado == 'menu':
                    jogo.estado = 'jogando'
                    jogo.nova_pergunta()
                elif jogo.estado == 'resultado':
                    jogo = Jogo()
            elif e.key == pygame.K_ESCAPE:
                rodando = False
        elif e.type == pygame.MOUSEBUTTONDOWN:
            jogo.tratar_clique(e.pos)

    if jogo.estado == 'menu':
        jogo.desenhar_menu()
    elif jogo.estado == 'jogando':
        jogo.desenhar_jogo()
        jogo.update_tempo()
        if jogo.respondeu:
            pygame.time.wait(1200)
            if jogo.resposta_certa:
                jogo.nova_pergunta()
            else:
                jogo.estado = 'resultado'
    elif jogo.estado == 'resultado':
        jogo.desenhar_resultado()

    pygame.display.flip()
    relogio.tick(FPS)

pygame.quit()
sys.exit()
