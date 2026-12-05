import random


class GeneticAlgorithm:
    def __init__(
        self,
        population_size,
        elite_count,
        tournament_size,
        mutation_rate,
        mutation_strength,
        brain_factory
    ):
        self.population_size = population_size
        self.elite_count = elite_count
        self.tournament_size = tournament_size
        self.mutation_rate = mutation_rate
        self.mutation_strength = mutation_strength
        self.brain_factory = brain_factory

    def create_population(self):
        return [self.brain_factory() for _ in range(self.population_size)]

    def tournament_selection(self, scored_population):
        competitors = random.sample(
            scored_population,
            min(self.tournament_size, len(scored_population))
        )

        competitors.sort(key=lambda item: item[1], reverse=True)
        return competitors[0][0]

    def crossover(self, parent_a, parent_b):
        genes_a = parent_a.genes()
        genes_b = parent_b.genes()

        child_genes = []

        for a, b in zip(genes_a, genes_b):
            # Crossover uniforme:
            # cada gene vem de um dos pais.
            child_genes.append(a if random.random() < 0.5 else b)

        return self.brain_factory(child_genes)

    def mutate(self, brain):
        genes = brain.genes()

        for i in range(len(genes)):
            if random.random() < self.mutation_rate:
                genes[i] += random.gauss(0, self.mutation_strength)

        return self.brain_factory(genes)

    def evolve(self, brains, fitnesses):
        scored = list(zip(brains, fitnesses))
        scored.sort(key=lambda item: item[1], reverse=True)

        next_generation = []

        # Elitismo: preserva os melhores.
        for i in range(min(self.elite_count, len(scored))):
            next_generation.append(scored[i][0].copy())

        while len(next_generation) < self.population_size:
            parent_a = self.tournament_selection(scored)
            parent_b = self.tournament_selection(scored)

            child = self.crossover(parent_a, parent_b)
            child = self.mutate(child)

            next_generation.append(child)

        return next_generation, scored[0][1]
