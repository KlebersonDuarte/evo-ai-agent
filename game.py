import random
import pygame

from config import (
    WIDTH,
    HEIGHT,
    PLAYER_X,
    PLAYER_SIZE,
    PLAYER_SPEED,
    GRAVITY,
    JUMP_STRENGTH,
    OBSTACLE_WIDTH,
    GAP_HEIGHT,
    OBSTACLE_SPEED,
    OBSTACLE_DISTANCE,
)


class Obstacle:
    def __init__(self, x, rng=None):
        # `rng` é um random.Random próprio do Game (veja abaixo). Isso permite
        # que todos os agentes de uma mesma geração enfrentem o mesmo percurso
        # de obstáculos quando recebem o mesmo seed — sem isso, cada agente via
        # obstáculos diferentes e a comparação de fitness ficava injusta (quem
        # tinha "sorte" no gap sobrevivia mais, não quem jogava melhor).
        rng = rng or random

        self.x = x
        self.width = OBSTACLE_WIDTH

        margin = 70
        self.gap_y = rng.randint(
            margin,
            HEIGHT - margin - GAP_HEIGHT
        )

        self.passed = False

    @property
    def gap_center(self):
        return self.gap_y + GAP_HEIGHT / 2

    def update(self):
        self.x -= OBSTACLE_SPEED

    def rects(self):
        top = pygame.Rect(
            self.x,
            0,
            self.width,
            self.gap_y
        )

        bottom_y = self.gap_y + GAP_HEIGHT

        bottom = pygame.Rect(
            self.x,
            bottom_y,
            self.width,
            HEIGHT - bottom_y
        )

        return top, bottom


class Game:
    def __init__(self, seed=None):
        # random.Random própria (em vez de random.seed() global): cada Game
        # tem sua própria sequência de aleatoriedade, isolada da usada pelo
        # algoritmo genético (mutação/crossover), e reprodutível se `seed`
        # for o mesmo.
        self.rng = random.Random(seed)

        self.reset()

    def reset(self):
        self.player_y = HEIGHT / 2
        self.velocity_y = 0

        self.obstacles = [
            Obstacle(WIDTH + OBSTACLE_DISTANCE, self.rng)
        ]

        self.steps = 0
        self.score = 0
        self.alive = True
        self.passed_obstacles = 0

    def player_rect(self):
        return pygame.Rect(
            int(PLAYER_X),
            int(self.player_y),
            PLAYER_SIZE,
            PLAYER_SIZE
        )

    def ensure_obstacle(self):
        if self.obstacles[-1].x < WIDTH - OBSTACLE_DISTANCE:
            self.obstacles.append(
                Obstacle(WIDTH + OBSTACLE_DISTANCE, self.rng)
            )

    def get_next_obstacle(self):
        for obstacle in self.obstacles:
            if obstacle.x + obstacle.width >= PLAYER_X:
                return obstacle

        return self.obstacles[-1]

    def get_inputs(self):
        obstacle = self.get_next_obstacle()

        distance_x = (obstacle.x - PLAYER_X) / WIDTH
        player_y = self.player_y / HEIGHT
        velocity = max(-1, min(1, self.velocity_y / 10))
        gap_center = obstacle.gap_center / HEIGHT
        difference = (obstacle.gap_center - self.player_y) / HEIGHT
        gap_size = GAP_HEIGHT / HEIGHT

        return [
            player_y,
            velocity,
            distance_x,
            gap_center,
            difference,
            gap_size,
        ]

    def jump(self):
        if self.alive:
            self.velocity_y = JUMP_STRENGTH

    def update(self):
        if not self.alive:
            return

        self.steps += 1

        self.velocity_y += GRAVITY
        self.player_y += self.velocity_y

        for obstacle in self.obstacles:
            obstacle.update()

        self.ensure_obstacle()

        self.obstacles = [
            obstacle
            for obstacle in self.obstacles
            if obstacle.x + obstacle.width > -50
        ]

        player = self.player_rect()

        if player.top <= 0 or player.bottom >= HEIGHT:
            self.alive = False
            return

        for obstacle in self.obstacles:
            top, bottom = obstacle.rects()

            if player.colliderect(top) or player.colliderect(bottom):
                self.alive = False
                return

            if not obstacle.passed and obstacle.x + obstacle.width < PLAYER_X:
                obstacle.passed = True
                self.passed_obstacles += 1

        self.score = self.steps + self.passed_obstacles * 300

    def fitness(self):
        # Sobrevivência é importante.
        # Passar obstáculos recebe um bônus grande.
        # Uma pequena recompensa por proximidade do centro
        # ajuda a diferenciar agentes que sobrevivem tempos parecidos.
        if not self.alive:
            survival = self.steps
        else:
            survival = self.steps

        obstacle = self.get_next_obstacle()
        distance_to_center = abs(obstacle.gap_center - self.player_y)

        alignment_bonus = max(
            0,
            1 - distance_to_center / (HEIGHT / 2)
        )

        return (
            survival
            + self.passed_obstacles * 500
            + alignment_bonus * 20
        )

    def draw(self, screen, generation=None, agent_index=None, fitness=None):
        screen.fill((10, 16, 28))

        for obstacle in self.obstacles:
            top, bottom = obstacle.rects()
            pygame.draw.rect(screen, (50, 190, 110), top)
            pygame.draw.rect(screen, (50, 190, 110), bottom)

        player = self.player_rect()
        pygame.draw.rect(screen, (80, 150, 255), player)

        font = pygame.font.Font(None, 28)

        texts = [
            f"Generation: {generation}" if generation is not None else "",
            f"Agent: {agent_index}" if agent_index is not None else "",
            f"Score: {self.score}",
            f"Passed: {self.passed_obstacles}",
            f"Fitness: {fitness:.1f}" if fitness is not None else "",
        ]

        y = 15

        for text in texts:
            if text:
                surface = font.render(text, True, (235, 235, 235))
                screen.blit(surface, (15, y))
                y += 28

        pygame.display.flip()
