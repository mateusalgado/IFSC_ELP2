"""Roda os esquemáticos flyback_real_*.asc no LTspice (modo lote) e junta as medições em medidas_real.json.

Os .raw (centenas de MB) ficam FORA do repositório, em C:\\Users\\<user>\\ELP2_sim_runs\\REAL (a pasta inteira com
.asc, .asy e modelos é copiada para lá; isso também confere que o esquemático roda quando a pasta é copiada).
Os .log voltam para ltspice_real/logs/.

Uso (Python do KiCad):  python executa_real.py [caso ...]      (sem argumentos: todos os casos)
Variáveis: ELP2_WORKERS (padrão 2) - simulações em paralelo.
"""
import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gera_asc_real as G                        # noqa: E402

EXE = Path(os.getenv("LOCALAPPDATA", "")) / "Programs/ADI/LTspice/LTspice.exe"
WORKERS = int(os.environ.get("ELP2_WORKERS", "2"))
TIMEOUT = int(os.environ.get("ELP2_TIMEOUT", "7200"))
LOGS = HERE / "logs"


def mede(log):
    txt = log.read_bytes().decode("utf-16-le" if log.read_bytes()[1:2] == b"\x00" else "latin-1", errors="replace")
    txt = txt.replace("\x00", "")
    out = {}
    for m in re.finditer(r"(?im)^([a-z0-9_]+):.*?=\s*([-+\d.eE]+)(?:\s|$)", txt):
        out[m[1].lower()] = float(m[2])
    for m in re.finditer(r"(?im)^(t_vo11):.*?=([-+\d.eE]+)", txt):
        out[m[1].lower()] = float(m[2])
    return out, txt


def roda(nome, pasta):
    asc = pasta / f"flyback_real_{nome}.asc"
    log = asc.with_suffix(".log")
    log.unlink(missing_ok=True)
    t0 = time.time()
    r = subprocess.run([str(EXE), "-b", "-Run", str(asc)], timeout=TIMEOUT, creationflags=subprocess.CREATE_NO_WINDOW)
    med, txt = mede(log)
    LOGS.mkdir(exist_ok=True)
    shutil.copyfile(log, LOGS / log.name)
    if r.returncode or "Total elapsed time" not in txt:
        raise RuntimeError(f"{nome}: falhou\n{txt[-800:]}")
    med["tempo_s"] = round(time.time() - t0, 1)
    print(f"{nome}: {med['tempo_s']} s, Vo = {med.get('vo_avg')}, Vds_max = {med.get('vds_max')}", flush=True)
    return nome, med


if __name__ == "__main__":
    casos = [c["nome"] for c in G.casos()]
    sel = sys.argv[1:] or casos
    pasta = G.copia_para_execucao()
    dest = HERE / "medidas_real.json"
    dados = json.loads(dest.read_text(encoding="utf-8")) if dest.exists() else {}
    erros = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as pool:
        for f in concurrent.futures.as_completed([pool.submit(roda, c, pasta) for c in sel]):
            try:
                k, v = f.result()
                dados[k] = v
                dest.write_text(json.dumps(dados, indent=2, sort_keys=True), encoding="utf-8")
            except Exception as e:                      # noqa: BLE001
                erros.append(str(e))
                print("FALHA", e, flush=True)
    sys.exit(1 if erros else 0)
