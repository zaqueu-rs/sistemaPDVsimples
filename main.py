import os
import sys

def get_resource_path(relative_path):
    """Obtém o caminho absoluto para o recurso."""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# Exemplo de como usar com seus bancos de dados:
# db_path = get_resource_path("database.db")
# # Agora, use a variável db_path para abrir seu banco de dados
# # conn = sqlite3.connect(db_path)
from gui_app import iniciar_gui

if __name__ == "__main__":
    iniciar_gui()
