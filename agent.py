class Agent:
    def __init__(self, brain, game):
        self.brain = brain
        self.game = game

    def think(self):
        inputs = self.game.get_inputs()
        action = self.brain.decide(inputs)

        if action == 1:
            self.game.jump()

    def run_step(self):
        if self.game.alive:
            self.think()
            self.game.update()

    def fitness(self):
        return self.game.fitness()
