WIDTH = 900
HEIGHT = 600
FPS = 60

PLAYER_X = 130
PLAYER_SIZE = 22
PLAYER_SPEED = 5.0
GRAVITY = 0.45
JUMP_STRENGTH = -8.5

OBSTACLE_WIDTH = 70
GAP_HEIGHT = 180
OBSTACLE_SPEED = 4.0
OBSTACLE_DISTANCE = 330

POPULATION_SIZE = 120
ELITE_COUNT = 8
TOURNAMENT_SIZE = 5

INPUTS = 6
HIDDEN = 8
OUTPUTS = 2

MUTATION_RATE = 0.08
MUTATION_STRENGTH = 0.35

MAX_STEPS = 60 * 30

# Velocidade de simulação por frame renderizado (ver README: "Controles durante o treino").
# Sem isso, uma vez que os agentes sobrevivem quase até MAX_STEPS, cada geração
# levaria ~30s reais (1800 passos / 60 FPS), tornando o treino com muitas gerações
# extremamente lento de acompanhar visualmente.
DEFAULT_SPEED = 4
MAX_SPEED = 32

# Se definido (ex: SEED = 42), toda a execução (população inicial, mutações,
# cruzamentos e os obstáculos de cada geração) fica reprodutível.
SEED = None
