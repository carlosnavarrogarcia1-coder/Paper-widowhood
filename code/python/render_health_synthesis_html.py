import os
import runpy
from pathlib import Path

os.environ["WIDOWHOOD_MD"] = "widowhood_health_production_synthesis_es.md"
os.environ["WIDOWHOOD_HTML"] = "widowhood_health_production_synthesis_es.html"

runpy.run_path(str(Path("scripts") / "render_widowhood_manuscript_html.py"), run_name="__main__")
