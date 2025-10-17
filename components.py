"""
Módulo de Componentes de UI e Efeitos
--------------------------------------
Contém classes reutilizáveis para elementos visuais e interativos,
como botões, sistemas de partículas e efeitos de transição.
"""
import pygame
import random
from typing import Tuple, Any, Callable, List, Optional

# Importa as constantes de configuração necessárias
from config import LARGURA_TELA, ALTURA_TELA, CORES

class BotaoUI:
    """Componente de botão interativo e reutilizável."""
    def __init__(self, rect: pygame.Rect, texto: str, fonte: pygame.font.Font,
                 cor_base: Tuple[int, int, int], cor_hover: Tuple[int, int, int],
                 acao: Callable[[], Any]):
        self.rect = rect
        self.texto = texto
        self.fonte = fonte
        self.cor_base = cor_base
        self.cor_hover = cor_hover
        self.acao = acao
        self.esta_em_hover = False
        self.texto_surf = self.fonte.render(self.texto, True, CORES['texto_branco'])
        self.texto_rect = self.texto_surf.get_rect(center=self.rect.center)

    def check_hover(self, mouse_pos: Tuple[int, int]) -> None:
        self.esta_em_hover = self.rect.collidepoint(mouse_pos)

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.esta_em_hover:
            self.acao()
            
    def draw(self, surface: pygame.Surface) -> None:
        cor_atual = self.cor_hover if self.esta_em_hover else self.cor_base
        pygame.draw.rect(surface, cor_atual, self.rect, border_radius=8)
        surface.blit(self.texto_surf, self.texto_rect)

class Particula:
    """Partícula individual para sistemas de efeitos visuais."""
    def __init__(self, pos: Tuple[float, float], vel: Tuple[float, float],
                 cor: Tuple[int, int, int], raio: float, gravidade: float):
        self.pos = list(pos)
        self.vel = list(vel)
        self.cor = cor
        self.raio = raio
        self.gravidade = gravidade

    def update(self) -> bool: # Nota: A física aqui não é baseada em dt para manter a simplicidade
        self.vel[1] += self.gravidade
        self.pos[0] += self.vel[0]
        self.pos[1] += self.vel[1]
        self.raio -= 0.1
        return self.raio <= 0

    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.circle(surface, self.cor, (int(self.pos[0]), int(self.pos[1])), int(self.raio))

class EfeitoVitoria:
    """Gere uma explosão de partículas para celebrar uma vitória."""
    def __init__(self, pos: Tuple[int, int], num_particulas: int = 50):
        self.particulas: List[Particula] = []
        self.pos = pos
        self.cores = [CORES['particula_vitoria_clara'], CORES['particula_vitoria_escura'], CORES['texto_dourado']]
        for _ in range(num_particulas):
            self.particulas.append(Particula(
                pos=(self.pos[0] + random.uniform(-20, 20), self.pos[1]),
                vel=(random.uniform(-2.5, 2.5), random.uniform(-8, -3)),
                cor=random.choice(self.cores), raio=random.uniform(2, 6), gravidade=0.15
            ))
            
    def update(self, dt: float) -> bool: # dt é recebido mas não usado aqui
        self.particulas[:] = [p for p in self.particulas if not p.update()]
        return not self.particulas

    def draw(self, surface: pygame.Surface) -> None:
        for p in self.particulas:
            p.draw(surface)

class Fader:
    """Controla transições de fade in/out para suavizar mudanças de tela."""
    def __init__(self, duracao: float = 0.5):
        self.duracao = duracao
        self.surface = pygame.Surface((LARGURA_TELA, ALTURA_TELA))
        self.surface.fill((0, 0, 0))
        self.alpha = 0
        self.fading: Optional[str] = None
        self.on_complete: Optional[Callable[[], None]] = None

    def fade_out(self, on_complete: Optional[Callable[[], None]] = None) -> None:
        self.fading = 'out'
        self.alpha = 0
        self.on_complete = on_complete

    def fade_in(self, on_complete: Optional[Callable[[], None]] = None) -> None:
        self.fading = 'in'
        self.alpha = 255
        self.on_complete = on_complete
        
    def is_fading(self) -> bool:
        return self.fading is not None

    def update(self, dt: float) -> None:
        if not self.is_fading(): return
        
        # CORRIGIDO: Usa 'dt' para um fade consistente
        rate = 255 / self.duracao * dt
        
        if self.fading == 'out':
            self.alpha = min(self.alpha + rate, 255)
            if self.alpha >= 255:
                self.fading = None
                if self.on_complete: self.on_complete()
        elif self.fading == 'in':
            self.alpha = max(self.alpha - rate, 0)
            if self.alpha <= 0:
                self.fading = None
                if self.on_complete: self.on_complete()

    def draw(self, surface: pygame.Surface) -> None:
        if self.alpha > 0:
            self.surface.set_alpha(self.alpha)
            surface.blit(self.surface, (0, 0))