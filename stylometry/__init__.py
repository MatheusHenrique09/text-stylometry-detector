"""Text Stylometry Detector (método COH-PIAH)."""
from .core import (
    TRACOS,
    Assinatura,
    Resultado,
    avalia_textos,
    calcula_assinatura,
    compara_assinaturas,
    ranking,
)

__all__ = [
    "TRACOS", "Assinatura", "Resultado", "avalia_textos",
    "calcula_assinatura", "compara_assinaturas", "ranking",
]
__version__ = "0.2.0"
