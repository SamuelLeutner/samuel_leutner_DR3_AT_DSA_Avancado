"""
Questão 5 — Roteamento de entregas no Rio de Janeiro.
Grafo direcionado ponderado, Dijkstra manual, heurística gulosa com heap
manual para sequenciar entregas respeitando janelas de horário.
"""

import math

# ----------------------------- 1. Modelagem do grafo -----------------------------

GRAFO = {
    "Centro": [("Botafogo", 18), ("Tijuca", 16), ("Madureira", 34)],
    "Barra": [("Jacarepagua", 16), ("Ipanema", 32), ("Centro", 40)],
    "Botafogo": [("Copacabana", 10), ("Ipanema", 14), ("Centro", 20)],
    "Copacabana": [("Ipanema", 9), ("Botafogo", 12), ("Centro", 28)],
    "Ipanema": [("Copacabana", 10), ("Botafogo", 16), ("Barra", 30)],
    "Tijuca": [("Centro", 18), ("Madureira", 26), ("Botafogo", 22)],
    "Madureira": [("Tijuca", 30), ("Centro", 35), ("Jacarepagua", 28)],
    "Jacarepagua": [("Barra", 18), ("Madureira", 26)],
}

HUB_A = "Centro"
HUB_B = "Barra"
HUBS = [HUB_A, HUB_B]

# (bairro, janela_inicio, janela_fim, prioridade)
ENTREGAS = [
    ("Copacabana", 10, 45, 4),
    ("Ipanema", 25, 75, 5),
    ("Tijuca", 15, 60, 3),
    ("Madureira", 60, 130, 3),
    ("Jacarepagua", 80, 150, 2),
    ("Botafogo", 20, 70, 2),
]


# ----------------------------- 1.b Validação de adjacência -----------------------------


def listar_vizinhos(grafo, no):
    return grafo.get(no, [])


# ----------------------------- Heap binária manual -----------------------------


class MinHeap:
    __slots__ = ("_data",)

    def __init__(self):
        self._data = []

    def __len__(self):
        return len(self._data)

    def is_empty(self):
        return not self._data

    def push(self, key, item):
        self._data.append((key, item))
        self._sift_up(len(self._data) - 1)

    def pop(self):
        top = self._data[0]
        last = self._data.pop()
        if self._data:
            self._data[0] = last
            self._sift_down(0)
        return top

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
            left, right = 2 * i + 1, 2 * i + 2
            smallest = i
            if left < n and data[left][0] < data[smallest][0]:
                smallest = left
            if right < n and data[right][0] < data[smallest][0]:
                smallest = right
            if smallest == i:
                break
            data[i], data[smallest] = data[smallest], data[i]
            i = smallest


# ----------------------------- 2. Dijkstra manual -----------------------------


def dijkstra(grafo, origem):
    """Retorna (dist, prev) a partir de 'origem'. Usa heap manual."""
    dist = {no: math.inf for no in grafo}
    dist[origem] = 0
    prev = {no: None for no in grafo}
    visitado = set()

    heap = MinHeap()
    heap.push(0, origem)

    while not heap.is_empty():
        custo_atual, no_atual = heap.pop()
        if no_atual in visitado:
            continue
        visitado.add(no_atual)

        for vizinho, peso in grafo.get(no_atual, []):
            novo_custo = custo_atual + peso
            if novo_custo < dist.get(vizinho, math.inf):
                dist[vizinho] = novo_custo
                prev[vizinho] = no_atual
                heap.push(novo_custo, vizinho)

    return dist, prev


def reconstruir_caminho(prev, origem, destino):
    if destino not in prev:
        return None
    caminho = []
    atual = destino
    while atual is not None:
        caminho.append(atual)
        if atual == origem:
            break
        atual = prev.get(atual)
    caminho.reverse()
    if not caminho or caminho[0] != origem:
        return None
    return caminho


# Pontos relevantes: hub inicial + bairros de entrega + ambos hubs.
# Abordagem escolhida: múltiplas execuções de Dijkstra, uma por ponto
# relevante (em vez de Floyd-Warshall). Justificativa: temos apenas 8
# vértices e ~8 pontos relevantes; Dijkstra a partir de cada ponto relevante
# custa O(P * (V + E) log V) ≈ trivial aqui, e evita pagar O(V^3) do
# Floyd-Warshall computando distâncias entre TODOS os pares quando só
# precisamos das distâncias a partir de um pequeno subconjunto de origens.
def construir_tabela_custos(grafo, pontos_relevantes):
    tabela = {}
    caminhos = {}
    for origem in pontos_relevantes:
        dist, prev = dijkstra(grafo, origem)
        tabela[origem] = dist
        caminhos[origem] = prev
    return tabela, caminhos


def travel_cost(tabela_custos, caminhos, u, v):
    """Retorna (custo, caminho). custo = inf se não houver caminho."""
    if u not in tabela_custos:
        return math.inf, None
    custo = tabela_custos[u].get(v, math.inf)
    if custo == math.inf:
        return math.inf, None
    caminho = reconstruir_caminho(caminhos[u], u, v)
    return custo, caminho


# ----------------------------- 3. Heurística gulosa com heap -----------------------------

PESO_PRIORIDADE = 8  # quanto maior, mais a prioridade pesa na pontuação
PESO_DISTANCIA = 1  # penaliza custo incremental
PESO_RISCO_ATRASO = 5  # penaliza risco de estourar a janela


def calcular_score(prioridade, custo_chegada, t_atual, janela_fim):
    """
    score = (prioridade * PESO_PRIORIDADE)
            - (custo_chegada * PESO_DISTANCIA)
            - (penalidade_risco * PESO_RISCO_ATRASO)

    penalidade_risco = max(0, (t_atual + custo_chegada) - janela_fim)
    Quanto MAIOR o score, melhor a entrega (mais prioritária).
    Como a heap manual é min-heap, usamos chave = -score para que o maior
    score saia primeiro.

    Desempate determinístico (tupla ordenável), do mais para o menos
    importante:
      1) -score (maior score primeiro)
      2) custo_chegada (menor custo primeiro)
      3) nome do bairro (ordem alfabética, para ser 100% determinístico)
    """
    chegada_estim = t_atual + custo_chegada
    risco = max(0, chegada_estim - janela_fim)
    score = (
        (prioridade * PESO_PRIORIDADE)
        - (custo_chegada * PESO_DISTANCIA)
        - (risco * PESO_RISCO_ATRASO)
    )
    return score


def rotear_entregas(grafo, hub_inicial, entregas, tabela_custos, caminhos):
    t = 0
    local_atual = hub_inicial
    pendentes = {
        bairro: (inicio, fim, prioridade)
        for bairro, inicio, fim, prioridade in entregas
    }
    rota = [hub_inicial]
    log = []
    fora_da_janela = []

    while pendentes:
        heap = MinHeap()
        for bairro, (inicio, fim, prioridade) in pendentes.items():
            custo, _ = travel_cost(tabela_custos, caminhos, local_atual, bairro)
            if custo == math.inf:
                continue  # sem caminho possível a partir daqui, pula nessa rodada
            score = calcular_score(prioridade, custo, t, fim)
            chave = (-score, custo, bairro)  # desempate determinístico
            heap.push(chave, bairro)

        if heap.is_empty():
            # nenhuma entrega pendente é alcançável a partir do ponto atual
            raise RuntimeError(
                f"entregas inalcançáveis a partir de {local_atual}: {list(pendentes)}"
            )

        _, bairro_escolhido = heap.pop()
        inicio, fim, prioridade = pendentes.pop(bairro_escolhido)
        custo, caminho = travel_cost(
            tabela_custos, caminhos, local_atual, bairro_escolhido
        )

        t_antes = t
        t_chegada = t + custo
        espera = 0
        if t_chegada < inicio:
            espera = inicio - t_chegada
            t_chegada = inicio

        dentro_da_janela = t_chegada <= fim
        status = "DENTRO" if dentro_da_janela else "FORA"
        if not dentro_da_janela:
            fora_da_janela.append((bairro_escolhido, t_chegada, t_chegada - fim))

        log.append(
            {
                "entrega": bairro_escolhido,
                "t_antes": t_antes,
                "custo": custo,
                "espera": espera,
                "t_depois": t_chegada,
                "status": status,
            }
        )

        rota.append(bairro_escolhido)
        t = t_chegada
        local_atual = bairro_escolhido

    # volta para o hub mais próximo
    custo_a, _ = travel_cost(tabela_custos, caminhos, local_atual, HUB_A)
    custo_b, _ = travel_cost(tabela_custos, caminhos, local_atual, HUB_B)
    hub_final, custo_volta = (
        (HUB_A, custo_a) if custo_a <= custo_b else (HUB_B, custo_b)
    )
    if custo_volta == math.inf:
        raise RuntimeError(f"impossível retornar a um hub a partir de {local_atual}")

    rota.append(hub_final)
    t += custo_volta

    return {
        "rota": rota,
        "tempo_total": t,
        "fora_da_janela": fora_da_janela,
        "log": log,
        "hub_final": hub_final,
    }


def escolher_hub_inicial(grafo, entregas):
    """
    Justificativa objetiva: soma do custo de Dijkstra a partir de cada hub
    até todos os bairros de entrega. O hub com menor soma total de
    deslocamento até as entregas é escolhido como ponto de partida.
    """
    bairros_entrega = [b for b, _, _, _ in entregas]
    custos = {}
    for hub in HUBS:
        dist, _ = dijkstra(grafo, hub)
        soma = sum(dist.get(b, math.inf) for b in bairros_entrega)
        custos[hub] = soma
    melhor_hub = min(custos, key=custos.get)
    return melhor_hub, custos


# ----------------------------- Execução / Evidências -----------------------------


def main():
    print("=== 1.b Validação de adjacência ===")
    print("Vizinhos de Centro:", listar_vizinhos(GRAFO, "Centro"))
    print("Vizinhos de Madureira:", listar_vizinhos(GRAFO, "Madureira"))
    print()

    print("=== 1.c Escolha do hub inicial ===")
    hub_inicial, custos_hub = escolher_hub_inicial(GRAFO, ENTREGAS)
    for hub, custo in custos_hub.items():
        print(f"  Soma de distâncias a partir de {hub}: {custo}")
    print(
        f"Hub escolhido: {hub_inicial} "
        f"(menor soma de deslocamento até os bairros de entrega)\n"
    )

    print("=== 2. Tabela de custos (Dijkstra múltiplo) ===")
    pontos_relevantes = list({hub_inicial, HUB_A, HUB_B, *[b for b, *_ in ENTREGAS]})
    tabela_custos, caminhos = construir_tabela_custos(GRAFO, pontos_relevantes)
    custo_teste, caminho_teste = travel_cost(
        tabela_custos, caminhos, HUB_A, "Madureira"
    )
    print(f"travel_cost(Centro, Madureira) = {custo_teste}, caminho = {caminho_teste}")
    # teste de robustez: nó inexistente / sem caminho
    custo_invalido, caminho_invalido = travel_cost(
        tabela_custos, caminhos, HUB_A, "Niteroi"
    )
    print(
        f"travel_cost(Centro, Niteroi) [inexistente] = {custo_invalido}, caminho = {caminho_invalido}"
    )
    assert custo_invalido == math.inf and caminho_invalido is None
    print("OK: travel_cost não quebra para destino inexistente.\n")

    print("=== 3. Heurística gulosa (log de execução) ===")
    resultado = rotear_entregas(GRAFO, hub_inicial, ENTREGAS, tabela_custos, caminhos)
    for linha in resultado["log"]:
        print(
            f"  [{linha['entrega']:12s}] t_antes={linha['t_antes']:3d} "
            f"custo={linha['custo']:3d} espera={linha['espera']:3d} "
            f"t_depois={linha['t_depois']:3d} status={linha['status']}"
        )

    print()
    print("Rota completa:", " -> ".join(resultado["rota"]))
    print("Tempo total (min desde 09:00):", resultado["tempo_total"])
    print("Hub de retorno:", resultado["hub_final"])
    if resultado["fora_da_janela"]:
        print("Entregas fora da janela:")
        for bairro, chegada, atraso in resultado["fora_da_janela"]:
            print(f"  {bairro}: chegou em t={chegada}, atraso de {atraso} min")
    else:
        print("Todas as entregas dentro da janela.")

    assert len(resultado["log"]) == len(ENTREGAS)
    print("\nOK: todas as 6 entregas foram processadas.")


if __name__ == "__main__":
    main()
