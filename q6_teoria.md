
# Questão 6 — Análise de Intratabilidade

## Item 1 — A redução `new ∝ PP` prova que `new` é NP-completo?

**Não. A direção da redução está invertida.**

Para provar que um problema `new` é NP-completo, dado que `new ∈ NP` (já demonstrado),
falta provar que `new` é **NP-difícil**. Isso exige mostrar que **todo** problema
conhecido como NP-completo (ou ao menos um deles, dado que NP-completude se propaga
por transitividade de reduções) se reduz a `new` em tempo polinomial:

    PP ∝ new      (correto — o que precisa ser provado)

O estudante fez o caminho contrário:

    new ∝ PP      (o que ele de fato provou)

Isso só mostra que `new` é **no máximo tão difícil quanto PP** — ou seja, que `new`
pode ser resolvido reduzindo-o a uma instância de PP e resolvendo PP. Como PP ∈ NP,
isso é totalmente consistente com `new` ser um problema **fácil** (até mesmo
polinomial), e não diz nada sobre `new` ser um limite inferior de dificuldade.

Em outras palavras: `A ∝ B` significa "A não é mais difícil que B" (A se reduz a B,
um algoritmo para B resolve A). Para herdar a dureza de um problema NP-completo
conhecido, a redução precisa sair *do* problema conhecido *para* `new`, não o
contrário. A redução do estudante prova upper bound de dificuldade, não lower bound.

## Item 2 — `O(n·W)` implica P = NP?

**Não.** A conclusão do estudante está incorreta porque ele confundiu complexidade
**polinomial** com complexidade **pseudo-polinomial**.

Um algoritmo é polinomial quando seu tempo de execução é limitado por um polinômio no
**tamanho da entrada em bits** (a representação binária dos números). Em `O(n·W)`:

- `n` é o número de elementos — cresce linearmente com o tamanho da entrada, ok.
- `W` é o **maior valor numérico** contido na entrada — e o tamanho em bits de um
  número `W` é `O(log W)`, não `O(W)`. Ou seja, `W` cresce **exponencialmente** em
  relação ao número de bits necessários para representá-lo.

Isso é exatamente o padrão clássico do **Problema da Partição** e da **Mochila
(Knapsack)**: ambos têm algoritmos de programação dinâmica em `O(n·W)`, que são
rápidos quando os valores numéricos são pequenos, mas explodem exponencialmente
quando os valores crescem (por exemplo, `W = 2^k` exige `O(n·2^k)`, exponencial em
`k`, que é o número de bits de `W`).

Esse tipo de algoritmo é chamado de **pseudo-polinomial**: polinomial em relação ao
*valor numérico* da entrada, mas exponencial em relação ao *tamanho real* da entrada
(em bits). A existência de um algoritmo pseudo-polinomial para um problema NP-completo
não implica P = NP — pelo contrário, é a marca registrada de uma classe específica de
problemas chamada **NP-completos em sentido fraco** (weakly NP-complete), como
Partição e Knapsack.

Problemas **NP-completos em sentido forte** (strongly NP-complete), como o Problema
do Caixeiro Viajante (TSP) ou 3-coloração de grafos, não admitem nenhum algoritmo
pseudo-polinomial (a menos que P = NP), porque sua dificuldade não depende dos
valores numéricos da entrada.

**Conclusão:** o algoritmo `O(n·W)` do estudante não prova P = NP. Ele apenas mostra
que `new` (assumindo que seja de fato equivalente a Partição) é, na pior das
hipóteses, NP-completo em sentido **fraco** — resolvível em tempo razoável quando os
valores numéricos da entrada são pequenos, mas exponencial no caso geral, quando `W`
cresce exponencialmente em relação ao número de bits de entrada.