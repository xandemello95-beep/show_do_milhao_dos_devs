"""
Módulo de Configuração
----------------------
Centraliza todas as constantes, configurações e variáveis globais do jogo
para facilitar a manutenção e o ajuste.
"""
from pathlib import Path
from typing import Dict, List, Any, Tuple

# --- Dimensões e Caminhos ---
LARGURA_TELA, ALTURA_TELA = 1280, 720
BASE_DIR = Path(__file__).resolve().parent
ARQUIVO_PERGUNTAS = BASE_DIR / "perguntas.txt"
ARQUIVO_PLACAR = BASE_DIR / "placar.json"
PASTA_SONS = BASE_DIR / "sons"
PASTA_GRAFICOS = BASE_DIR / "graficos"

# --- Configurações do Jogo ---
TEMPO_LIMITE_PERGUNTA = 30
DELAY_POS_RESPOSTA = 1.5  # Segundos para mostrar o resultado (certo/errado)

# --- Paleta de Cores ---
CORES: Dict[str, Tuple[int, int, int]] = {
    "fundo_escuro": (6, 6, 30),
    "fundo_caixa": (20, 20, 60),
    "fundo_opcao": (40, 40, 100),
    "fundo_opcao_hover": (60, 60, 140),
    "fundo_opcao_correta": (10, 180, 10),
    "fundo_opcao_errada": (180, 10, 10),
    "fundo_opcao_desabilitada": (70, 70, 70),
    "texto_branco": (255, 255, 255),
    "texto_claro": (230, 230, 230),
    "texto_dourado": (255, 215, 0),
    "ajuda_disponivel": (90, 30, 120),
    "ajuda_usada": (100, 100, 100),
    "tempo_ok": (0, 255, 0),
    "tempo_critico": (255, 0, 0),
    "particula_vitoria_clara": (255, 255, 150),
    "particula_vitoria_escura": (255, 165, 0),
}

# --- Tabela de Prémios ---
VALORES_POR_NIVEL: List[int] = [
    0, 1000, 2000, 5000, 10000, 20000, 50000, 100000, 250000, 500000, 1000000
]

# --- Dificuldade Progressiva por Nível ---
CONFIG_DIFICULDADE: List[Dict[str, Any]] = [
    {'nivel': 1, 'max_tempo': 30, 'temas': ['Geral']},
    {'nivel': 2, 'max_tempo': 30, 'temas': ['Geral']},
    {'nivel': 3, 'max_tempo': 30, 'temas': ['Geral', 'Ciência']},
    {'nivel': 4, 'max_tempo': 25, 'temas': ['Ciência', 'História']},
    {'nivel': 5, 'max_tempo': 25, 'temas': ['História', 'Arte']},
    {'nivel': 6, 'max_tempo': 20, 'temas': ['Arte', 'Geografia']},
    {'nivel': 7, 'max_tempo': 20, 'temas': ['Geografia', 'Esportes']},
    {'nivel': 8, 'max_tempo': 15, 'temas': ['Esportes', 'Tecnologia']},
    {'nivel': 9, 'max_tempo': 15, 'temas': ['Tecnologia', 'Mundo']},
    {'nivel': 10, 'max_tempo': 10, 'temas': ['Mundo']}
]