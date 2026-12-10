"""CLI: python -m stylometry.cli [-r ref.txt | --sig 1,2,3,4,5,6] textos... """
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import TRACOS, calcula_assinatura, confianca, parse_assinatura, ranking


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="stylometry", description="Detector de estilo COH-PIAH")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("-r", "--referencia", type=Path, help="arquivo de texto do autor de referência")
    g.add_argument("--sig", help="assinatura: WAL,TTR,HLR,SAL,SAC,PAL")
    p.add_argument("textos", nargs="+", type=Path, help="arquivos de texto a comparar")
    p.add_argument("-n", "--normalizar", action="store_true", help="normaliza a escala dos traços")
    p.add_argument("--json", action="store_true", help="saída em JSON")
    a = p.parse_args(argv)

    ref = (calcula_assinatura(a.referencia.read_text(encoding="utf-8"))
           if a.referencia else parse_assinatura(a.sig.split(",")))
    conteudos = [t.read_text(encoding="utf-8") for t in a.textos]
    res = ranking(conteudos, ref, a.normalizar)

    if a.json:
        print(json.dumps({
            "referencia": dict(zip(TRACOS, ref)),
            "confianca": confianca(res),
            "ranking": [{"arquivo": str(a.textos[r.indice - 1]), "distancia": r.distancia,
                         "assinatura": dict(zip(TRACOS, r.assinatura))} for r in res],
        }, ensure_ascii=False, indent=2))
    else:
        for pos, r in enumerate(res, 1):
            print(f"{pos}. {a.textos[r.indice - 1]}  distância={r.distancia:.4f}")
        print(f"\nMais parecido: {a.textos[res[0].indice - 1]} (confiança {confianca(res):.0%})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
