import re
from typing import List

"""
Text Stylometry Detector (Método COH-PIAH)
------------------------------------------
Este módulo fornece funcionalidades para análise estatística e estilométrica de textos em português.
A partir de um conjunto de métricas textuais (tamanho de palavras, frases, sentenças e diversidade de vocabulário),
o algoritmo é capaz de comparar a 'assinatura' de estilo de um autor com múltiplos textos para identificar
o de maior similaridade.
"""


def le_assinatura() -> List[float]:
    """
    Solicita ao usuário os 6 traços linguísticos que definem a assinatura de referência.

    Returns:
        List[float]: Lista contendo os 6 valores estatísticos da assinatura de referência:
                     [wal, ttr, hlr, sal, sac, pal].
    """
    print("\n=== Configuração da Assinatura de Referência ===")
    wal = float(input("Digite o tamanho médio de palavra (WAL): "))
    ttr = float(input("Digite a relação Type-Token (TTR): "))
    hlr = float(input("Digite a Razão Hapax Legomana (HLR): "))
    sal = float(input("Digite o tamanho médio de sentença (SAL): "))
    sac = float(input("Digite a complexidade média da sentença (SAC): "))
    pal = float(input("Digite o tamanho médio de frase (PAL): "))

    return [wal, ttr, hlr, sal, sac, pal]


def le_textos() -> List[str]:
    """
    Coleta uma sequência de textos inseridos pelo usuário via CLI até que uma linha vazia seja enviada.

    Returns:
        List[str]: Lista de textos fornecidos para análise.
    """
    textos = []
    i = 1
    print("\n=== Entrada de Textos para Análise ===")
    while True:
        texto = input(f"\nDigite o texto {i} (ou pressione ENTER para finalizar): ").strip()
        if not texto:
            break
        textos.append(texto)
        i += 1
    return textos


def separa_sentencas(texto: str) -> List[str]:
    """
    Divide um texto bruto em uma lista de sentenças com base em pontuações de fim de frase (. ! ?).

    Args:
        texto (str): O texto completo a ser segmentado.

    Returns:
        List[str]: Lista de sentenças extraídas.
    """
    # Regex para quebrar o texto onde houver um ou mais pontos, exclamações ou interrogações
    sentencas = re.split(r'[.!?]+', texto)
    
    # Remove elemento vazio caso o texto termine com pontuação
    if sentencas and sentencas[-1] == '':
        sentencas.pop()
        
    return sentencas


def separa_frases(sentenca: str) -> List[str]:
    """
    Divide uma sentença em frases com base em pontuações intermediárias (, : ;).

    Args:
        sentenca (str): A sentença a ser dividida.

    Returns:
        List[str]: Lista de frases componentes.
    """
    return re.split(r'[,:;]+', sentenca)


def separa_palavras(frase: str) -> List[str]:
    """
    Quebra uma frase em palavras utilizando os espaços em branco como delimitadores.

    Args:
        frase (str): A frase a ser dividida.

    Returns:
        List[str]: Lista de palavras obtidas.
    """
    return frase.split()


def n_palavras_unicas(lista_palavras: List[str]) -> int:
    """
    Calcula o número de palavras que aparecem exatamente UMA vez (Hapax Legomena).

    Args:
        lista_palavras (List[str]): Lista de palavras do texto.

    Returns:
        int: Total de palavras únicas presentes no texto.
    """
    freq = {}
    for palavra in lista_palavras:
        p = palavra.lower()
        freq[p] = freq.get(p, 0) + 1

    # Contabiliza quantas palavras possuem frequência igual a 1
    unicas = sum(1 for p, contagem in freq.items() if contagem == 1)
    return unicas


def n_palavras_diferentes(lista_palavras: List[str]) -> int:
    """
    Calcula o tamanho do vocabulário do texto (quantidade de palavras distintas).

    Args:
        lista_palavras (List[str]): Lista de palavras do texto.

    Returns:
        int: Número total de palavras distintas.
    """
    freq = {}
    for palavra in lista_palavras:
        p = palavra.lower()
        freq[p] = freq.get(p, 0) + 1
    return len(freq)


def extrai_palavras(texto: str) -> List[str]:
    """
    Função utilitária para extrair todas as palavras de um texto bruto, 
    percorrendo suas sentenças e frases.

    Args:
        texto (str): O texto bruto original.

    Returns:
        List[str]: Lista contendo todas as palavras extraídas.
    """
    sentencas = separa_sentencas(texto)
    frases = []
    for s in sentencas:
        frases.extend(separa_frases(s))
    
    palavras = []
    for f in frases:
        palavras.extend(separa_palavras(f))
        
    return palavras


def calcula_assinatura(texto: str) -> List[float]:
    """
    Calcula a assinatura estilométrica de um texto contendo 6 métricas estatísticas:
    1. WAL: Tamanho médio de palavra
    2. TTR: Relação Type-Token
    3. HLR: Razão Hapax Legomana
    4. SAL: Tamanho médio de sentença
    5. SAC: Complexidade de sentença
    6. PAL: Tamanho médio de frase

    Args:
        texto (str): Texto a ser analisado.

    Returns:
        List[float]: Vetor com os 6 traços linguísticos calculados.
    """
    sentencas = separa_sentencas(texto)
    frases = []
    for s in sentencas:
        frases.extend(separa_frases(s))
        
    palavras = extrai_palavras(texto)
    total_palavras = len(palavras)

    # Tratamento de borda para textos vazios
    if total_palavras == 0:
        return [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]

    # 1. Tamanho médio de palavra (soma dos tamanhos das palavras / total de palavras)
    wal = sum(len(p) for p in palavras) / total_palavras

    # 2. Relação Type-Token (palavras diferentes / total de palavras)
    ttr = n_palavras_diferentes(palavras) / total_palavras

    # 3. Razão Hapax Legomana (palavras únicas / total de palavras)
    hlr = n_palavras_unicas(palavras) / total_palavras

    # 4. Tamanho médio de sentença (soma do tamanho das sentenças / total de sentenças)
    sal = sum(len(s) for s in sentencas) / len(sentencas) if sentencas else 0.0

    # 5. Complexidade de sentença (total de frases / total de sentenças)
    sac = len(frases) / len(sentencas) if sentencas else 0.0

    # 6. Tamanho médio de frase (soma do tamanho das frases / total de frases)
    pal = sum(len(f) for f in frases) / len(frases) if frases else 0.0

    return [wal, ttr, hlr, sal, sac, pal]


def compara_assinaturas(as_a: List[float], as_b: List[float]) -> float:
    """
    Calcula o grau de similaridade entre duas assinaturas estatísticas usando 
    o somatório dos desvios absolutos médios entre cada um dos traços.

    Args:
        as_a (List[float]): Primeira assinatura (6 valores).
        as_b (List[float]): Segunda assinatura (6 valores).

    Returns:
        float: Grau de similaridade. Quanto MENOR o valor, MAIS similares são os textos.
    """
    diferenca_somada = sum(abs(as_a[i] - as_b[i]) for i in range(6))
    return diferenca_somada / 6.0


def avalia_textos(textos: List[str], ass_cp: List[float]) -> int:
    """
    Compara múltiplos textos contra uma assinatura de referência e identifica
    qual deles possui o menor grau de similaridade (maior probabilidade de autoria).

    Args:
        textos (List[str]): Lista de textos a serem testados.
        ass_cp (List[float]): Assinatura estatística de referência.

    Returns:
        int: O número identificador do texto mais similar (índice baseado em 1).
    """
    menor_diferenca = float('inf')
    texto_suspeito = 1

    for i, texto in enumerate(textos):
        ass_texto = calcula_assinatura(texto)
        grau_similaridade = compara_assinaturas(ass_texto, ass_cp)

        # Atualiza se encontrar um texto com menor distância estatística
        if grau_similaridade < menor_diferenca:
            menor_diferenca = grau_similaridade
            texto_suspeito = i + 1

    return texto_suspeito


def main() -> None:
    """
    Ponto de entrada do programa (Interactive CLI).
    Gerencia a leitura da assinatura, a coleta dos textos e a exibição do resultado.
    """
    assinatura_referencia = le_assinatura()
    textos = le_textos()

    if not textos:
        print("\n[!] Nenhum texto foi inserido para análise.")
        return

    resultado = avalia_textos(textos, assinatura_referencia)
    print("\n=======================================================")
    print(f"🔍 O texto {resultado} é o que mais se assemelha à assinatura fornecida.")
    print("=======================================================")


if __name__ == "__main__":
    main()