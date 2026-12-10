# Changelog

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/).

## [0.3.1]

### Corrigido
- CI: removido o Python 3.9 da matriz (sem build para o Ubuntu 26.04 do `ubuntu-latest`) e adicionado `fail-fast: false`. Matriz atual: 3.10, 3.11 e 3.13.
- `requires-python` passou de `>=3.9` para `>=3.10`.
- Erro de grafia "Hapax Legomana" → "Hapax Legomena" (código e README).
- `etc.` no meio da frase (seguido de minúscula ou pontuação) não encerra mais a sentença.

### Adicionado
- Interface web: aviso quando a referência ou um candidato tem menos de 100 palavras.
- Interface web: nota fixa de que o resultado é indício de similaridade, não prova de autoria.
- `CHANGELOG.md`.

### Alterado
- Screenshot da interface comprimido (751 KB → 233 KB).
- Código legado `src/` removido do repositório.
- Testes: 28 (eram 25).

## [0.3.0]

### Corrigido
- Opção *Normalizar* da interface web não tinha efeito sobre a ordem; agora troca o critério para distância normalizada e a interface mostra o critério usado.
- Confiança tinha duas fórmulas diferentes (core e web); agora há uma só (`confianca(res, por)`).
- Abreviações (`Sr.`, `Dra.`...) e decimais (`3.50`, `3,50`) não quebram mais sentenças e frases.
- Apóstrofo tipográfico (`d’água`) e `_` tratados corretamente.
- Servidor: payload que não é objeto JSON, `Content-Length` negativo e query string (`/?x=1`) retornam respostas corretas.

### Adicionado
- CLI: opção `--por`, compatibilidade na saída, tratamento de erros (código 2) e aviso para textos curtos.
- Exemplos em `examples/`, CI com GitHub Actions, `build-system` no `pyproject.toml`, 25 testes.
- README completo.

## [0.2.0]
- Pacote instalável, núcleo separado de CLI e interface web, testes iniciais.
