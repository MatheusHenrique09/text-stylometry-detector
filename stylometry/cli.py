"""CLI: python -m stylometry.cli [-r ref.txt | --sig 1,2,3,4,5,6] textos... """
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import TRACOS, calcula_assinatura, conta_palavras, confianca, parse_assinatura, ranking

MIN_PALAVRAS = 100  # abaixo disso TTR/HLR ficam pouco confiáveis


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="stylometry", description="Detector de estilo COH-PIAH")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("-r", "--referencia", type=Path, help="arquivo de texto do autor de referência")
    g.add_argument("--sig", help="assinatura: WAL,TTR,HLR,SAL,SAC,PAL")
    p.add_argument("textos", nargs="+", type=Path, help="arquivos de texto a comparar")
    p.add_argument("-n", "--normalizar", action="store_true",
                   help="normaliza a escala dos traços (vale para --por distancia)")
    p.add_argument("--por", choices=("distancia", "compat"), default="distancia",
                   help="critério de ordenação (padrão: distancia, método original)")
    p.add_argument("--json", action="store_true", help="saída em JSON")
    a = p.parse_args(argv)

    try:
        texto_ref = a.referencia.read_text(encoding="utf-8") if a.referencia else None
        conteudos = [t.read_text(encoding="utf-8") for t in a.textos]
        ref = calcula_assinatura(texto_ref) if texto_ref is not None \
            else parse_assinatura(a.sig.split(","))
    except (OSError, UnicodeDecodeError, ValueError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 2

    entradas = ([(a.referencia, texto_ref)] if texto_ref is not None else []) + \
        list(zip(a.textos, conteudos))
    for caminho, txt in entradas:
        if conta_palavras(txt) < MIN_PALAVRAS:
            print(f"aviso: {caminho} tem menos de {MIN_PALAVRAS} palavras; "
                  "TTR e HLR podem não ser confiáveis.", file=sys.stderr)

    res = ranking(conteudos, ref, a.normalizar, por=a.por)
    conf = confianca(res, a.por)

    if a.json:
        print(json.dumps({
            "referencia": dict(zip(TRACOS, ref)),
            "criterio": a.por,
            "confianca": conf,
            "ranking": [{"arquivo": str(a.textos[r.indice - 1]), "distancia": r.distancia,
                         "compatibilidade": r.compat,
                         "assinatura": dict(zip(TRACOS, r.assinatura))} for r in res],
        }, ensure_ascii=False, indent=2))
    else:
        for pos, r in enumerate(res, 1):
            print(f"{pos}. {a.textos[r.indice - 1]}  distância={r.distancia:.4f}  "
                  f"compatibilidade={r.compat:.0%}")
        print(f"\nMais parecido: {a.textos[res[0].indice - 1]} (confiança {conf:.0%})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
