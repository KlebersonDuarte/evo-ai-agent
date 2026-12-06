# EvoAI Agent — IA Evolutiva do Zero

Projeto educacional de Inteligência Artificial criado **sem frameworks de Machine Learning**.

A IA aprende a jogar um jogo simples de desvio de obstáculos usando:

- Rede neural implementada manualmente
- Forward propagation
- Funções de ativação
- Pesos e biases
- Algoritmo genético
- Seleção por fitness
- Elitismo
- Crossover
- Mutação
- População
- Gerações
- Simulação de episódios
- Loops e lógica de programação
- Salvamento/carregamento do melhor cérebro

O único pacote externo usado para a parte visual é o `pygame-ce` (fork mantido do pygame, com a mesma API: o código continua usando `import pygame`). A matemática da IA está toda neste projeto.

## Objetivo

O agente controla um quadrado que precisa sobreviver o máximo possível desviando de obstáculos que vêm pela direita.

A cada geração:

1. Uma população de agentes é criada.
2. Cada agente joga sozinho.
3. O desempenho é transformado em `fitness`.
4. Os melhores cérebros são selecionados.
5. Eles geram novos cérebros através de crossover.
6. Pequenas alterações aleatórias são aplicadas através de mutação.
7. A nova geração joga novamente.
8. O processo se repete.

Com o tempo, a população tende a encontrar redes neurais que produzem comportamentos melhores.

## Estrutura

```text
evo-ai-agent/
├── main.py
├── config.py
├── neural_network.py
├── genetic_algorithm.py
├── game.py
├── agent.py
├── trainer.py
├── brain_best.json
├── requirements.txt
└── README.md
```

## Instalação

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Depois:

```bash
pip install -r requirements.txt
```

## Executar

Treinamento visual:

```bash
python main.py train
```

Para treinar mais rápido sem renderizar:

```bash
python main.py train --headless
```

Executar o melhor cérebro salvo:

```bash
python main.py play
```

Treinamento com mais gerações:

```bash
python main.py train --generations 200
```

Escolher a velocidade inicial de simulação (ver "Controles durante o treino" abaixo):

```bash
python main.py train --generations 200 --speed 8
```

## Controles durante o treino

Com a janela aberta, o jogo desenha **todos os agentes vivos ao mesmo tempo**
(o líder da geração em destaque, dourado) sobre o mesmo percurso de
obstáculos — assim dá pra ver o enxame inteiro evoluindo, não só um agente.

- Teclas `1` a `5`: velocidade fixa (1x, 2x, 4x, 8x, 16x).
- Teclas `+` / `-`: dobra ou divide a velocidade atual pela metade.
- Fechar a janela interrompe o treino (salva o melhor cérebro já encontrado).

A velocidade controla quantos passos de simulação acontecem por frame
desenhado. Isso importa porque, sem ela, uma geração que sobrevive quase até
o limite de passos (`MAX_STEPS`) levaria ~30 segundos reais só por causa do
limite de 60 FPS — com `--generations 200`, isso passava de 1h30 de espera
parecendo travado numa geração só. A velocidade padrão (4x) já resolve isso;
aumente com `4`/`5` se quiser ir ainda mais rápido, ou volte a `1` para
acompanhar devagar.

## O que a rede neural recebe?

A rede recebe informações simples sobre o estado do jogo:

```text
1. posição X do agente
2. posição Y do agente
3. velocidade vertical
4. distância X até o próximo obstáculo
5. posição Y da abertura do obstáculo
6. diferença entre o centro da abertura e o agente
```

Ela produz duas saídas:

```text
0 → não pular
1 → pular
```

A maior saída é escolhida como ação.

## Fitness

O fitness representa o quanto o agente conseguiu cumprir o objetivo.

Ele recebe pontos por:

- permanecer vivo;
- avançar pelo cenário;
- passar por obstáculos.

E perde muitos pontos quando colide.

Isso cria uma função objetiva para a evolução.

**Detalhe importante:** todos os agentes de uma mesma geração enfrentam
exatamente o mesmo percurso de obstáculos (o percurso muda a cada geração).
Isso garante que quem sobrevive mais é de fato quem joga melhor, e não quem
teve sorte com um obstáculo mais fácil.

## Por que isso é Machine Learning?

O comportamento não é programado diretamente.

Nós não dizemos:

```python
if obstacle_is_high:
    jump()
```

Em vez disso, a rede neural começa com pesos aleatórios.

O algoritmo evolutivo modifica esses pesos e observa quais conjuntos produzem comportamentos melhores.

Ou seja:

```text
pesos aleatórios
      ↓
agentes jogam
      ↓
fitness
      ↓
seleção
      ↓
crossover
      ↓
mutação
      ↓
novos pesos
      ↓
nova geração
      ↓
melhoria
```

## Conceitos de IA presentes

### Machine Learning

A máquina melhora seu comportamento através de dados produzidos pelas próprias simulações.

### Rede neural

A rede possui:

```text
Input Layer
     ↓
Hidden Layer
     ↓
Output Layer
```

Cada neurônio calcula:

```text
soma = Σ(input × peso) + bias
saída = função_de_ativação(soma)
```

### Evolution

Cada cérebro é tratado como um indivíduo de uma população.

### Fitness

Mede o desempenho de cada indivíduo.

### Selection

Os indivíduos com melhor desempenho têm maior chance de gerar descendentes.

### Crossover

Dois cérebros podem combinar seus pesos:

```text
Pai A: [A A A A A]
Pai B: [B B B B B]

Filho: [A A B B A]
```

### Mutation

Alguns pesos sofrem pequenas alterações aleatórias:

```text
0.21 → 0.24
-0.73 → -0.68
```

Isso permite explorar novas soluções.

### Elitism

Os melhores indivíduos podem ser preservados diretamente para a próxima geração.

## O que estudar depois

Depois de entender este projeto, uma evolução natural é implementar:

1. NEAT simplificado
2. Reinforcement Learning
3. Q-Learning
4. Deep Q-Network
5. Redes neurais convolucionais
6. IA generativa
7. Agentes com ferramentas
8. RAG
9. LLMs
10. Fine-tuning

## Portfólio

Uma boa descrição para currículo/portfólio:

> Desenvolvi uma IA evolutiva do zero em Python, implementando uma rede neural sem frameworks de Machine Learning e um algoritmo genético com seleção por fitness, crossover, mutação e elitismo. O sistema treina agentes autonomamente em um ambiente de jogo e salva o melhor modelo encontrado.

## Observação importante

Este projeto é propositalmente pequeno para que você consiga entender a matemática e a lógica por trás da IA.

Ele não usa PyTorch, TensorFlow, Keras, scikit-learn ou uma rede neural pronta.

## Notas de manutenção

Alguns problemas foram corrigidos depois da primeira versão — vale entender
o porquê, porque cada um ensina algo sobre loops de jogo e algoritmos
genéticos:

1. **Gerações "travadas" com `--generations` alto.** O loop de renderização
   fazia exatamente 1 passo de simulação por frame, travado a 60 FPS. Assim
   que os agentes aprendiam a sobreviver perto do limite de passos, cada
   geração passava a levar ~30s reais, e pedir muitas gerações parecia
   travar numa só por muito tempo. Corrigido com o multiplicador de
   velocidade (`self.speed`): agora vários passos de simulação acontecem
   entre cada frame desenhado.
2. **`python main.py play` quebrava** com `pygame.error: font not
   initialized`, porque a classe `Player` nunca chamava `pygame.init()`
   antes de desenhar texto.
3. **Comparação de fitness injusta:** cada agente enfrentava um percurso de
   obstáculos diferente (aleatório e independente), então parte da
   diferença de fitness vinha de sorte, não de habilidade. Agora todo mundo
   dentro da mesma geração enfrenta o mesmo percurso.
4. **`brain_best.json` dependia do diretório atual:** se o `play` fosse
   executado de fora da pasta do projeto, não encontrava o cérebro salvo
   mesmo ele existindo. Agora o caminho é sempre relativo à pasta do
   projeto.
5. **Só um agente aparecia na tela** durante o treino (o melhor vivo no
   momento). Agora o enxame inteiro é desenhado, o que também deixa a
   evolução muito mais visível — e mais bonita pra mostrar num portfólio.
