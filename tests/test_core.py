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


# ---------------------------------------------------------------- v0.3: tokenização
def test_abreviacoes_nao_encerram_sentenca():
    assert separa_sentencas("O Sr. Silva e a Dra. Lima chegaram. Ok!") == \
        ["O Sr. Silva e a Dra. Lima chegaram", "Ok"]


def test_decimais_nao_quebram_sentenca_nem_frase():
    from stylometry.core import separa_frases
    assert separa_sentencas("Pagou R$ 3.50 hoje. Ok!") == ["Pagou R$ 3.50 hoje", "Ok"]
    assert separa_frases("pagou 3,50, depois saiu") == ["pagou 3,50", "depois saiu"]
    assert separa_palavras("custa 3,50 ou 3.50") == ["custa", "3,50", "ou", "3.50"]


def test_apostrofo_tipografico_e_underscore():
    assert separa_palavras("d’água d'água") == ["d’água", "d'água"]
    assert separa_palavras("a_b") == ["a", "b"]


def test_conta_palavras():
    from stylometry import conta_palavras
    assert conta_palavras("Um, dois. Três!") == 3


# ---------------------------------------------------------------- v0.3: confiança e critério
def test_confianca_por_criterio():
    from stylometry import confianca
    ref = calcula_assinatura("O gato dorme. O cão late.")
    textos = ["O rato foge. O gato come.", "Compre agora, aproveite a oferta imperdível de hoje mesmo!"]
    for por in ("distancia", "compat"):
        c = confianca(ranking(textos, ref, por=por), por)
        assert 0.0 <= c <= 1.0
    assert confianca([], "compat") == 0.0
    assert confianca(ranking(textos[:1], ref), "distancia") == 1.0


def test_web_normalizar_muda_criterio():
    base = {"modo": "valores", "referencia_valores": [4.5, .6, .4, 60, 2, 30],
            "textos": ["Casa grande, janela azul. O dia passou devagar, sem pressa.", "Sim. Não."]}
    sem = analisa(base)
    com = analisa({**base, "normalizar": True})
    assert sem["criterio"] != com["criterio"]
    assert "normalizada" in com["criterio"]
    # a confiança da web é a mesma função do core, para o mesmo critério
    from stylometry import confianca
    res = ranking(base["textos"], base["referencia_valores"], por="compat")
    assert sem["confianca"] == pytest.approx(confianca(res, "compat"))


def test_analisa_valida_tipos():
    for ruim in ([1], "x", None, {"textos": "abc"}, {"textos": ["a"], "referencia_valores": "123456"}):
        with pytest.raises(ValueError):
            analisa(ruim)


# ---------------------------------------------------------------- servidor HTTP
@pytest.fixture
def servidor():
    import threading
    from http.server import ThreadingHTTPServer
    from stylometry.web import Handler
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    yield srv.server_address[1]
    srv.shutdown()
    srv.server_close()


def _req(porta, metodo, caminho, corpo=None, headers=None):
    import http.client
    c = http.client.HTTPConnection("127.0.0.1", porta, timeout=5)
    c.putrequest(metodo, caminho)
    for k, v in (headers or {}).items():
        c.putheader(k, v)
    if corpo is not None and "Content-Length" not in (headers or {}):
        c.putheader("Content-Length", str(len(corpo)))
    c.endheaders(corpo)
    r = c.getresponse()
    return r.status, r.read()


def test_http_get_com_query_string(servidor):
    status, corpo = _req(servidor, "GET", "/?x=1")
    assert status == 200 and b"<html" in corpo.lower()
    assert _req(servidor, "GET", "/nada")[0] == 404


def test_http_payload_nao_objeto_retorna_400(servidor):
    status, _ = _req(servidor, "POST", "/api/analisar", b"[1]")
    assert status == 400


def test_http_content_length_negativo_retorna_400(servidor):
    status, _ = _req(servidor, "POST", "/api/analisar", None, {"Content-Length": "-1"})
    assert status == 400


def test_http_analise_ok(servidor):
    import json
    corpo = json.dumps({"modo": "texto", "referencia_texto": "Eu vou. Tu vais.",
                        "textos": ["Ele vai. Nós vamos."]}).encode()
    status, resp = _req(servidor, "POST", "/api/analisar", corpo)
    assert status == 200 and json.loads(resp)["ranking"][0]["indice"] == 1


# ---------------------------------------------------------------- CLI
def test_cli_ordena_e_imprime(tmp_path, capsys):
    from stylometry.cli import main
    ref = tmp_path / "ref.txt"; ref.write_text("O gato dorme. O cão late.", encoding="utf-8")
    a = tmp_path / "a.txt"; a.write_text("O rato foge. O gato come.", encoding="utf-8")
    b = tmp_path / "b.txt"; b.write_text("Compre agora, aproveite a oferta imperdível de hoje mesmo!", encoding="utf-8")
    assert main(["-r", str(ref), str(b), str(a)]) == 0
    out = capsys.readouterr().out
    assert out.splitlines()[0].startswith("1. ") and "a.txt" in out.splitlines()[0]
    assert "Mais parecido" in out


def test_cli_json_e_erros(tmp_path, capsys):
    import json
    from stylometry.cli import main
    a = tmp_path / "a.txt"; a.write_text("Um texto, qualquer.", encoding="utf-8")
    assert main(["--sig", "4,0.6,0.4,50,2,25", str(a), "--json", "--por", "compat"]) == 0
    dados = json.loads(capsys.readouterr().out)
    assert dados["criterio"] == "compat" and len(dados["ranking"]) == 1
    assert main(["--sig", "1,2", str(a)]) == 2                      # assinatura inválida
    assert main(["--sig", "4,0.6,0.4,50,2,25", str(tmp_path / "x.txt")]) == 2  # arquivo ausente


# ---------------------------------------------------------------- v0.3.1
def test_etc_no_meio_da_frase_nao_encerra_sentenca():
    assert separa_sentencas("Comprou pão, leite etc. e saiu cedo.") == \
        ["Comprou pão, leite etc. e saiu cedo"]
    # no fim da sentença (seguido de maiúscula), continua encerrando
    assert separa_sentencas("Comprou pão, leite etc. Depois saiu.") == \
        ["Comprou pão, leite etc", "Depois saiu"]


def test_hlr_descricao_correta():
    from stylometry.core import DESCRICAO
    assert "Legomena" in DESCRICAO["HLR"]


def test_web_avisa_texto_curto_e_nao_avisa_texto_longo():
    curto = analisa({"modo": "valores", "referencia_valores": [4.5, .6, .4, 60, 2, 30],
                     "textos": ["Texto bem curto."]})
    assert curto["avisos"] and "Texto 1" in curto["avisos"][0]
    longo = " ".join(f"palavra{i}" for i in range(150)) + "."
    ok = analisa({"modo": "texto", "referencia_texto": longo, "textos": [longo]})
    assert ok["avisos"] == []
    ref_curta = analisa({"modo": "texto", "referencia_texto": "Oi, tudo bem.", "textos": [longo]})
    assert any("referência" in a for a in ref_curta["avisos"])
