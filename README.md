# 🔎 text-stylometry-detector

[![CI](https://github.com/MatheusHenrique09/text-stylometry-detector/actions/workflows/ci.yml/badge.svg)](https://github.com/MatheusHenrique09/text-stylometry-detector/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![Dependências](https://img.shields.io/badge/depend%C3%AAncias-nenhuma-brightgreen)
![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-lightgrey)

Detector de **estilo de escrita** em português, baseado no método **COH-PIAH**. A ferramenta calcula uma "assinatura" numérica de cada texto e aponta qual dos textos candidatos mais se parece com o de um autor de referência.

Tudo em Python puro (somente biblioteca padrão), com **CLI**, **interface web local** e **API Python**.

![Interface](docs/interface.png)

---

## Sumário
- [O que é estilometria?](#o-que-é-estilometria)
- [Como funciona](#como-funciona)
- [Instalação](#instalação)
- [Uso](#uso)
- [Como o ranking é calculado](#como-o-ranking-é-calculado)
- [Limitações](#limitações)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Testes](#testes)
- [O que mudou na v0.3](#o-que-mudou-na-v03)
- [Roadmap](#roadmap)
- [Licença](#licença)

---

## O que é estilometria?

Estilometria é a análise estatística do estilo de escrita. A ideia é que cada autor tem hábitos linguísticos relativamente estáveis: o tamanho típico das palavras, o quanto repete vocabulário, o comprimento das sentenças, o uso de vírgulas. Medindo esses hábitos, é possível comparar textos e estimar qual deles se parece mais com o estilo de um autor.

O **COH-PIAH** é um exercício clássico de cursos introdutórios de Python: dada a assinatura de um autor, identificar qual de vários textos é o mais parecido.

## Como funciona

O texto é dividido em **sentenças** (separadas por `. ! ? …`) e as sentenças em **frases** (separadas por `, : ;`). A partir daí são calculadas seis métricas, que formam a assinatura `[WAL, TTR, HLR, SAL, SAC, PAL]`:

| Sigla | Nome | Cálculo |
|-------|------|---------|
| **WAL** | Tamanho médio de palavra | soma dos caracteres das palavras ÷ nº de palavras |
| **TTR** | Relação Type-Token | palavras diferentes ÷ nº de palavras |
| **HLR** | Razão Hapax Legomana | palavras que aparecem **uma única vez** ÷ nº de palavras |
| **SAL** | Tamanho médio de sentença | soma dos caracteres das sentenças ÷ nº de sentenças |
| **SAC** | Complexidade da sentença | nº de frases ÷ nº de sentenças |
| **PAL** | Tamanho médio de frase | soma dos caracteres das frases ÷ nº de frases |

Detalhes da tokenização:
- Maiúsculas e minúsculas contam igual (`Casa` = `casa`).
- Pontuação, aspas e parênteses não viram parte da palavra.
- Hífen e apóstrofo internos são preservados (`guarda-chuva`, `d'água`, `d’água`).
- Abreviações como `Sr.`, `Dra.` e `Prof.` não encerram sentença.
- Números decimais (`3.50`, `3,50`) não quebram sentença nem frase.
- Sentenças e frases vazias são descartadas.

## Instalação

Requer Python 3.9 ou superior e nenhuma biblioteca externa.

```bash
git clone https://github.com/MatheusHenrique09/text-stylometry-detector.git
cd text-stylometry-detector

# opcional: instala os comandos `stylometry` e `stylometry-web`
pip install .
```

Sem instalar, tudo funciona com `python -m` a partir da pasta do projeto.

## Uso

### Interface web

```bash
python -m stylometry.web                 # abre http://127.0.0.1:8765
python -m stylometry.web --port 9000 --no-browser
```

Informe a referência (colando um texto ou digitando as 6 métricas), cole os textos candidatos e clique em **Analisar**. O servidor escuta apenas em `127.0.0.1`.

### Linha de comando

```bash
# referência a partir de um arquivo de texto
python -m stylometry.cli -r examples/referencia.txt examples/texto_a.txt examples/texto_b.txt
```

Saída:

```
1. examples/texto_a.txt  distância=2.0955  compatibilidade=95%
2. examples/texto_b.txt  distância=38.6410  compatibilidade=57%

Mais parecido: examples/texto_a.txt (confiança 95%)
```

Outras opções:

```bash
# referência como assinatura já conhecida (use ponto decimal)
python -m stylometry.cli --sig 4.79,0.69,0.56,80.5,2.5,36.7 a.txt b.txt

# normaliza a escala dos traços (ver abaixo)
python -m stylometry.cli -r ref.txt a.txt b.txt -n

# ordena pela compatibilidade relativa em vez da distância
python -m stylometry.cli -r ref.txt a.txt b.txt --por compat

# saída em JSON
python -m stylometry.cli -r ref.txt a.txt b.txt --json
```

| Opção | Descrição |
|-------|-----------|
| `-r`, `--referencia` | arquivo `.txt` (UTF-8) do autor de referência |
| `--sig` | assinatura pronta: `WAL,TTR,HLR,SAL,SAC,PAL` |
| `-n`, `--normalizar` | divide cada diferença pela amplitude do traço (vale para `--por distancia`) |
| `--por` | critério de ordenação: `distancia` (padrão) ou `compat` |
| `--json` | resultado em JSON |

Códigos de saída: `0` sucesso, `2` erro de entrada (arquivo ausente, assinatura inválida). Textos com menos de 100 palavras geram um aviso no `stderr`.

### API Python

```python
from stylometry import calcula_assinatura, ranking, confianca, avalia_textos

ref = calcula_assinatura(open("examples/referencia.txt", encoding="utf-8").read())
candidatos = [open(f, encoding="utf-8").read()
              for f in ("examples/texto_a.txt", "examples/texto_b.txt")]

res = ranking(candidatos, ref)            # ordenado do mais ao menos parecido
print(res[0].indice, res[0].distancia, res[0].compat)   # índice é 1-based
print(confianca(res))                     # margem entre o 1º e o 2º

print(avalia_textos(candidatos, ref))     # só o índice do vencedor (como no enunciado original)
```

## Como o ranking é calculado

Existem dois critérios, e o resultado sempre informa qual foi usado.

**Distância (método original).** Média das diferenças absolutas entre as assinaturas. Quanto **menor**, mais parecido. Como SAL e PAL ficam na casa das dezenas de caracteres e TTR/HLR entre 0 e 1, SAL/PAL tendem a dominar a média. A opção `normalizar` divide cada diferença pela amplitude do traço (máximo menos mínimo entre referência e candidatos) para equilibrar os pesos.

**Compatibilidade relativa (0–100%).** Para cada métrica, `1 − |texto − referência| / maior dos dois`, e a compatibilidade do texto é a média das seis. Não depende de escala, por isso é a base legível da interface.

Onde cada um é usado:

| Contexto | Critério padrão |
|----------|-----------------|
| CLI | distância (`--por compat` para trocar) |
| Interface web | compatibilidade; com **Normalizar** marcado, distância normalizada |
| `ranking()` / `avalia_textos()` | distância |

**Confiança** é a margem relativa entre o 1º e o 2º colocado no critério usado (0% = empate, 100% = muito distinto). Ela mede o quanto o vencedor se destaca, e não a probabilidade de acerto.

## Limitações

- **Textos curtos são instáveis.** Abaixo de ~100 palavras, TTR e HLR variam demais para comparar. Textos com milhares de palavras dão resultados bem mais estáveis.
- **Poucas métricas.** Seis traços de superfície capturam estilo de forma grosseira. Gênero, tema e época do texto influenciam tanto quanto o autor.
- **Não é prova de autoria.** O resultado é um indício de similaridade, não uma identificação. Não use como evidência isolada.
- **Sem validação em corpus rotulado.** Os limiares de "muito compatível" na interface (80% / 50%) são heurísticos.
- **Divisão de sentenças por regex.** Cobre abreviações comuns e decimais, mas não é um segmentador linguístico completo (por exemplo, `etc.` no meio de frase encerra a sentença).
- **Foco em português.** A tokenização funciona com acentos e Unicode, mas as heurísticas de abreviação são do português.

## Estrutura do projeto

```
text-stylometry-detector/
├── stylometry/
│   ├── core.py         # assinatura, distância, compatibilidade, ranking
│   ├── cli.py          # interface de linha de comando
│   ├── web.py          # servidor HTTP local (stdlib) + API /api/analisar
│   └── static/index.html
├── examples/           # textos de exemplo (referência e candidatos)
├── tests/test_core.py  # núcleo, CLI e servidor HTTP
├── docs/interface.png
├── .github/workflows/ci.yml
└── pyproject.toml
```

## Testes

```bash
pip install pytest
python -m pytest
```

A suíte cobre tokenização (abreviações, decimais, apóstrofos), cálculo das métricas, ranking, confiança, a CLI e o servidor HTTP (payloads inválidos, `Content-Length` negativo, query string). O CI roda em Python 3.9, 3.11 e 3.13.

## O que mudou na v0.3

- **Correção:** a opção *Normalizar* da interface web não tinha efeito sobre a ordem; agora ela troca o critério para distância normalizada e a interface mostra o critério usado.
- **Correção:** a confiança tinha duas fórmulas diferentes (core e web); agora há uma só (`confianca(res, por)`).
- **Correção:** abreviações (`Sr.`, `Dra.`...) e decimais (`3.50`, `3,50`) não quebram mais sentenças e frases.
- **Correção:** apóstrofo tipográfico (`d’água`) e `_` tratados corretamente.
- **Servidor mais robusto:** payload que não é objeto JSON, `Content-Length` negativo e query string (`/?x=1`) agora retornam respostas corretas em vez de derrubar a conexão ou dar 404.
- **CLI:** opção `--por`, compatibilidade na saída, tratamento de erros (código 2) e aviso para textos curtos.
- **Novo:** exemplos em `examples/`, CI com GitHub Actions, `pyproject.toml` com `build-system`, 25 testes.

## Roadmap

1. Normalizar por padrão com z-score calculado em um corpus de referência.
2. Mais traços: pontuação por palavra, stopwords, n-gramas de caracteres, Burrows' Delta.
3. Textos longos: dividir em janelas e medir a variância da assinatura.
4. Upload de arquivos (`.txt`, `.pdf`, `.docx`) e exportação em CSV/PDF na interface.
5. Gráfico radar das 6 métricas e explicação em linguagem natural dos traços decisivos.
6. Validação com corpus rotulado (precisão/recall) e calibração do limiar de confiança.
7. Lematização (spaCy/NLTK) para TTR/HLR menos sensíveis à flexão.
8. Tipagem com mypy e publicação no PyPI.

## Licença

Distribuído sob a [licença MIT](LICENSE).
