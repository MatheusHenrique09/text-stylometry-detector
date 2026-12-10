"""Interface web local (apenas stdlib): python -m stylometry.web [--port 8765]"""
from __future__ import annotations

import argparse
import json
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .core import DESCRICAO, TRACOS, calcula_assinatura, parse_assinatura, ranking

STATIC = Path(__file__).parent / "static"
MAX_BODY = 5_000_000


def analisa(payload: dict) -> dict:
    textos = [t for t in payload.get("textos", []) if str(t).strip()]
    if not textos:
        raise ValueError("Informe ao menos um texto candidato.")
    if payload.get("modo") == "texto":
        txt = str(payload.get("referencia_texto", "")).strip()
        if not txt:
            raise ValueError("Informe o texto de referência.")
        ref = calcula_assinatura(txt)
    else:
        ref = parse_assinatura(payload.get("referencia_valores", []))
    res = ranking(textos, ref, bool(payload.get("normalizar")), por="compat")
    return {
        "tracos": list(TRACOS),
        "descricao": DESCRICAO,
        "referencia": ref,
        "confianca": (max(0.0, (res[0].compat - res[1].compat) / res[0].compat)
                      if len(res) > 1 and res[0].compat else 1.0),
        "ranking": [{"indice": r.indice, "distancia": r.distancia, "assinatura": r.assinatura,
                     "contribuicoes": r.contribuicoes, "compat": r.compat,
                     "compat_tracos": r.compat_tracos, "trecho": r.texto[:90]} for r in res],
    }


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body: bytes, ctype="application/json; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._send(200, (STATIC / "index.html").read_bytes(), "text/html; charset=utf-8")
        else:
            self._send(404, b'{"erro":"nao encontrado"}')

    def do_POST(self):
        if self.path != "/api/analisar":
            return self._send(404, b'{"erro":"nao encontrado"}')
        try:
            n = int(self.headers.get("Content-Length", 0))
            if n > MAX_BODY:
                raise ValueError("Requisição grande demais.")
            out = analisa(json.loads(self.rfile.read(n) or b"{}"))
            self._send(200, json.dumps(out).encode())
        except (ValueError, json.JSONDecodeError) as e:
            self._send(400, json.dumps({"erro": str(e)}, ensure_ascii=False).encode())

    def log_message(self, *a):  # silencioso
        pass


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--no-browser", action="store_true")
    a = p.parse_args(argv)
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)  # somente local
    url = f"http://127.0.0.1:{a.port}"
    print(f"Interface em {url}  (Ctrl+C para sair)")
    if not a.no_browser:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
