import pytest
from stylometry import calcula_assinatura, compara_assinaturas, avalia_textos, ranking
from stylometry.core import separa_sentencas, separa_palavras, parse_assinatura
from stylometry.web import analisa


def test_vazio():
    assert calcula_assinatura("") == [0.0] * 6
    assert calcula_assinatura("...!?") == [0.0] * 6


def test_espaco_final_nao_cria_sentenca_vazia():
    assert separa_sentencas("Olá mundo. ") == ["Olá mundo"]


def test_pontuacao_nao_vira_palavra():
    assert separa_palavras('"Casa" (grande), guarda-chuva d\'água') == ["Casa", "grande", "guarda-chuva", "d'água"]


def test_assinatura_simples():
    wal, ttr, hlr, sal, sac, pal = calcula_assinatura("a b, a c.")
    assert (wal, ttr, hlr) == (1.0, 0.75, 0.5)
    assert sac == 2.0


def test_maiusculas_contam_igual():
    assert calcula_assinatura("Casa casa")[1] == 0.5


def test_distancia_zero_para_igual():
    s = calcula_assinatura("Um texto, qualquer.")
    assert compara_assinaturas(s, s) == 0


def test_avalia_escolhe_mais_parecido():
    ref = calcula_assinatura("O gato dorme. O cão late.")
    assert avalia_textos(["Compre agora, aproveite a oferta imperdível de hoje mesmo!", "O rato foge. O gato come."], ref) == 2


def test_lista_vazia():
    assert avalia_textos([], [0] * 6) == 0


def test_normalizar_muda_pesos():
    ref = [4, .6, .4, 50, 2, 25]
    assert len(ranking(["a b c. d e f."], ref, normalizar=True)) == 1


def test_parse_virgula_decimal():
    assert parse_assinatura(["4,5", "0.6", 1, 2, 3, 4])[0] == 4.5
    with pytest.raises(ValueError):
        parse_assinatura([1, 2])


def test_api():
    out = analisa({"modo": "texto", "referencia_texto": "Eu vou. Tu vais.", "textos": ["Ele vai. Nós vamos.", ""]})
    assert len(out["ranking"]) == 1
    with pytest.raises(ValueError):
        analisa({"textos": []})


def test_compatibilidade():
    from stylometry.core import compatibilidade, compat_tracos
    a = [4, .5, .5, 80, 2, 40]
    assert compatibilidade(a, a) == 1.0
    assert compat_tracos([0] * 6, [0] * 6) == [1.0] * 6
    assert compatibilidade(a, [8, 1, 1, 160, 4, 80]) == 0.5
    r = ranking(["O gato dorme. O cão late.", "Compre agora! Aproveite!"], calcula_assinatura("O gato dorme. O cão late."), por="compat")
    assert r[0].indice == 1 and r[0].compat == 1.0
