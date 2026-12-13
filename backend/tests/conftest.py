import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# Hypothesis falla un ejemplo si tarda más de 200 ms (DeadlineExceeded).
# En una PC ocupada eso vuelve las pruebas intermitentes sin que el código
# tenga errores, así que quitamos ese límite de tiempo.
from hypothesis import settings

settings.register_profile("villa", deadline=None)
settings.load_profile("villa")
