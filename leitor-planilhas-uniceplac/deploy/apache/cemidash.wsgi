import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR / "leitor-planilhas-uniceplac"

for path in (BASE_DIR, PROJECT_DIR):
    path_str = str(path)
    if path_str not in sys.path:
        sys.path.insert(0, path_str)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "leitor_planilhas.settings")

from django.core.wsgi import get_wsgi_application

application = get_wsgi_application()
