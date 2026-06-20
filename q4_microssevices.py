"""
Questão 4 — Grafo de dependências entre microsserviços.

Dados reais do AT: grafo de dependência de microsserviços.
"""

from collections import deque

GRAFO = {
    "Auth": ["Gateway", "Billing"],
    "Gateway": ["Frontend", "MobileApp"],
    "Billing": ["Notification", "Analytics"],
    "Frontend": ["CacheUI"],
    "MobileApp": ["CacheUI", "Logger"],
    "Notification": ["Logger"],
    "Analytics": [],
    "CacheUI": [],
    "Logger": [],
}


def mapear_raio_falha_bfs(grafo: dict, no_inicial: str) -> list:
    """
    BFS clássica: retorna a ordem de visitação por distância crescente
    (raio de propagação da falha) a partir do nó inicial.
    """
    if no_inicial not in grafo:
        raise ValueError(f"nó inicial '{no_inicial}' não existe no grafo")

    visitados = {no_inicial}
    fila = deque([no_inicial])
    ordem = []

    while fila:
        atual = fila.popleft()
        ordem.append(atual)
        for vizinho in grafo.get(atual, []):
            if vizinho not in visitados:
                visitados.add(vizinho)
                fila.append(vizinho)

    return ordem


def encontrar_cadeia_profunda_dfs(grafo: dict, no_inicial: str) -> list:
    """
    DFS que segue sempre o PRIMEIRO vizinho não visitado, retornando o
    caminho linear contínuo (sem ramificações) até o primeiro backtrack —
    ou seja, até atingir um nó sem vizinhos não visitados.
    """
    if no_inicial not in grafo:
        raise ValueError(f"nó inicial '{no_inicial}' não existe no grafo")

    caminho = [no_inicial]
    visitados = {no_inicial}
    atual = no_inicial

    while True:
        proximo = None
        for vizinho in grafo.get(atual, []):
            if vizinho not in visitados:
                proximo = vizinho
                break
        if proximo is None:
            break  # primeiro backtrack: nenhum vizinho novo
        caminho.append(proximo)
        visitados.add(proximo)
        atual = proximo

    return caminho


def mapear_raio_falha_bfs_com_distancias(grafo: dict, no_inicial: str) -> dict:
    """Versão auxiliar que também retorna a distância (raio) de cada nó."""
    distancias = {no_inicial: 0}
    fila = deque([no_inicial])
    while fila:
        atual = fila.popleft()
        for vizinho in grafo.get(atual, []):
            if vizinho not in distancias:
                distancias[vizinho] = distancias[atual] + 1
                fila.append(vizinho)
    return distancias


# ----------------------------- Testes / Evidências -----------------------------


def main():
    print("=== BFS: raio de propagação de falha a partir de 'Auth' ===")
    ordem_bfs = mapear_raio_falha_bfs(GRAFO, "Auth")
    print("Ordem de visitação:", ordem_bfs)

    distancias = mapear_raio_falha_bfs_com_distancias(GRAFO, "Auth")
    print("Distâncias por nó:", distancias)
    assert distancias["Auth"] == 0
    assert distancias["Gateway"] == 1
    assert distancias["Billing"] == 1
    assert distancias["Frontend"] == 2
    assert distancias["MobileApp"] == 2
    assert distancias["Notification"] == 2
    assert distancias["Analytics"] == 2
    assert distancias["CacheUI"] == 3
    assert distancias["Logger"] == 3
    print("OK: distâncias batem com a estrutura esperada.\n")

    print("=== DFS: cadeia crítica mais profunda a partir de 'Auth' ===")
    caminho_dfs = encontrar_cadeia_profunda_dfs(GRAFO, "Auth")
    print("Caminho:", " -> ".join(caminho_dfs))
    # Auth -> Gateway (1º vizinho) -> Frontend (1º vizinho) -> CacheUI (1º vizinho, sem saída)
    assert caminho_dfs == ["Auth", "Gateway", "Frontend", "CacheUI"]
    print("OK: segue sempre o primeiro vizinho não visitado até backtrack.\n")


if __name__ == "__main__":
    main()
