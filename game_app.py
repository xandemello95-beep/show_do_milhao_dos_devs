"""
Módulo Principal da Aplicação (GameApp)
---------------------------------------
Gerencia o ciclo de vida do jogo, os estados, os recursos e o loop principal.
"""

import pygame
import sys
import random
from typing import Dict, List, Any

# Importações dos outros módulos
from config import LARGURA_TELA, ALTURA_TELA, ARQUIVO_PERGUNTAS, ARQUIVO_PLACAR
from assets import (
    criar_fontes, carregar_imagem, carregar_som, carregar_musica,
    carregar_perguntas_do_arquivo, carregar_placar, salvar_placar
)
from components import Fader
from states import State, MenuState, GameState, ResultState


class GameApp:
    """Classe principal que controla todo o jogo."""
    def __init__(self):
        # Inicialização base
        pygame.init()
        pygame.mixer.init()

        criar_fontes()

        self.tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
        pygame.display.set_caption("Show do Milhão Extreme")
        self.clock = pygame.time.Clock()
        self.rodando = True
        self.dt = 0  # tempo entre frames

        # Carregamento de recursos
        self.recursos: Dict[str, Any] = self._carregar_recursos()
        self.perguntas: List[Dict[str, Any]] = carregar_perguntas_do_arquivo(ARQUIVO_PERGUNTAS)
        self.placar: List[Dict[str, Any]] = carregar_placar(ARQUIVO_PLACAR)

        if not self.perguntas:
            print("[ERRO FATAL] Nenhuma pergunta foi carregada. Verifique 'perguntas.txt'.")
            self.rodando = False
            return

        # Sistema de estados e transições
        self.fader = Fader(duracao=0.5)
        self.resultado_final: Dict[str, Any] = {}

        self.estados: Dict[str, State] = {
            "menu": MenuState(self),
            "jogo": GameState(self),
            "resultado": ResultState(self)
        }

        self.estado_atual: State = self.estados["menu"]
        self.fader.fade_in()

    # ---------------- RECURSOS ----------------
    def _carregar_recursos(self) -> Dict[str, Any]:
        """Carrega sons, imagens e música de fundo."""
        recursos = {
            'som_tick': carregar_som("tick.wav"),
            'som_correto': carregar_som("correct.wav"),
            'som_errado': carregar_som("wrong.wav"),
            'fundo_menu': carregar_imagem("fundo_menu.jpg", (LARGURA_TELA, ALTURA_TELA)),
            'fundo_jogo': carregar_imagem("fundo_jogo.jpg", (LARGURA_TELA, ALTURA_TELA)),
            'logotipo': carregar_imagem("logotipo.png", (420, 200)),
        }

        if carregar_musica("musica_fundo.mp3"):
            try:
                pygame.mixer.music.play(-1)
                print("[OK] Música de fundo tocando em loop.")
            except pygame.error as e:
                print(f"[ERRO] Falha ao tocar música: {e}")

        return recursos

    # ---------------- JOGO ----------------
    def get_initial_game_data(self) -> Dict[str, Any]:
        """Estrutura inicial dos dados de uma partida."""
        return {
            "pontuacao": 0,
            "nivel": 0,
            "usadas": set(),
            "pergunta_atual": None,
            "opcoes_desabilitadas": set(),
            "opcao_selecionada": None,
            "tempo_inicio": 0.0,
            "tempo_restante": 30,
            "tempo_maximo": 30,
            "estado_resposta": "aguardando",
            "ajudas": {"50/50": True, "Trocar": True},
        }

    def finalizar_jogo(self, mensagem: str, pontuacao: int) -> None:
        """Encerra a partida e muda para a tela de resultado."""
        self.resultado_final = {'mensagem': mensagem, 'pontuacao': pontuacao}
        if pontuacao > 0:
            nome_jogador = f"Jogador_{random.randint(100, 999)}"
            self.placar.append({"nome": nome_jogador, "dinheiro": pontuacao})
            self.placar.sort(key=lambda x: x.get('dinheiro', 0), reverse=True)
            self.placar = self.placar[:10]
            salvar_placar(ARQUIVO_PLACAR, self.placar)

        self.fader.fade_out(on_complete=lambda: self.change_state("resultado"))

    def change_state(self, novo_estado: str) -> None:
        """Troca o estado atual do jogo."""
        if novo_estado in self.estados:
            self.estado_atual = self.estados[novo_estado]
            if novo_estado == "jogo":
                getattr(self.estado_atual, '_inicializar_nova_partida', lambda: None)()
            print(f"[ESTADO] Mudando para: {novo_estado}")
        else:
            print(f"[ERRO] Estado '{novo_estado}' não existe.")

    # ---------------- LOOP ----------------
    def quit(self) -> None:
        """Sai do jogo."""
        self.rodando = False

    def loop(self) -> None:
        """Loop principal."""
        while self.rodando:
            eventos = pygame.event.get()
            for evento in eventos:
                if evento.type == pygame.QUIT:
                    self.quit()
                if not self.fader.is_fading():
                    self.estado_atual.handle_event(evento)

            if not self.fader.is_fading():
                self.estado_atual.update(self.dt)
            self.fader.update(self.dt)

            self.estado_atual.draw(self.tela)
            self.fader.draw(self.tela)

            pygame.display.flip()
            self.dt = self.clock.tick(60) / 1000.0

        pygame.quit()
        sys.exit()
