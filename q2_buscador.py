"""
Questão 2 — BuscadorPrefixo
Trie manual + Min-Heap manual de tamanho fixo K para Top-K sugestões.
"""

import time
import random
import string


class MinHeapTopK:
    """
    Min-heap manual limitada a tamanho K, usada para manter as K melhores
    sugestões sem precisar ordenar toda a subárvore do prefixo.

    Ordenação alvo do resultado: peso DESC, depois termo ASC (lexicográfico).
    Para a heap saber qual é o "pior" elemento (o que deve ser descartado
    quando o heap excede K), o pior é: menor peso; em empate, o termo
    lexicograficamente MAIOR (porque entre pesos iguais queremos manter o
    termo menor). Isso é implementado com uma chave de comparação dedicada.
    """

    __slots__ = ("_data", "_k")

    def __init__(self, k):
        self._data = []
        self._k = k

    def __len__(self):
        return len(self._data)

    @staticmethod
    def _pior_que(a, b):
        """True se 'a' é pior (deve sair primeiro) que 'b'."""
        peso_a, termo_a = a
        peso_b, termo_b = b
        if peso_a != peso_b:
            return peso_a < peso_b
        return termo_a > termo_b  # termo maior é "pior" (queremos termos menores)

    def add(self, peso, termo):
        item = (peso, termo)
        if len(self._data) < self._k:
            self._data.append(item)
            self._sift_up(len(self._data) - 1)
        else:
            if self._k == 0:
                return
            pior_atual = self._data[0]
            if self._pior_que(pior_atual, item):
                self._data[0] = item
                self._sift_down(0)

    def extrair_ordenado(self):
        """Retorna lista ordenada por peso DESC, termo ASC."""
        itens = list(self._data)
        itens.sort(key=lambda x: (-x[0], x[1]))
        return [termo for _, termo in itens]

    def _sift_up(self, i):
        # invariante: o pai deve ser >= "pior" que os filhos (raiz = pior elemento)
        data = self._data
        while i > 0:
            parent = (i - 1) // 2
            if self._pior_que(data[i], data[parent]):
                data[i], data[parent] = data[parent], data[i]
                i = parent
            else:
                break

    def _sift_down(self, i):
        data = self._data
        n = len(data)
        while True:
            left = 2 * i + 1
            right = 2 * i + 2
            pior = i
            if left < n and self._pior_que(data[left], data[pior]):
                pior = left
            if right < n and self._pior_que(data[right], data[pior]):
                pior = right
            if pior == i:
                break
            data[i], data[pior] = data[pior], data[i]
            i = pior


class _TrieNode:
    __slots__ = ("filhos", "fim_palavra", "peso")

    def __init__(self):
        self.filhos = {}
        self.fim_palavra = False
        self.peso = None


class BuscadorPrefixo:
    """Trie manual com suporte a Top-K sugestões por prefixo."""

    def __init__(self):
        self._raiz = _TrieNode()

    def inserir_termo(self, termo: str, peso: int) -> None:
        if not termo:
            raise ValueError("termo não pode ser vazio")
        no = self._raiz
        for ch in termo:
            if ch not in no.filhos:
                no.filhos[ch] = _TrieNode()
            no = no.filhos[ch]
        if no.fim_palavra:
            if peso > no.peso:
                no.peso = peso
        else:
            no.fim_palavra = True
            no.peso = peso

    def _localizar_no(self, prefixo: str):
        """O(L) — L = comprimento do prefixo."""
        no = self._raiz
        for ch in prefixo:
            if ch not in no.filhos:
                return None
            no = no.filhos[ch]
        return no

    def sugerir_top_k(self, prefixo: str, k: int) -> list:
        if k <= 0:
            return []
        no_prefixo = self._localizar_no(prefixo)
        if no_prefixo is None:
            return []

        heap = MinHeapTopK(k)
        # DFS iterativo carregando o termo parcial junto com cada nó,
        # alimentando a heap limitada a K elementos (evita ordenar tudo).
        pilha = [(no_prefixo, prefixo)]
        while pilha:
            no, termo_parcial = pilha.pop()
            if no.fim_palavra:
                heap.add(no.peso, termo_parcial)
            for ch, filho in no.filhos.items():
                pilha.append((filho, termo_parcial + ch))

        return heap.extrair_ordenado()


# ----------------------------- Testes / Evidências -----------------------------


def teste_funcional():
    print("=== Dados reais do AT ===")
    bp = BuscadorPrefixo()
    banco_de_palavras = [
        ("teclado", 45),
        ("tecnologia", 90),
        ("tecnico", 75),
        ("tecido", 30),
        ("computacao", 100),
        ("computador", 100),  # empate intencional de peso com 'computacao'
        ("compilador", 85),
        ("complexo", 85),  # empate intencional de peso com 'compilador'
        ("componente", 60),
        ("compartilhar", 95),
        ("comunidade", 70),
        ("comunismo", 10),
        ("copo", 40),
        ("carro", 55),
    ]
    for termo, peso in banco_de_palavras:
        bp.inserir_termo(termo, peso)

    print("\nTop-5 para 'com':")
    top_com = bp.sugerir_top_k("com", 5)
    for t in top_com:
        print(f"  {t}")
    # peso 100: computacao/computador (empate -> ordem alfabética)
    # peso 95: compartilhar
    # peso 85: compilador/complexo (empate -> ordem alfabética)
    assert top_com == [
        "computacao",
        "computador",
        "compartilhar",
        "compilador",
        "complexo",
    ]
    print("OK: ordenação por peso DESC com desempate alfabético em caso de empate.\n")

    print("Top-3 para 'tec':", bp.sugerir_top_k("tec", 3))
    assert bp.sugerir_top_k("tec", 3) == ["tecnologia", "tecnico", "teclado"]

    print("Top-10 para 'xpto' (prefixo inexistente):", bp.sugerir_top_k("xpto", 10))
    assert bp.sugerir_top_k("xpto", 10) == []
    print("OK: prefixo inexistente retorna lista vazia sem quebrar.\n")


def teste_performance():
    print("=== Teste de performance ===")
    random.seed(1)
    bp = BuscadorPrefixo()
    n = 100_000
    prefixos_base = ["produto", "categoria", "marca", "modelo", "item"]

    start = time.perf_counter()
    for i in range(n):
        base = random.choice(prefixos_base)
        sufixo = "".join(random.choices(string.ascii_lowercase, k=6))
        termo = f"{base}{sufixo}"
        peso = random.randint(1, 10_000)
        bp.inserir_termo(termo, peso)
    elapsed_insercao = time.perf_counter() - start
    print(f"Inserção de {n} termos: {elapsed_insercao:.4f}s")

    start = time.perf_counter()
    resultado = bp.sugerir_top_k("produto", 10)
    elapsed_busca = time.perf_counter() - start
    print(
        f"Top-10 para 'produto' em {elapsed_busca:.4f}s -> {len(resultado)} resultados"
    )
    print("Amostra:", resultado[:3])
    print("OK.\n")


if __name__ == "__main__":
    teste_funcional()
    teste_performance()
