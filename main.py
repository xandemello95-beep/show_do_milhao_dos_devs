"""
Ponto de Entrada Principal
--------------------------
Este é o script que deve ser executado para iniciar o jogo.
A sua única função é importar a classe principal `GameApp` e
iniciar a sua execução.
"""
from game_app import GameApp

def main() -> None:
    """Função principal para inicializar e executar a aplicação."""
    try:
        app = GameApp()
        app.loop()
    except Exception as e:
        print(f"[ERRO FATAL] Ocorreu um erro crítico: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

