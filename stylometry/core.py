"""Núcleo da análise estilométrica (COH-PIAH), sem dependências externas.

Assinatura = [WAL, TTR, HLR, SAL, SAC, PAL]
  WAL  tamanho médio de palavra (caracteres)
  TTR  palavras diferentes / total de palavras
  HLR  palavras que aparecem 1 vez / total de palavras
  SAL  tamanho médio de sentença (caracteres)
  SAC  frases por sentença (complexidade)
  PAL  tamanho médio de frase (caracteres)
"""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field
from typing import List, Optional, Sequence

TRACOS = ("WAL", "TTR", "HLR", "SAL", "SAC", "PAL")
DESCRICAO = {
    "WAL": "Tamanho médio de palavra",
    "TTR": "Relação Type-Token",
    "HLR": "Razão Hapax Legomena",
    "SAL": "Tamanho médio de sentença",
    "SAC": "Complexidade da sentença",
    "PAL": "Tamanho médio de frase",
}

Assinatura = List[float]

_RE_SENTENCA = re.compile(r"[.!?…]+")
_RE_FRASE = re.compile(r"[,:;]+")
# palavra = letras/dígitos (sem "_"), aceitando hífen e apóstrofo (reto ou tipográfico)
# internos (guarda-chuva, d'água, d’água) e números decimais (3.50, 3,50).
_RE_PALAVRA = re.compile(r"\d+(?:[.,]\d+)+|[^\W_]+(?:[-'’][^\W_]+)*", re.UNICODE)

# Abreviações comuns que terminam em ponto sem encerrar a sentença.
_ABREVIACOES = (
    "sr", "sra", "srta", "dr", "dra", "prof", "profa", "av", "exmo", "exma",
    "sto", "sta", "ltda", "cia", "cap", "pág", "págs",
)
_RE_ABREV = re.compile(r"\b(" + "|".join(_ABREVIACOES) + r")\.", re.IGNORECASE)
# "etc." só é abreviação no meio da frase: seguido de minúscula ou de , ; :
_RE_ETC = re.compile(r"\b([Ee][Tt][Cc])\.(?=\s*[,;:a-zà-ÿ])")
_RE_DEC_PONTO = re.compile(r"(?<=\d)\.(?=\d)")
_RE_DEC_VIRGULA = re.compile(r"(?<=\d),(?=\d)")
_PONTO, _VIRGULA = "\ue000", "\ue001"  # marcadores privados (nunca aparecem em texto real)


def _protege(texto: str, virgula: bool = True) -> str:
    """Esconde pontos/vírgulas que não são separadores (abreviações e decimais)."""
    texto = _RE_ABREV.sub(lambda m: m.group(1) + _PONTO, texto)
    texto = _RE_ETC.sub(lambda m: m.group(1) + _PONTO, texto)
    texto = _RE_DEC_PONTO.sub(_PONTO, texto)
    return _RE_DEC_VIRGULA.sub(_VIRGULA, texto) if virgula else texto


def _restaura(texto: str) -> str:
    return texto.replace(_PONTO, ".").replace(_VIRGULA, ",")


def separa_sentencas(texto: str) -> List[str]:
    """Divide em sentenças (. ! ? …), descartando vazias e espaços nas bordas.

    Abreviações (Sr., Dra., Prof. ...) e números decimais (3.50) não encerram sentença.
    """
    partes = _RE_SENTENCA.split(_protege(texto))
    return [_restaura(s).strip() for s in partes if s.strip()]


def separa_frases(sentenca: str) -> List[str]:
    """Divide uma sentença em frases (, : ;), descartando vazias.

    Vírgula decimal (3,50) não separa frases.
    """
    partes = _RE_FRASE.split(_protege(sentenca))
    return [_restaura(f).strip() for f in partes if f.strip()]


def separa_palavras(frase: str) -> List[str]:
    """Extrai palavras ignorando pontuação (aspas, parênteses, travessões)."""
    return _RE_PALAVRA.findall(frase)


def _normaliza(p: str) -> str:
    return p.casefold()


def n_palavras_unicas(palavras: Sequence[str]) -> int:
    """Hapax legomena: palavras com frequência exatamente 1."""
    return sum(1 for c in Counter(map(_normaliza, palavras)).values() if c == 1)


def n_palavras_diferentes(palavras: Sequence[str]) -> int:
    """Tamanho do vocabulário (tipos distintos)."""
    return len({_normaliza(p) for p in palavras})


def conta_palavras(texto: str) -> int:
    """Número de palavras do texto (mesma tokenização da assinatura)."""
    return len(separa_palavras(texto))


def calcula_assinatura(texto: str) -> Assinatura:
    """Calcula [WAL, TTR, HLR, SAL, SAC, PAL]; zeros para texto sem palavras."""
    sentencas = separa_sentencas(texto)
    frases = [f for s in sentencas for f in separa_frases(s)]
    palavras = [w for f in frases for w in separa_palavras(f)]
    n = len(palavras)
    if n == 0 or not sentencas or not frases:
        return [0.0] * 6
    return [
        sum(map(len, palavras)) / n,
        n_palavras_diferentes(palavras) / n,
        n_palavras_unicas(palavras) / n,
        sum(map(len, sentencas)) / len(sentencas),
        len(frases) / len(sentencas),
        sum(map(len, frases)) / len(frases),
    ]


def compara_assinaturas(a: Sequence[float], b: Sequence[float],
                        escala: Optional[Sequence[float]] = None) -> float:
    """Distância média absoluta entre assinaturas (menor = mais parecidas).

    `escala` (opcional): divide cada diferença por um valor por traço, para
    que SAL/PAL (dezenas de caracteres) não dominem TTR/HLR (0–1).
    """
    if len(a) != 6 or len(b) != 6:
        raise ValueError("Assinaturas devem ter 6 valores.")
    return sum(_contrib(a, b, escala)) / 6.0


def _contrib(a: Sequence[float], b: Sequence[float],
             escala: Optional[Sequence[float]]) -> List[float]:
    out = []
    for i in range(6):
        d = abs(a[i] - b[i])
        if escala:
            d = d / escala[i] if escala[i] else 0.0
        out.append(d)
    return out


@dataclass
class Resultado:
    indice: int                 # 1-based, como no enunciado original
    distancia: float
    assinatura: Assinatura
    contribuicoes: List[float] = field(default_factory=list)  # |Δ| por traço
    texto: str = ""
    compat: float = 0.0         # compatibilidade geral, 0–1
    compat_tracos: List[float] = field(default_factory=list)  # por traço, 0–1


def compat_tracos(a: Sequence[float], b: Sequence[float]) -> List[float]:
    """Similaridade por traço em 0–1: 1 - diferença relativa (iguais = 1)."""
    out = []
    for x, y in zip(a, b):
        m = max(abs(x), abs(y))
        out.append(1.0 if m == 0 else max(0.0, 1.0 - abs(x - y) / m))
    return out


def compatibilidade(a: Sequence[float], b: Sequence[float]) -> float:
    """Compatibilidade geral 0–1 (média das similaridades por traço)."""
    c = compat_tracos(a, b)
    return sum(c) / len(c)


def escala_por_traco(assinaturas: Sequence[Sequence[float]], ref: Sequence[float]) -> List[float]:
    """Escala = amplitude (max-min) de cada traço entre referência e candidatos."""
    esc = []
    for i in range(6):
        vals = [s[i] for s in assinaturas] + [ref[i]]
        esc.append(max(vals) - min(vals))
    return esc


def ranking(textos: Sequence[str], ass_ref: Sequence[float],
            normalizar: bool = False, por: str = "distancia") -> List[Resultado]:
    """Ordena do mais ao menos parecido. `por`: "distancia" (método original) ou "compat"."""
    sigs = [calcula_assinatura(t) for t in textos]
    esc = escala_por_traco(sigs, ass_ref) if normalizar and sigs else None
    res = []
    for i, (t, s) in enumerate(zip(textos, sigs), start=1):
        c = _contrib(s, ass_ref, esc)
        ct = compat_tracos(s, ass_ref)
        res.append(Resultado(i, sum(c) / 6.0, s, c, t, sum(ct) / 6.0, ct))
    if por == "compat":
        return sorted(res, key=lambda r: (-r.compat, r.indice))
    return sorted(res, key=lambda r: (r.distancia, r.indice))


def avalia_textos(textos: Sequence[str], ass_ref: Sequence[float],
                  normalizar: bool = False) -> int:
    """Índice (1-based) do texto mais parecido; 0 se `textos` estiver vazio."""
    r = ranking(textos, ass_ref, normalizar)
    return r[0].indice if r else 0


def confianca(res: Sequence[Resultado], por: str = "distancia") -> float:
    """Margem relativa entre 1º e 2º colocado (0 = empate, 1 = muito distinto).

    `por` deve ser o mesmo critério usado no `ranking`: "distancia" (menor é melhor)
    ou "compat" (maior é melhor).
    """
    if not res:
        return 0.0
    if len(res) < 2:
        return 1.0
    if por == "compat":
        a, b = res[0].compat, res[1].compat
        return 1.0 if a == 0 else max(0.0, min(1.0, (a - b) / a))
    a, b = res[0].distancia, res[1].distancia
    return 1.0 if b == 0 else max(0.0, min(1.0, (b - a) / b))


def parse_assinatura(valores: Sequence) -> Assinatura:
    """Converte 6 valores (aceita vírgula decimal) validando o tamanho."""
    if len(valores) != 6:
        raise ValueError("Informe exatamente 6 valores (WAL, TTR, HLR, SAL, SAC, PAL).")
    return [float(str(v).replace(",", ".")) for v in valores]
