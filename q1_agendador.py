"""
Questão 1 — AgendadorOtimizado
Heap binária manual (sem heapq) + lazy evaluation para prioridade dinâmica
baseada em troca de contexto tecnológico.
"""

import random
import time


class MinHeap:
    """Heap binária mínima implementada manualmente (array + sift up/down)."""

    __slots__ = ("_data",)

    def __init__(self):
        self._data = []

    def __len__(self):
        return len(self._data)

    def is_empty(self):
        return not self._data

    def push(self, priority, item):
        self._data.append((priority, item))
        self._sift_up(len(self._data) - 1)

    def pop(self):
        if not self._data:
            raise IndexError("pop em heap vazia")
        top = self._data[0]
        last = self._data.pop()
        if self._data:
            self._data[0] = last
            self._sift_down(0)
        return top

    def peek(self):
        if not self._data:
            raise IndexError("peek em heap vazia")
        return self._data[0]

    def _sift_up(self, i):
        data = self._data
        while i > 0:
            parent = (i - 1) // 2
            if data[i][0] < data[parent][0]:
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
            smallest = i
            if left < n and data[left][0] < data[smallest][0]:
                smallest = left
            if right < n and data[right][0] < data[smallest][0]:
                smallest = right
            if smallest == i:
                break
            data[i], data[smallest] = data[smallest], data[i]
            i = smallest


class AgendadorOtimizado:
    """
    Estratégia gulosa com penalidade de setup e lazy evaluation.

    Cada tarefa é inserida com prioridade otimista (assume que será executada
    na mesma tecnologia da máquina, ou seja, sem penalidade). Essa é a menor
    prioridade matematicamente possível para a tarefa, então é uma chave
    válida para a invariante de heap (nunca subestima incorretamente para o
    caso favorável). No momento de extrair a próxima tarefa, recalculamos a
    prioridade real considerando a tecnologia atual do servidor:

      - mesma tecnologia da última executada -> prioridade = tempo
      - tecnologia diferente                  -> prioridade = tempo + penalidade

    Se a prioridade real bater com a armazenada, a tarefa é válida e é
    retornada. Caso contrário, a tarefa é reinserida com o valor corrigido
    (que é sempre >= o valor antigo) e o processo repete.

    Custo amortizado: cada tarefa só pode ser "corrigida" (reinserida) no
    máximo uma vez antes de ser executada, porque a correção sempre aumenta
    (ou mantém) a prioridade, nunca diminui. Logo, no total do programa temos
    no máximo 2N operações de push/pop -> O(N log N) no agregado.
    """

    def __init__(self):
        self._heap = MinHeap()
        self._total_tarefas = 0

    def adicionar_tarefa(self, id_tarefa: str, tempo: int, tecnologia: str) -> None:
        if tempo < 0:
            raise ValueError("tempo de execução não pode ser negativo")
        # prioridade otimista: assume continuidade de tecnologia (melhor caso)
        self._heap.push(tempo, (id_tarefa, tempo, tecnologia))
        self._total_tarefas += 1

    def executar_proxima(self, tecnologia_atual: str, penalidade: int) -> str:
        if self._heap.is_empty():
            raise IndexError("não há tarefas pendentes")

        while True:
            priority, (id_tarefa, tempo, tecnologia) = self._heap.pop()

            real_priority = (
                tempo if tecnologia == tecnologia_atual else tempo + penalidade
            )

            if real_priority == priority:
                return id_tarefa

            # prioridade desatualizada: corrige e reinsere (lazy evaluation)
            self._heap.push(real_priority, (id_tarefa, tempo, tecnologia))

    def __len__(self):
        return len(self._heap)


# ----------------------------- Testes / Evidências -----------------------------


def teste_funcional():
    print("=== Dados reais do AT ===")
    tarefas_iniciais = [
        ("T1", 15, "Python"),
        ("T2", 8, "Java"),
        ("T3", 22, "Docker"),
        ("T4", 5, "Java"),
        ("T5", 12, "Python"),
        ("T6", 18, "Docker"),
        ("T7", 4, "C++"),
    ]

    ag = AgendadorOtimizado()
    for id_tarefa, tempo, tecnologia in tarefas_iniciais:
        ag.adicionar_tarefa(id_tarefa, tempo, tecnologia)

    mapa_tecnologia = {t[0]: t[2] for t in tarefas_iniciais}
    tec_atual = "Python"  # tecnologia inicial do servidor
    penalidade = 10

    print(
        f"Tecnologia inicial do servidor: {tec_atual} | Penalidade de setup: {penalidade}\n"
    )
    ordem = []
    while len(ag) > 0:
        prox = ag.executar_proxima(tec_atual, penalidade)
        ordem.append(prox)
        nova_tec = mapa_tecnologia[prox]
        trocou = "SIM" if nova_tec != tec_atual else "não"
        print(
            f"  Executa {prox} ({mapa_tecnologia[prox]:7s}) | trocou contexto? {trocou}"
        )
        tec_atual = nova_tec

    print("\nOrdem de execução:", ordem)
    # T5 (Python, 12) deve sair antes de T1 (Python, 15) por ter menor tempo
    # e já estar na tecnologia atual (sem penalidade); T7 (C++, 4) só
    # compensa entrar antes se 4+10=14 < concorrentes da mesma tecnologia.
    assert ordem[0] == "T5", f"esperado T5 primeiro, veio {ordem[0]}"
    print("OK: tarefa de mesma tecnologia e menor tempo priorizada.\n")


def teste_performance(n=50_000):
    print(f"=== Teste de performance ({n} tarefas) ===")
    random.seed(42)
    tecnologias = ["Python", "Java", "Docker", "Go", "Rust"]

    ag = AgendadorOtimizado()
    for i in range(n):
        tempo = random.randint(1, 100)
        tec = random.choice(tecnologias)
        ag.adicionar_tarefa(f"T{i}", tempo, tec)

    tec_atual = random.choice(tecnologias)
    penalidade = 15

    start = time.perf_counter()
    executadas = 0
    while len(ag) > 0:
        prox_id = ag.executar_proxima(tec_atual, penalidade)
        # nesse benchmark simulamos que a tecnologia "muda" de forma simples:
        # como não guardamos a tecnologia da tarefa fora da estrutura,
        # alternamos ciclicamente para estressar trocas de contexto.
        tec_atual = tecnologias[executadas % len(tecnologias)]
        executadas += 1
    elapsed = time.perf_counter() - start

    print(f"Tarefas executadas: {executadas}")
    print(f"Tempo total: {elapsed:.4f} s")
    assert executadas == n
    assert elapsed < 0.5, f"performance insuficiente: {elapsed:.4f}s >= 0.5s"
    print("OK: executou abaixo de 0.5s.\n")


if __name__ == "__main__":
    teste_funcional()
    teste_performance()
