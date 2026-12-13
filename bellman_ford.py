import time

INF = float("inf")


def bellman_ford(grafo, s):
    """Algoritmo 2 do PDF. 'grafo' é uma ListaAdjacencias do Colab,
    's' é o índice do vértice de origem."""
    n = grafo.ordem()

    # Linhas 1-3: todo mundo começa com custo infinito e sem "pai"
    dist = [INF] * n
    prev = [None] * n

    # Linhas 4-5: a origem custa 0
    dist[s] = 0
    prev[s] = s

    # Linha 6: no máximo |V| - 1 rodadas
    for k in range(1, n):
        atualizou = False

        # Linhas 8-9: para cada vértice u e cada vizinho v dele
        for u in range(n):
            for (v, w) in grafo.vizinhos(u):
                # Linhas 10-13: passar por u até v sai mais barato?
                if dist[v] > dist[u] + w:
                    dist[v] = dist[u] + w
                    prev[v] = u
                    atualizou = True

        # Linhas 14-15: rodada sem mudança = terminou
        if not atualizou:
            break

    return dist, prev


def medir_bellman_ford(grafo, s, repeticoes=10):
    """Roda 'repeticoes' vezes e devolve (dist, prev, tempo médio em s)."""
    total = 0.0
    for _ in range(repeticoes):
        ini = time.perf_counter()
        dist, prev = bellman_ford(grafo, s)
        total += time.perf_counter() - ini
    return dist, prev, total / repeticoes
