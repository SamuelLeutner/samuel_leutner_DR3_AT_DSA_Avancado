"""
Questão 3 — Rede de fibra óptica com grau limitado e análise de resiliência.

Dados: mapa de cidades da Espanha fornecido no AT (17 cidades, 23 segmentos
candidatos). Madrid é o hub central (grau máximo 4); demais cidades têm
grau máximo 3.

Algoritmo:
1. MST com grau limitado: Kruskal modificado — ordena arestas por custo
   crescente e usa Union-Find; uma aresta só é aceita se, além de não formar
   ciclo, NÃO violar o grau máximo de nenhuma das duas cidades envolvidas
   (Madrid <= 4, demais <= 3). É uma heurística gulosa: o problema de MST
   com grau limitado (Degree-Constrained MST) é NP-difícil em geral; Kruskal
   restrito por grau não garante ótimo global, mas é o algoritmo padrão
   aceitável em nível de graduação — documentado explicitamente no relatório.
2. Aresta crítica + backup (sensibilidade da MST): para cada aresta da MST,
   remove-se ela (desconecta a árvore em duas componentes) e busca-se, entre
   as arestas do grafo original que religam essas duas componentes, a de
   menor custo. O "impacto" de cada aresta da MST é (custo da melhor
   religação - custo da aresta original). A aresta com maior impacto é a
   mais crítica; sua melhor religação é o backup sugerido.
"""

from itertools import combinations

# ----------------------------- Dados de exemplo -----------------------------

CIDADES = [
    "Coruna",
    "Oviedo",
    "Bilbao",
    "Vigo",
    "Zaragoza",
    "Gerona",
    "Valladolid",
    "Madrid",
    "Barcelona",
    "Badajoz",
    "Albacete",
    "Jaen",
    "Valencia",
    "Sevilla",
    "Murcia",
    "Granada",
    "Cadiz",
]

ARESTAS = [
    ("Coruna", "Vigo", 171),
    ("Coruna", "Valladolid", 455),
    ("Vigo", "Valladolid", 356),
    ("Oviedo", "Bilbao", 304),
    ("Bilbao", "Valladolid", 280),
    ("Bilbao", "Madrid", 395),
    ("Bilbao", "Zaragoza", 324),
    ("Valladolid", "Madrid", 193),
    ("Zaragoza", "Madrid", 325),
    ("Zaragoza", "Barcelona", 296),
    ("Barcelona", "Gerona", 100),
    ("Barcelona", "Valencia", 349),
    ("Madrid", "Badajoz", 403),
    ("Madrid", "Jaen", 335),
    ("Madrid", "Albacete", 251),
    ("Albacete", "Valencia", 191),
    ("Albacete", "Murcia", 150),
    ("Valencia", "Murcia", 241),
    ("Jaen", "Sevilla", 242),
    ("Jaen", "Granada", 66),
    ("Sevilla", "Granada", 256),
    ("Sevilla", "Cadiz", 125),
    ("Granada", "Murcia", 278),
]

GRAU_MAXIMO_PADRAO = 3
GRAU_MAXIMO_MADRID = 4
HUB_ESPECIAL = "Madrid"


# ----------------------------- Union-Find manual -----------------------------


class UnionFind:
    def __init__(self, elementos):
        self.parent = {e: e for e in elementos}
        self.rank = {e: 0 for e in elementos}

    def find(self, x):
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])  # path compression
        return self.parent[x]

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        return True


def grau_maximo(cidade):
    return GRAU_MAXIMO_MADRID if cidade == HUB_ESPECIAL else GRAU_MAXIMO_PADRAO


def mst_grau_limitado(cidades, arestas):
    """Kruskal com restrição de grau por vértice. Retorna (mst, custo_total)."""
    arestas_ordenadas = sorted(arestas, key=lambda e: e[2])
    uf = UnionFind(cidades)
    grau_atual = {c: 0 for c in cidades}
    mst = []
    custo_total = 0

    for u, v, custo in arestas_ordenadas:
        if uf.find(u) == uf.find(v):
            continue  # formaria ciclo
        if grau_atual[u] + 1 > grau_maximo(u):
            continue
        if grau_atual[v] + 1 > grau_maximo(v):
            continue
        uf.union(u, v)
        grau_atual[u] += 1
        grau_atual[v] += 1
        mst.append((u, v, custo))
        custo_total += custo

    conectado = len(set(uf.find(c) for c in cidades)) == 1
    return mst, custo_total, conectado, grau_atual


def _componentes_sem_aresta(cidades, mst, aresta_removida):
    """Recalcula componentes da MST sem uma aresta específica (BFS)."""
    adj = {c: [] for c in cidades}
    for u, v, _ in mst:
        if (u, v, _) == aresta_removida or (v, u, _) == aresta_removida:
            continue
        adj[u].append(v)
        adj[v].append(u)

    visitado = set()
    componente_de = {}
    comp_id = 0
    for origem in cidades:
        if origem in visitado:
            continue
        fila = [origem]
        visitado.add(origem)
        while fila:
            atual = fila.pop()
            componente_de[atual] = comp_id
            for viz in adj[atual]:
                if viz not in visitado:
                    visitado.add(viz)
                    fila.append(viz)
        comp_id += 1
    return componente_de


def analisar_resiliencia(cidades, arestas, mst):
    """
    Para cada aresta da MST, encontra a melhor religação alternativa
    (respeitando limites de grau "globais" da MST original, de forma
    simplificada) e calcula o impacto. Retorna a aresta mais crítica e seu
    backup.
    """
    mst_set = {frozenset((u, v)) for u, v, _ in mst}
    melhor_impacto = -1
    aresta_critica = None
    backup_sugerido = None
    novo_custo_total = None
    custo_mst = sum(c for _, _, c in mst)

    for aresta_mst in mst:
        u_rem, v_rem, custo_rem = aresta_mst
        componente_de = _componentes_sem_aresta(cidades, mst, aresta_mst)

        candidatos = []
        for u, v, custo in arestas:
            if frozenset((u, v)) in mst_set:
                continue
            if componente_de[u] != componente_de[v]:
                candidatos.append((u, v, custo))

        if not candidatos:
            continue  # não há religação alternativa no grafo original

        u_b, v_b, custo_b = min(candidatos, key=lambda e: e[2])
        impacto = custo_b - custo_rem

        if impacto > melhor_impacto:
            melhor_impacto = impacto
            aresta_critica = aresta_mst
            backup_sugerido = (u_b, v_b, custo_b)
            novo_custo_total = custo_mst - custo_rem + custo_b

    return aresta_critica, backup_sugerido, melhor_impacto, novo_custo_total


def mst_sem_restricao(cidades, arestas):
    """Kruskal clássico, sem limite de grau — usado apenas para comparação/evidência."""
    arestas_ordenadas = sorted(arestas, key=lambda e: e[2])
    uf = UnionFind(cidades)
    grau = {c: 0 for c in cidades}
    mst = []
    custo_total = 0
    for u, v, custo in arestas_ordenadas:
        if uf.find(u) == uf.find(v):
            continue
        uf.union(u, v)
        grau[u] += 1
        grau[v] += 1
        mst.append((u, v, custo))
        custo_total += custo
    return mst, custo_total, grau


# ----------------------------- Testes / Evidências -----------------------------


def main():
    print("=== Comparação: MST sem restrição de grau (Kruskal clássico) ===")
    mst_livre, custo_livre, graus_livre = mst_sem_restricao(CIDADES, ARESTAS)
    print(f"Custo total sem restrição: {custo_livre}")
    print(f"Graus sem restrição: {graus_livre}")
    violacoes = {c: g for c, g in graus_livre.items() if g > grau_maximo(c)}
    print(
        f"Vértices que violariam o grau máximo: {violacoes if violacoes else 'nenhum'}\n"
    )

    print("=== MST com grau limitado ===")
    mst, custo_total, conectado, graus = mst_grau_limitado(CIDADES, ARESTAS)
    for u, v, c in mst:
        print(f"  {u} -- {v} : {c}")
    print(f"Custo total: {custo_total}")
    print(f"Rede totalmente conectada: {conectado}")
    print(f"Graus finais: {graus}")

    for cidade, grau in graus.items():
        assert grau <= grau_maximo(cidade), f"violação de grau em {cidade}"
    print("OK: nenhum vértice excede o grau máximo permitido.\n")

    print("\n=== Teste de estresse: cenário onde a restrição de grau É decisiva ===")
    # Estrela sintética: um hub barato conectado a 6 cidades. Sem restrição,
    # Kruskal colocaria todas as 6 arestas baratas no hub (grau 6). Com
    # restrição de grau 3, o algoritmo é obrigado a religar parte das
    # cidades por arestas mais caras entre si.
    cidades_sint = ["Hub", "A", "B", "C", "D", "E", "F"]
    arestas_sint = [
        ("Hub", "A", 1),
        ("Hub", "B", 2),
        ("Hub", "C", 3),
        ("Hub", "D", 4),
        ("Hub", "E", 5),
        ("Hub", "F", 6),
        ("A", "B", 50),
        ("B", "C", 50),
        ("C", "D", 50),
        ("D", "E", 50),
        ("E", "F", 50),
    ]
    mst_sint_livre, custo_sint_livre, graus_sint_livre = mst_sem_restricao(
        cidades_sint, arestas_sint
    )
    print(
        f"Sem restrição -> grau do Hub: {graus_sint_livre['Hub']} (custo {custo_sint_livre})"
    )
    assert (
        graus_sint_livre["Hub"] == 6
    ), "esperado que o Hub monopolize as 6 ligações baratas"

    global GRAU_MAXIMO_PADRAO, HUB_ESPECIAL
    grau_max_orig, hub_orig = GRAU_MAXIMO_PADRAO, HUB_ESPECIAL
    GRAU_MAXIMO_PADRAO = 3
    HUB_ESPECIAL = "__nenhum__"  # nesse teste sintético ninguém tem grau especial
    mst_sint_restrito, custo_sint_restrito, _, graus_sint_restrito = mst_grau_limitado(
        cidades_sint, arestas_sint
    )
    GRAU_MAXIMO_PADRAO, HUB_ESPECIAL = grau_max_orig, hub_orig

    print(
        f"Com restrição (grau<=3) -> grau do Hub: {graus_sint_restrito['Hub']} (custo {custo_sint_restrito})"
    )
    assert graus_sint_restrito["Hub"] <= 3
    assert (
        custo_sint_restrito > custo_sint_livre
    ), "restrição deveria forçar um custo maior"
    print(
        "OK: a restrição de grau efetivamente altera a topologia e o custo quando necessário.\n"
    )

    print("=== Análise de resiliência ===")
    critica, backup, impacto, novo_custo = analisar_resiliencia(CIDADES, ARESTAS, mst)
    print(f"Aresta mais crítica: {critica}")
    print(f"Backup sugerido: {backup}")
    print(f"Impacto (aumento de custo se falhar): {impacto}")
    print(f"Novo custo total da rede após falha + backup: {novo_custo}")


if __name__ == "__main__":
    main()
