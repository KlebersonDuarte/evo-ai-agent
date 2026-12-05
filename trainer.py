import json
import os
import random
import time

import pygame

from agent import Agent
from game import Game
from neural_network import NeuralNetwork
from genetic_algorithm import GeneticAlgorithm

from config import (
    WIDTH,
    HEIGHT,
    FPS,
    INPUTS,
    HIDDEN,
    OUTPUTS,
    POPULATION_SIZE,
    ELITE_COUNT,
    TOURNAMENT_SIZE,
    MUTATION_RATE,
    MUTATION_STRENGTH,
    MAX_STEPS,
    DEFAULT_SPEED,
    MAX_SPEED,
    SEED,
)

# Salva/carrega o cérebro sempre ao lado deste arquivo, não da pasta em que o
# usuário executou o "python main.py" (isso evitava, por exemplo, que "play"
# encontrasse o brain_best.json quando rodado de outro diretório).
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BRAIN_PATH = os.path.join(BASE_DIR, "brain_best.json")

# Teclas que ajustam a velocidade de simulação durante o treino renderizado.
SPEED_KEYS = {
    pygame.K_1: 1,
    pygame.K_2: 2,
    pygame.K_3: 4,
    pygame.K_4: 8,
    pygame.K_5: 16,
}

BEST_COLOR = (255, 205, 60)     # agente líder da geração, em destaque
ALIVE_COLOR = (80, 130, 200)    # restante do enxame ainda vivo
BACKGROUND_COLOR = (10, 16, 28)
OBSTACLE_COLOR = (50, 190, 110)
TEXT_COLOR = (235, 235, 235)


class Trainer:
    def __init__(self, render=True, initial_speed=None):
        self.render = render

        # Se SEED estiver definido no config.py, a execução inteira (população
        # inicial, mutações, cruzamentos e o percurso de cada geração) fica
        # reprodutível de uma vez para a outra.
        if SEED is not None:
            random.seed(SEED)

        self.ga = GeneticAlgorithm(
            population_size=POPULATION_SIZE,
            elite_count=ELITE_COUNT,
            tournament_size=TOURNAMENT_SIZE,
            mutation_rate=MUTATION_RATE,
            mutation_strength=MUTATION_STRENGTH,
            brain_factory=self.make_brain,
        )

        self.population = self.ga.create_population()

        self.generation = 1
        self.best_fitness_ever = float("-inf")
        self.best_brain = None

        speed = initial_speed if initial_speed else DEFAULT_SPEED
        self.speed = max(1, min(speed, MAX_SPEED))

        self.screen = None
        self.clock = None

        if self.render:
            pygame.init()
            self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
            pygame.display.set_caption("EvoAI Agent")
            self.clock = pygame.time.Clock()
            self.font = pygame.font.Font(None, 26)

            print(
                "Controles da janela: teclas 1-5 mudam a velocidade "
                "(1x/2x/4x/8x/16x), +/- ajustam fino, feche a janela para parar.\n"
                f"Velocidade inicial: {self.speed}x"
            )

    def make_brain(self, genes=None):
        return NeuralNetwork(
            INPUTS,
            HIDDEN,
            OUTPUTS,
            genes=genes,
        )

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                raise KeyboardInterrupt

            if event.type == pygame.KEYDOWN:
                if event.key in SPEED_KEYS:
                    self.speed = SPEED_KEYS[event.key]
                elif event.key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
                    self.speed = min(self.speed * 2, MAX_SPEED)
                elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    self.speed = max(self.speed // 2, 1)

    def evaluate_generation(self):
        # Mesmo seed para todos os agentes desta geração: assim todo mundo
        # enfrenta exatamente o mesmo percurso de obstáculos, e quem sobrevive
        # mais tempo é de fato quem joga melhor (não quem teve um gap mais
        # fácil). A cada geração o percurso muda de novo.
        generation_seed = random.randint(0, 2**31 - 1)

        games = [Game(seed=generation_seed) for _ in self.population]
        agents = [
            Agent(brain, game)
            for brain, game in zip(self.population, games)
        ]

        active = True

        while active:
            if self.render:
                self.handle_events()

            # Fora do modo headless, roda `self.speed` passos de simulação
            # para cada frame desenhado. É isso que resolve gerações
            # "lentas": antes, 1 passo = 1 frame = 1/60s reais sempre, então
            # uma geração que sobrevive até MAX_STEPS (1800 passos) levava
            # ~30s reais. Com speed=4, os mesmos 1800 passos levam ~7.5s,
            # e o usuário ainda pode ajustar ao vivo com as teclas 1-5.
            steps_this_frame = self.speed if self.render else 1

            active = False
            for _ in range(steps_this_frame):
                any_active = False

                for agent in agents:
                    if agent.game.alive and agent.game.steps < MAX_STEPS:
                        any_active = True
                        agent.run_step()

                if any_active:
                    active = True
                else:
                    break

            if self.render:
                self.draw_generation(agents)
                self.clock.tick(FPS)

        fitnesses = [agent.fitness() for agent in agents]
        return fitnesses

    @staticmethod
    def best_current_index(agents):
        alive = [
            (i, agent.fitness())
            for i, agent in enumerate(agents)
            if agent.game.alive
        ]

        if not alive:
            return None

        return max(alive, key=lambda item: item[1])[0]

    def draw_generation(self, agents):
        """Desenha o enxame inteiro: todos os agentes ainda vivos, com o
        líder atual em destaque, todos sobre o mesmo percurso de obstáculos
        (garantido pelo seed compartilhado em evaluate_generation)."""
        self.screen.fill(BACKGROUND_COLOR)

        alive_indices = [
            i for i, agent in enumerate(agents) if agent.game.alive
        ]

        if alive_indices:
            # Todos os agentes vivos compartilham o mesmo percurso — usar
            # qualquer um deles (o primeiro vivo) para desenhar os obstáculos.
            reference_game = agents[alive_indices[0]].game

            for obstacle in reference_game.obstacles:
                top, bottom = obstacle.rects()
                pygame.draw.rect(self.screen, OBSTACLE_COLOR, top)
                pygame.draw.rect(self.screen, OBSTACLE_COLOR, bottom)

            best_index = self.best_current_index(agents)

            for i in alive_indices:
                color = BEST_COLOR if i == best_index else ALIVE_COLOR
                pygame.draw.rect(
                    self.screen, color, agents[i].game.player_rect()
                )

        best_fitness_now = (
            agents[best_index].fitness()
            if alive_indices and best_index is not None
            else 0.0
        )

        lines = [
            f"Geração: {self.generation}",
            f"Vivos: {len(alive_indices)}/{len(agents)}",
            f"Fitness atual: {best_fitness_now:.1f}",
            f"Recorde: {self.best_fitness_ever:.1f}",
            f"Velocidade: {self.speed}x  (teclas 1-5, +/-)",
        ]

        y = 15
        for line in lines:
            surface = self.font.render(line, True, TEXT_COLOR)
            self.screen.blit(surface, (15, y))
            y += 26

        pygame.display.flip()

    def save_best(self, path=None):
        if self.best_brain is None:
            return

        path = path or BRAIN_PATH

        data = {
            "input_size": INPUTS,
            "hidden_size": HIDDEN,
            "output_size": OUTPUTS,
            "fitness": self.best_fitness_ever,
            "generation": self.generation,
            "genes": self.best_brain.genes(),
        }

        with open(path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)

    def train(self, generations):
        try:
            for _ in range(generations):
                start = time.time()

                fitnesses = self.evaluate_generation()

                current_best_index = max(
                    range(len(fitnesses)),
                    key=lambda i: fitnesses[i]
                )

                current_best_fitness = fitnesses[current_best_index]

                if current_best_fitness > self.best_fitness_ever:
                    self.best_fitness_ever = current_best_fitness
                    self.best_brain = self.population[
                        current_best_index
                    ].copy()
                    self.save_best()

                self.population, _ = self.ga.evolve(
                    self.population,
                    fitnesses
                )

                elapsed = time.time() - start

                print(
                    f"Geração {self.generation:04d} | "
                    f"melhor: {current_best_fitness:8.2f} | "
                    f"recorde: {self.best_fitness_ever:8.2f} | "
                    f"tempo: {elapsed:.2f}s"
                )

                self.generation += 1

        except KeyboardInterrupt:
            print("\nTreinamento interrompido.")

        finally:
            if self.render:
                pygame.quit()


class Player:
    def __init__(self):
        # pygame.init() é obrigatório antes de usar pygame.font (usado em
        # Game.draw). Sem isso, "python main.py play" quebrava com
        # "pygame.error: font not initialized" assim que tentava desenhar
        # o primeiro frame.
        pygame.init()

        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("EvoAI - Melhor cérebro")

        with open(BRAIN_PATH, "r", encoding="utf-8") as file:
            data = json.load(file)

        self.brain = NeuralNetwork(
            data["input_size"],
            data["hidden_size"],
            data["output_size"],
            genes=data["genes"],
        )

        self.game = Game()
        self.clock = pygame.time.Clock()

    def run(self):
        running = True

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

            if self.game.alive:
                inputs = self.game.get_inputs()

                if self.brain.decide(inputs) == 1:
                    self.game.jump()

                self.game.update()
            else:
                # Reinicia automaticamente para observar o cérebro jogando.
                self.game = Game()

            self.game.draw(
                self.screen,
                fitness=self.game.fitness()
            )

            self.clock.tick(FPS)

        pygame.quit()
