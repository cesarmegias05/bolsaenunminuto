"""Repite cada 10 minutos lo que haya fallado hoy en "Contenido diario" e "Historias de Europa".

Solo repite los trabajos fallidos; publicar.py se salta lo que ya salió. Para al salir todo o al acabar el día.
"""
import json
import os
import subprocess
import time
from datetime import datetime
from zoneinfo import ZoneInfo

MADRID = ZoneInfo("Europe/Madrid")
REPO = os.environ["GITHUB_REPOSITORY"]
FLUJOS = os.environ.get("FLUJOS", "diario.yml europa.yml").split()
EVENTO = os.environ.get("EVENTO", "schedule")   # lo lanzado a mano no se repite
ESPERA = int(os.environ.get("ESPERA", 600))
LIMITE = 5.5 * 3600   # un trabajo de GitHub dura 6 h como máximo; la pasada de cada hora toma el relevo


def gh(*args):
    r = subprocess.run(["gh", "api", *args], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr.strip())
    return json.loads(r.stdout or "{}")


def ultima_de(flujo, dia):
    """Última ejecución programada de ese día, o None."""
    for run in gh(f"repos/{REPO}/actions/workflows/{flujo}/runs?event={EVENTO}&per_page=1")["workflow_runs"]:
        if datetime.fromisoformat(run["created_at"]).astimezone(MADRID).date() == dia:
            return run


def corregida_a_mano(flujo, run):
    """True si después se lanzó a mano y salió bien: repetir la de la mañana publicaría dos veces."""
    manual = gh(f"repos/{REPO}/actions/workflows/{flujo}/runs?event=workflow_dispatch&per_page=1")["workflow_runs"]
    return bool(manual) and manual[0]["created_at"] > run["created_at"] and (
        manual[0]["status"] != "completed" or manual[0]["conclusion"] == "success")


def main():
    inicio, dia, relanzadas = time.time(), datetime.now(MADRID).date(), set()
    while time.time() - inicio < LIMITE and datetime.now(MADRID).date() == dia:
        pendiente = False
        for flujo in FLUJOS:
            try:
                run = ultima_de(flujo, dia)
                if not run or corregida_a_mano(flujo, run):
                    continue
                if run["status"] != "completed":
                    pendiente |= run["id"] in relanzadas
                elif run["conclusion"] in ("failure", "timed_out"):
                    pendiente = True
                    gh("-X", "POST", f"repos/{REPO}/actions/runs/{run['id']}/rerun-failed-jobs")
                    relanzadas.add(run["id"])
                    print(f"{flujo}: repetido tras el intento {run['run_attempt']}", flush=True)
            except RuntimeError as e:
                pendiente = True
                print(f"{flujo}: {e}", flush=True)
        if not pendiente:
            print("Nada pendiente")
            return
        time.sleep(ESPERA)


if __name__ == "__main__":
    main()
