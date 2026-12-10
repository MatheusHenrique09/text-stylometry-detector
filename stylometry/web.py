"""Interface web local (apenas stdlib): python -m stylometry.web [--port 8765]"""
from __future__ import annotations

import argparse
import json
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from .core import (DESCRICAO, TRACOS, calcula_assinatura, confianca, conta_palavras,
                   parse_assinatura, ranking)

STATIC = Path(__file__).parent / "static"
MIN_PALAVRAS = 100  # abaixo disso TTR/HLR ficam pouco confiáveis
MAX_BODY = 5_000_000

CRITERIOS = {
    "compat": "compatibilidade relativa",
    "distancia": "distância com escala normalizada",
}


def analisa(payload: dict) -> dict:
    if not isinstance(payload, dict):
        raise ValueError("Requisição inválida: esperado um objeto JSON.")
    brutos = payload.get("textos", [])
    if not isinstance(brutos, list):
        raise ValueError("'textos' deve ser uma lista.")
    textos = [str(t) for t in brutos if str(t).strip()]
    if not textos:
        raise ValueError("Informe ao menos um texto candidato.")
    avisos = []
    if payload.get("modo") == "texto":
        txt = str(payload.get("referencia_texto", "")).strip()
        if not txt:
            raise ValueError("Informe o texto de referência.")
        ref = calcula_assinatura(txt)
        if conta_palavras(txt) < MIN_PALAVRAS:
            avisos.append(f"O texto de referência tem menos de {MIN_PALAVRAS} palavras.")
    else:
        valores = payload.get("referencia_valores", [])
        if not isinstance(valores, list):
            raise ValueError("'referencia_valores' deve ser uma lista de 6 números.")
        ref = parse_assinatura(valores)

    # "Normalizar" troca o critério: a escala só existe na distância, então a ordenação
    # passa a ser pela distância normalizada. Sem ela, ordena pela compatibilidade relativa.
    for i, t in enumerate(textos, 1):
        if conta_palavras(t) < MIN_PALAVRAS:
            avisos.append(f"O Texto {i} tem menos de {MIN_PALAVRAS} palavras.")
    normalizar = bool(payload.get("normalizar"))
    por = "distancia" if normalizar else "compat"
    res = ranking(textos, ref, normalizar=normalizar, por=por)
    return {
        "tracos": list(TRACOS),
        "descricao": DESCRICAO,
        "referencia": ref,
        "criterio": CRITERIOS[por],
        "avisos": avisos,
        "confianca": confianca(res, por),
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

    def _erro(self, code: int, msg: str):
        self._send(code, json.dumps({"erro": msg}, ensure_ascii=False).encode())

    def do_GET(self):
        if urlsplit(self.path).path in ("/", "/index.html"):
            self._send(200, (STATIC / "index.html").read_bytes(), "text/html; charset=utf-8")
        else:
            self._erro(404, "não encontrado")

    def do_POST(self):
        if urlsplit(self.path).path != "/api/analisar":
            return self._erro(404, "não encontrado")
        try:
            n = int(self.headers.get("Content-Length", 0))
            if n < 0:
                raise ValueError("Content-Length inválido.")
            if n > MAX_BODY:
                raise ValueError("Requisição grande demais.")
            out = analisa(json.loads(self.rfile.read(n) or b"{}"))
            self._send(200, json.dumps(out, ensure_ascii=False).encode())
        except (ValueError, TypeError, json.JSONDecodeError) as e:
            self._erro(400, str(e))
        except Exception:  # nunca derrubar a conexão sem resposta
            self._erro(500, "Erro interno.")

    def log_message(self, *a):  # silencioso
        pass


def main(argv=None):
    p = argparse.ArgumentParser(description="Interface web local do detector de estilo")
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
