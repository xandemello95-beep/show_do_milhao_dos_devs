"""
Módulo de Estados (Telas)
-------------------------
Define a lógica e o desenho para cada tela do jogo, como o Menu Principal,
a tela de Jogo e a tela de Resultados.
"""
import pygame
import time
import random
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, TYPE_CHECKING

# Importações dos outros módulos
from config import LARGURA_TELA, ALTURA_TELA, CORES, VALORES_POR_NIVEL, CONFIG_DIFICULDADE
from components import BotaoUI, EfeitoVitoria
from assets import render_texto_multilinha, FONTES

# --- CORREÇÃO DE IMPORTAÇÃO CIRCULAR ---
if TYPE_CHECKING:
    from game_app import GameApp


class State(ABC):
    """Classe base abstrata para todos os estados do jogo (telas)."""
    def __init__(self, app: 'GameApp'):
        self.app = app

    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> None: pass
    @abstractmethod
    def update(self, dt: float) -> None: pass
    @abstractmethod
    def draw(self, surface: pygame.Surface) -> None: pass


class MenuState(State):
    """Estado do Menu Principal."""
    def __init__(self, app: 'GameApp'):
        super().__init__(app)
        self.fundo = app.recursos['fundo_menu']
        self.logotipo = app.recursos['logotipo']
        self.botoes = [
            BotaoUI(
                pygame.Rect(LARGURA_TELA // 2 - 160, 300, 320, 60), "Jogar", FONTES['media'],
                CORES['fundo_opcao'], CORES['fundo_opcao_hover'],
                lambda: self.app.fader.fade_out(on_complete=lambda: self.app.change_state("jogo"))
            ),
            BotaoUI(
                pygame.Rect(LARGURA_TELA // 2 - 160, 380, 320, 60), "Sair", FONTES['media'],
                CORES['fundo_opcao'], CORES['fundo_opcao_hover'],
                lambda: self.app.fader.fade_out(on_complete=self.app.quit)
            )
        ]

    def handle_event(self, event: pygame.event.Event) -> None:
        for botao in self.botoes:
            botao.handle_event(event)
    
    def update(self, dt: float) -> None:
        for botao in self.botoes:
            botao.check_hover(pygame.mouse.get_pos())

    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self.fundo, (0, 0))
        if self.logotipo:
            surface.blit(self.logotipo, self.logotipo.get_rect(center=(LARGURA_TELA // 2, 150)))
        for botao in self.botoes:
            botao.draw(surface)
        self._desenhar_placar(surface)

    def _desenhar_placar(self, surface: pygame.Surface) -> None:
        caixa = pygame.Rect(LARGURA_TELA // 2 - 250, 470, 500, 220)
        s = pygame.Surface((caixa.width, caixa.height), pygame.SRCALPHA)
        s.fill((*CORES['fundo_caixa'], 200))
        surface.blit(s, caixa.topleft)
        
        titulo_surf = FONTES['titulo_placar'].render("Recordes", True, CORES['texto_dourado'])
        surface.blit(titulo_surf, (caixa.x + 20, caixa.y + 15))

        if self.app.placar:
            for i, p in enumerate(self.app.placar[:5]):
                texto = f"{i+1}. {p['nome']} - R$ {p['dinheiro']:,}".replace(",", ".")
                placar_surf = FONTES['pequena'].render(texto, True, CORES['texto_claro'])
                surface.blit(placar_surf, (caixa.x + 30, caixa.y + 60 + i * 30))
        else:
            sem_placar_surf = FONTES['pequena'].render("Nenhum recorde salvo.", True, CORES['texto_claro'])
            surface.blit(sem_placar_surf, (caixa.x + 30, caixa.y + 60))


class GameState(State):
    """Estado principal onde o jogo de perguntas e respostas acontece."""
    LETRAS_BASE = ['A', 'B', 'C', 'D', 'E']

    def __init__(self, app: 'GameApp'):
        super().__init__(app)
        self.fundo = app.recursos['fundo_jogo']
        self.game_data: Dict[str, Any] = {}
        self.botoes_ajuda: Dict[str, BotaoUI] = {}
        self.opcoes_rects: List[pygame.Rect] = []
        self.efeito_vitoria: Optional[EfeitoVitoria] = None

    def _inicializar_nova_partida(self) -> None:
        """Configura os dados para o início de uma nova partida."""
        self.game_data = self.app.get_initial_game_data()
        self._criar_botoes_ajuda()
        self.avancar_pergunta()

    def _criar_botoes_ajuda(self) -> None:
        self.botoes_ajuda = {}
        ajudas = ["50/50", "Trocar"]
        for i, nome in enumerate(ajudas):
            rect = pygame.Rect(30 + i * 160, ALTURA_TELA - 80, 150, 50)
            self.botoes_ajuda[nome] = BotaoUI(rect, nome, FONTES['ajuda'], CORES['ajuda_disponivel'], (130, 60, 160), lambda n=nome: self._usar_ajuda(n))

    def avancar_pergunta(self) -> None:
        self.game_data['nivel'] += 1
        nivel_atual = self.game_data['nivel']

        if nivel_atual >= len(VALORES_POR_NIVEL):
            self.app.finalizar_jogo("Você venceu!", self.game_data['pontuacao'])
            return

        config_nivel = CONFIG_DIFICULDADE[min(nivel_atual - 1, len(CONFIG_DIFICULDADE) - 1)]
        temas_validos = set(config_nivel['temas'])
        
        perguntas_com_tema = [p for i, p in enumerate(self.app.perguntas) if i not in self.game_data['usadas'] and p.get('tema', 'Geral') in temas_validos]
        
        if perguntas_com_tema:
            perguntas_disponiveis = perguntas_com_tema
        else:
            perguntas_disponiveis = [p for i, p in enumerate(self.app.perguntas) if i not in self.game_data['usadas']]

        if not perguntas_disponiveis:
            self.app.finalizar_jogo("Fim das perguntas!", self.game_data['pontuacao'])
            return
        
        nova_pergunta = random.choice(perguntas_disponiveis)
        self.game_data.update({
            'pergunta_atual': nova_pergunta,
            'usadas': self.game_data['usadas'].union({self.app.perguntas.index(nova_pergunta)}),
            'tempo_inicio': time.time(),
            'tempo_maximo': config_nivel['max_tempo'],
            'estado_resposta': "aguardando",
            'opcao_selecionada': None,
            'opcoes_desabilitadas': set()
        })
        self.app.fader.fade_in()

    def _usar_ajuda(self, nome_ajuda: str) -> None:
        if not self.game_data['ajudas'].get(nome_ajuda, False) or self.game_data['estado_resposta'] != 'aguardando': return
        
        self.game_data['ajudas'][nome_ajuda] = False
        pergunta = self.game_data['pergunta_atual']
        correta = pergunta['correta']

        if nome_ajuda == "50/50":
            indices_errados = [i for i, _ in enumerate(pergunta['opcoes']) if i != correta]
            random.shuffle(indices_errados)
            num_a_remover = len(pergunta['opcoes']) // 2
            for i in indices_errados[:num_a_remover]:
                self.game_data['opcoes_desabilitadas'].add(i)
        
        elif nome_ajuda == "Trocar":
            self.avancar_pergunta()

    def _checar_resposta(self, index_opcao: int) -> None:
        self.game_data['opcao_selecionada'] = index_opcao
        pergunta = self.game_data['pergunta_atual']
        
        if index_opcao == pergunta['correta']:
            self.game_data['estado_resposta'] = "correta"
            self.game_data['pontuacao'] = VALORES_POR_NIVEL[self.game_data['nivel']]
            if self.app.recursos['som_correto']: self.app.recursos['som_correto'].play()
            
            if self.opcoes_rects: self.efeito_vitoria = EfeitoVitoria(self.opcoes_rects[index_opcao].center)
            
            self.app.fader.duracao = 1.0
            self.app.fader.fade_out(on_complete=self.avancar_pergunta)
            self.app.fader.duracao = 0.5
        else:
            self.game_data['estado_resposta'] = "errada"
            if self.app.recursos['som_errado']: self.app.recursos['som_errado'].play()
            self.app.finalizar_jogo("Resposta errada!", self.game_data['pontuacao'])

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.game_data['estado_resposta'] != "aguardando": return
            
        for nome, botao in self.botoes_ajuda.items():
            if self.game_data['ajudas'].get(nome, False):
                botao.handle_event(event)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self.opcoes_rects):
                if rect.collidepoint(event.pos) and i not in self.game_data['opcoes_desabilitadas']:
                    self._checar_resposta(i)
                    break

    def update(self, dt: float) -> None:
        mouse_pos = pygame.mouse.get_pos()
        for nome, botao in self.botoes_ajuda.items():
            if self.game_data['ajudas'].get(nome, False):
                botao.check_hover(mouse_pos)
        
        if self.game_data['estado_resposta'] == "aguardando":
            tempo_passado = time.time() - self.game_data['tempo_inicio']
            self.game_data['tempo_restante'] = self.game_data['tempo_maximo'] - tempo_passado
            if self.game_data['tempo_restante'] <= 0:
                self.app.finalizar_jogo("Tempo esgotado!", self.game_data['pontuacao'])

        if self.efeito_vitoria:
            if self.efeito_vitoria.update(dt):
                self.efeito_vitoria = None

    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self.fundo, (0, 0))
        pergunta = self.game_data.get('pergunta_atual')
        if not pergunta: return

        caixa_pergunta = pygame.Rect(30, 30, LARGURA_TELA - 60, 150)
        pygame.draw.rect(surface, CORES['fundo_caixa'], caixa_pergunta, border_radius=10)
        render_texto_multilinha(
            surface, f"({pergunta.get('tema', 'Geral')}) {pergunta['texto']}", (50, 50),
            FONTES['media'], CORES['texto_claro'], caixa_pergunta.inflate(-40, -40)
        )

        self._desenhar_status(surface)
        self._desenhar_opcoes(surface)
        self._desenhar_ajudas(surface)

        if self.efeito_vitoria:
            self.efeito_vitoria.draw(surface)

    def _desenhar_status(self, surface: pygame.Surface) -> None:
        nivel = self.game_data['nivel']
        premio = VALORES_POR_NIVEL[nivel]
        status_txt = f"Pergunta valendo R$ {premio:,}".replace(",", ".")
        status_surf = FONTES['titulo_placar'].render(status_txt, True, CORES['texto_dourado'])
        surface.blit(status_surf, (35, 200))

        tempo_restante = int(self.game_data.get('tempo_restante', 0))
        cor_timer = CORES['tempo_ok'] if tempo_restante > 10 else CORES['tempo_critico']
        timer_surf = FONTES['media'].render(str(tempo_restante), True, cor_timer)
        surface.blit(timer_surf, timer_surf.get_rect(right=LARGURA_TELA - 40, top=35))

    def _desenhar_opcoes(self, surface: pygame.Surface) -> None:
        pergunta = self.game_data['pergunta_atual']
        mouse_pos = pygame.mouse.get_pos()
        self.opcoes_rects = []
        
        largura_opt = (LARGURA_TELA - 90) // 2
        altura_opt = 80
        y_inicial = 250

        for i, texto_opcao in enumerate(pergunta['opcoes']):
            coluna = i % 2
            linha = i // 2
            rect = pygame.Rect(30 + coluna * (largura_opt + 30), y_inicial + linha * (altura_opt + 20), largura_opt, altura_opt)
            self.opcoes_rects.append(rect)

            cor = CORES['fundo_opcao']
            if i in self.game_data['opcoes_desabilitadas']:
                cor = CORES['fundo_opcao_desabilitada']
            elif self.game_data['estado_resposta'] == "correta" and i == self.game_data['opcao_selecionada']:
                cor = CORES['fundo_opcao_correta']
            elif self.game_data['estado_resposta'] == "errada" and i == self.game_data['opcao_selecionada']:
                cor = CORES['fundo_opcao_errada']
            elif rect.collidepoint(mouse_pos) and self.game_data['estado_resposta'] == "aguardando":
                    cor = CORES['fundo_opcao_hover']

            pygame.draw.rect(surface, cor, rect, border_radius=8)
            texto = f"{self.LETRAS_BASE[i]}. {texto_opcao}"
            render_texto_multilinha(surface, texto, (rect.x + 20, rect.y + 20), FONTES['pequena'], CORES['texto_claro'], rect.inflate(-40, -40))

    def _desenhar_ajudas(self, surface: pygame.Surface) -> None:
        for nome, botao in self.botoes_ajuda.items():
            if self.game_data['ajudas'].get(nome, False):
                botao.draw(surface)
            else:
                pygame.draw.rect(surface, CORES['ajuda_usada'], botao.rect, border_radius=8)
                texto_surf = FONTES['ajuda'].render(botao.texto, True, (50, 50, 50))
                surface.blit(texto_surf, texto_surf.get_rect(center=botao.rect.center))


class ResultState(State):
    """Estado que exibe o resultado final do jogo."""
    def __init__(self, app: 'GameApp'):
        super().__init__(app)
        self.botao_voltar = BotaoUI(
            pygame.Rect(LARGURA_TELA // 2 - 160, ALTURA_TELA - 200, 320, 70),
            "Voltar ao Menu", FONTES['media'],
            CORES['fundo_opcao'], CORES['fundo_opcao_hover'],
            lambda: self.app.fader.fade_out(on_complete=lambda: self.app.change_state("menu"))
        )

    def handle_event(self, event: pygame.event.Event) -> None:
        self.botao_voltar.handle_event(event)
    
    def update(self, dt: float) -> None:
        self.botao_voltar.check_hover(pygame.mouse.get_pos())
        
    def draw(self, surface: pygame.Surface) -> None:
        surface.fill(CORES['fundo_escuro'])
        mensagem = self.app.resultado_final.get('mensagem', "Fim de Jogo")
        pontuacao = self.app.resultado_final.get('pontuacao', 0)
        
        msg_surf = FONTES['grande'].render(mensagem, True, CORES['texto_dourado'])
        surface.blit(msg_surf, msg_surf.get_rect(center=(LARGURA_TELA / 2, 250)))

        pont_txt = f"Prémio final: R$ {pontuacao:,}".replace(",", ".")
        pont_surf = FONTES['media'].render(pont_txt, True, CORES['texto_branco'])
        surface.blit(pont_surf, pont_surf.get_rect(center=(LARGURA_TELA / 2, 380)))

        self.botao_voltar.draw(surface)