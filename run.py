import subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent
venv_python = ROOT / ".venv" / "Scripts" / "python.exe"
python = str(venv_python) if venv_python.exists() else sys.executable
api = subprocess.Popen([python, "-m", "uvicorn", "task1_knowledge_brain.knowledge_app.main:app",
                        "--host", "127.0.0.1", "--port", "8000"], cwd=ROOT)
time.sleep(3)
ui = subprocess.Popen([python, "-m", "streamlit", "run", "frontend/dashboard.py",
                       "--server.port", "8501"], cwd=ROOT)
try:
    ui.wait()
except KeyboardInterrupt:
    pass
finally:
    ui.terminate()
    api.terminate()
