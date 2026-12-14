import os
import sys
import time


# Representação computacional de um grafo por meio de lista de adjacências:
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

    # Adiciona uma aresta (v1, v2) no grafo:
    # peso é um parâmetro opcional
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


def construir_grafo(nome_arquivo):
    # Abre o arquivo do mapa e lê todas as linhas.
    with open(nome_arquivo, encoding="utf-8") as f:
        linhas = f.readlines()

    # Remove as quebras de linha e armazena o mapa em uma lista
    # (linhas vazias são ignoradas).
    mapa = []
    for linha in linhas:
        if linha.strip() != "":
            mapa.append(linha.strip())

    # Guarda a quantidade de linhas (L) e colunas (C) do mapa.
    L = len(mapa)
    C = len(mapa[0])

    # Define o custo de cada tipo de terreno.
    custo = {"W": 5, "S": 3, "G": 1, "F": 0, "I": 0}

    # Cria um grafo com um vértice para cada célula do mapa.
    grafo = ListaAdjacencias(L * C)

    # Inicializa as posições de início e fim.
    inicio = -1
    fim = -1

    # Define as quatro direções possíveis: cima, baixo, esquerda e direita.
    direcoes = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    # Percorre todas as linhas e colunas do mapa.
    for i in range(L):
        for j in range(C):

            # Obtém o conteúdo da célula atual.
            letra = mapa[i][j]

            # Converte a posição (linha, coluna) em um número de vértice.
            u = i * C + j

            # Identifica e guarda o vértice inicial.
            if letra == "I":
                inicio = u

            # Identifica e guarda o vértice final.
            if letra == "F":
                fim = u

            # Se a célula for um obstáculo, não cria nenhuma aresta para ela.
            if letra == "#":
                continue

            # Verifica os quatro possíveis vizinhos da célula atual.
            for di, dj in direcoes:
                ni = i + di
                nj = j + dj

                # Verifica se o vizinho está dentro dos limites do mapa
                # e se não é um obstáculo.
                if 0 <= ni < L and 0 <= nj < C and mapa[ni][nj] != "#":

                    # Converte a posição do vizinho em um número de vértice.
                    v = ni * C + nj

                    # Cria uma aresta do vértice atual para o vizinho.
                    # O peso da aresta é o custo do terreno de destino.
                    grafo.addAresta(u, v, custo[mapa[ni][nj]])

    # Retorna o mapa, o grafo e os vértices de início e fim.
    return mapa, grafo, inicio, fim


def dijkstra(grafo, inicio):
    # Cria uma lista de distâncias, inicialmente todas infinitas.
    dist = [float("inf")] * grafo.ordem()

    # Cria uma lista para guardar o vértice anterior de cada posição.
    prev = [None] * grafo.ordem()

    # Define a distância do vértice inicial como zero.
    dist[inicio] = 0

    # O vértice inicial aponta para ele mesmo como predecessor.
    prev[inicio] = inicio

    # Conjunto dos vértices que ainda precisam ser processados.
    abertos = set(range(grafo.ordem()))

    # Conjunto dos vértices que já foram processados.
    fechados = set()

    # Continua enquanto ainda existirem vértices abertos.
    while len(abertos) > 0:

        # Inicializa a variável que guardará o vértice de menor distância.
        melhor = -1

        # Percorre todos os vértices que ainda estão abertos.
        # Procura aquele que possui a menor distância acumulada.
        for x in abertos:
            if melhor == -1 or dist[x] < dist[melhor]:
                melhor = x

        # Adiciona o vértice escolhido ao conjunto dos fechados.
        fechados.add(melhor)

        # Remove o vértice escolhido do conjunto dos abertos.
        abertos.remove(melhor)

        # Percorre todos os vizinhos do vértice escolhido.
        # Cada vizinho possui um número de vértice (v) e um peso (w).
        for (v, w) in grafo.vizinhos(melhor):

            # Só verifica vizinhos que ainda não foram fechados.
            if v not in fechados:

                # Verifica se passar pelo vértice atual gera um caminho menor.
                if dist[v] > dist[melhor] + w:

                    # Atualiza a menor distância encontrada para o vizinho.
                    dist[v] = dist[melhor] + w

                    # Guarda o vértice atual como predecessor do vizinho.
                    prev[v] = melhor

    # Retorna as distâncias mínimas e os predecessores encontrados.
    return dist, prev


def bellman_ford(grafo, inicio):
    # Quantidade de vértices do grafo (uma célula do mapa = um vértice).
    n = grafo.ordem()

    # Todos os vértices começam com distância infinita e sem predecessor.
    dist = [float("inf")] * n
    prev = [None] * n

    # A origem custa zero e aponta para ela mesma como predecessor.
    dist[inicio] = 0
    prev[inicio] = inicio

    # Um caminho mínimo tem no máximo n - 1 arestas,
    # então bastam n - 1 rodadas.
    for k in range(1, n):

        # Indica se alguma distância foi melhorada nesta rodada.
        atualizou = False

        # Percorre todas as arestas: cada vértice u e cada vizinho v dele.
        for u in range(n):
            for (v, w) in grafo.vizinhos(u):

                # Se chegar em v passando por u é mais barato,
                # atualiza a distância e o predecessor de v.
                if dist[v] > dist[u] + w:
                    dist[v] = dist[u] + w
                    prev[v] = u
                    atualizou = True

        # Se nenhuma distância mudou, as próximas rodadas também não
        # mudariam: o algoritmo pode parar antes.
        if not atualizou:
            break

    # Retorna as distâncias mínimas e os predecessores encontrados.
    return dist, prev


def salvar_caminho(mapa, prev, inicio, fim, nome_arquivo):
    # Obtém a quantidade de colunas do mapa.
    C = len(mapa[0])

    # Começa a reconstrução do caminho pelo vértice final.
    atual = fim

    # Lista que armazenará os vértices que fazem parte do caminho.
    caminho = []

    # Percorre os predecessores até chegar ao vértice inicial.
    while atual != inicio:

        # Adiciona o vértice atual ao caminho.
        caminho.append(atual)

        # Volta para o vértice anterior, seguindo a lista de predecessores.
        atual = prev[atual]

    # Cria uma cópia do mapa original, transformando cada linha em lista.
    saida = [list(linha) for linha in mapa]

    # Percorre todos os vértices encontrados no caminho.
    for v in caminho:

        # Converte o número do vértice novamente em linha e coluna.
        i = v // C
        j = v % C

        # Marca as células do caminho com "*", preservando o destino.
        if v != fim:
            saida[i][j] = "*"

    # Abre o arquivo de saída para escrita.
    with open(nome_arquivo, "w", encoding="utf-8") as f:

        # Percorre as linhas do mapa e grava cada uma no arquivo.
        for linha in saida:
            f.write("".join(linha) + "\n")


def executar(titulo, algoritmo, mapa, grafo, inicio, fim, arquivo_saida):
    # Mede apenas o tempo do algoritmo (sem leitura do mapa nem gravação).
    t0 = time.perf_counter()
    dist, prev = algoritmo(grafo, inicio)
    tempo = time.perf_counter() - t0

    # Imprime o custo e o tempo; grava o mapa de saída se houver caminho.
    print("-" * 64)
    print(f"{titulo}:")
    if dist[fim] == float("inf"):
        print("Custo: não existe caminho entre I e F")
    else:
        print(f"Custo: {dist[fim]}")
        salvar_caminho(mapa, prev, inicio, fim, arquivo_saida)
    print(f"Tempo execução: {tempo:.6f} s")


def main():
    # O programa precisa receber exatamente um argumento: o arquivo do mapa.
    if len(sys.argv) != 2:
        print("Uso: python main.py <arquivo_do_mapa>")
        sys.exit(1)

    arquivo = sys.argv[1]
    if not os.path.isfile(arquivo):
        print(f"Arquivo não encontrado: {arquivo}")
        sys.exit(1)

    # Lê o mapa e constrói o grafo.
    mapa, grafo, inicio, fim = construir_grafo(arquivo)
    if inicio == -1 or fim == -1:
        print("O mapa precisa ter uma posição inicial (I) e uma final (F).")
        sys.exit(1)

    # Nome do mapa sem pasta e sem extensão (ex.: map_10x10).
    nome = os.path.splitext(os.path.basename(arquivo))[0]

    # Roda os dois algoritmos e grava um arquivo de saída para cada um.
    executar("Algoritmo de Dijkstra", dijkstra, mapa, grafo, inicio, fim,
             f"saida_dijkstra_{nome}.txt")
    executar("Algoritmo de Bellman-Ford", bellman_ford, mapa, grafo, inicio,
             fim, f"saida_bellman_ford_{nome}.txt")
    print("-" * 64)


if __name__ == "__main__":
    main()
