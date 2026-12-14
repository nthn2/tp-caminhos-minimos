"""
Trabalho Prático - CSI115 Algoritmos e Estruturas de Dados III (UFOP)

Caminho mínimo em um mapa de terrenos usando Dijkstra e Bellman-Ford.

Uso:
    python main.py <arquivo_do_mapa>

Exemplo:
    python main.py map_10x10.txt

Para cada algoritmo o programa:
  - imprime no terminal o custo do menor caminho e o tempo de execução;
  - grava um arquivo saida_<algoritmo>_<mapa>.txt com o mapa original e o
    caminho marcado com '*' (as células I e F permanecem inalteradas).
"""

import os
import sys
import time


# ---------------------------------------------------------------------------
# Estrutura de dados do Colab da disciplina: lista de adjacências
# ---------------------------------------------------------------------------
class ListaAdjacencias:
    # Inicializa o grafo:
    def __init__(self, numVertices):
        self.numVertices = numVertices
        self.numArestas = 0
        self.lista = [[] for _ in range(numVertices)]

    # Retorna a ordem do grafo:
    def ordem(self):
        return self.numVertices

    # Retorna o tamanho do grafo:
    def tamanho(self):
        return self.numArestas

    # Retorna a densidade do grafo:
    def densidade(self):
        return self.numArestas / (self.numVertices * (self.numVertices - 1))

    # Adiciona uma aresta (v1, v2) no grafo (peso é um parâmetro opcional):
    def addAresta(self, v1, v2, peso=1):
        self.lista[v1].append((v2, peso))
        self.numArestas += 1

    # Retorna True se existe uma aresta (v1, v2) no grafo:
    def possuiAresta(self, v1, v2):
        for (idx, peso) in self.lista[v1]:
            if idx == v2:
                return True
        return False

    # Retorna uma lista de tuplas (vertice, peso) com os vizinhos de v:
    def vizinhos(self, v):
        return self.lista[v]

    # Retorna o grau (saída) de um vértice:
    def grau(self, v):
        return len(self.lista[v])

    # Exibe o grafo no formato de lista de adjacências:
    def printGrafo(self):
        for i in range(self.numVertices):
            print(f"{i}: {self.lista[i]}")


# ---------------------------------------------------------------------------
# Leitura do mapa e construção do grafo
# ---------------------------------------------------------------------------
def construir_grafo(nome_arquivo):
    """Lê o mapa e devolve (mapa, grafo, inicio, fim).

    Cada célula (i, j) vira o vértice i * C + j. Cada célula se liga às
    vizinhas ortogonais que não são obstáculo, e o peso da aresta (u, v) é o
    custo do terreno da célula de destino v (G=1, S=3, W=5, I=F=0).
    """
    with open(nome_arquivo, encoding="utf-8") as f:
        linhas = f.readlines()

    # Guarda cada linha do mapa, ignorando linhas vazias
    mapa = []
    for linha in linhas:
        if linha.strip() != "":
            mapa.append(linha.strip())

    L = len(mapa)      # número de linhas
    C = len(mapa[0])   # número de colunas
    custo = {"W": 5, "S": 3, "G": 1, "F": 0, "I": 0}

    grafo = ListaAdjacencias(L * C)
    inicio = -1
    fim = -1
    direcoes = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # cima, baixo, esq., dir.

    for i in range(L):
        for j in range(C):
            letra = mapa[i][j]
            u = i * C + j
            if letra == "I":
                inicio = u
            if letra == "F":
                fim = u
            if letra == "#":
                continue  # obstáculo não tem arestas saindo dele
            for di, dj in direcoes:
                ni = i + di
                nj = j + dj
                # só cria aresta para vizinhas dentro do mapa e sem obstáculo
                if 0 <= ni < L and 0 <= nj < C and mapa[ni][nj] != "#":
                    v = ni * C + nj
                    grafo.addAresta(u, v, custo[mapa[ni][nj]])
    return mapa, grafo, inicio, fim


# ---------------------------------------------------------------------------
# Algoritmo 1 do enunciado: Dijkstra
# ---------------------------------------------------------------------------
def dijkstra(grafo, inicio):
    # dist[v] = menor custo conhecido até v; prev[v] = vértice anterior
    dist = [float("inf")] * grafo.ordem()
    prev = [None] * grafo.ordem()
    dist[inicio] = 0
    prev[inicio] = inicio
    abertos = set(range(grafo.ordem()))   # conjunto O
    fechados = set()                      # conjunto C
    while len(abertos) > 0:
        # escolhe em O o vértice de menor dist
        melhor = -1
        for x in abertos:
            if melhor == -1 or dist[x] < dist[melhor]:
                melhor = x
        fechados.add(melhor)
        abertos.remove(melhor)
        # tenta melhorar os vizinhos que ainda não foram fechados
        for (v, w) in grafo.vizinhos(melhor):
            if v not in fechados:
                if dist[v] > dist[melhor] + w:
                    dist[v] = dist[melhor] + w
                    prev[v] = melhor
    return dist, prev


# ---------------------------------------------------------------------------
# Algoritmo 2 do enunciado: Bellman-Ford
# ---------------------------------------------------------------------------
def bellman_ford(grafo, inicio):
    n = grafo.ordem()
    dist = [float("inf")] * n
    prev = [None] * n
    dist[inicio] = 0
    prev[inicio] = inicio
    # no máximo |V| - 1 rodadas
    for k in range(1, n):
        atualizou = False
        # em cada rodada, tenta melhorar todas as arestas
        for u in range(n):
            for (v, w) in grafo.vizinhos(u):
                if dist[v] > dist[u] + w:
                    dist[v] = dist[u] + w
                    prev[v] = u
                    atualizou = True
        # rodada sem nenhuma mudança: já terminou
        if not atualizou:
            break
    return dist, prev


# ---------------------------------------------------------------------------
# Saída: mapa com o caminho marcado por '*'
# ---------------------------------------------------------------------------
def salvar_caminho(mapa, prev, inicio, fim, nome_arquivo):
    C = len(mapa[0])
    # segue o vetor prev de trás para frente, de F até I
    atual = fim
    caminho = []
    while atual != inicio:
        caminho.append(atual)
        atual = prev[atual]
    saida = [list(linha) for linha in mapa]
    for v in caminho:
        i = v // C
        j = v % C
        if v != fim:          # F permanece inalterado (I nunca entra no caminho)
            saida[i][j] = "*"
    with open(nome_arquivo, "w", encoding="utf-8") as f:
        for linha in saida:
            f.write("".join(linha) + "\n")


# ---------------------------------------------------------------------------
# Execução de um algoritmo: mede o tempo, imprime e grava a saída
# ---------------------------------------------------------------------------
def executar(titulo, algoritmo, mapa, grafo, inicio, fim, arquivo_saida):
    t0 = time.perf_counter()
    dist, prev = algoritmo(grafo, inicio)
    tempo = time.perf_counter() - t0

    print("-" * 64)
    print(f"{titulo}:")
    if dist[fim] == float("inf"):
        print("Custo: não existe caminho entre I e F")
    else:
        print(f"Custo: {dist[fim]}")
        salvar_caminho(mapa, prev, inicio, fim, arquivo_saida)
    print(f"Tempo execução: {tempo:.6f} s")


def main():
    if len(sys.argv) != 2:
        print("Uso: python main.py <arquivo_do_mapa>")
        sys.exit(1)

    arquivo = sys.argv[1]
    if not os.path.isfile(arquivo):
        print(f"Arquivo não encontrado: {arquivo}")
        sys.exit(1)

    mapa, grafo, inicio, fim = construir_grafo(arquivo)
    if inicio == -1 or fim == -1:
        print("O mapa precisa ter uma posição inicial (I) e uma final (F).")
        sys.exit(1)

    # nome do mapa sem pasta e sem extensão (ex.: map_10x10)
    nome = os.path.splitext(os.path.basename(arquivo))[0]

    executar("Algoritmo de Dijkstra", dijkstra, mapa, grafo, inicio, fim,
             f"saida_dijkstra_{nome}.txt")
    executar("Algoritmo de Bellman-Ford", bellman_ford, mapa, grafo, inicio,
             fim, f"saida_bellman_ford_{nome}.txt")
    print("-" * 64)


if __name__ == "__main__":
    main()
