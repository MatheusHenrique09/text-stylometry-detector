"""Text Stylometry Detector (método COH-PIAH)."""
from .core import (
    TRACOS,
    Assinatura,
    Resultado,
    avalia_textos,
    calcula_assinatura,
    compara_assinaturas,
    confianca,
    conta_palavras,
    ranking,
)

__all__ = [
    "TRACOS", "Assinatura", "Resultado", "avalia_textos", "calcula_assinatura",
    "compara_assinaturas", "confianca", "conta_palavras", "ranking",
]
__version__ = "0.3.0"
