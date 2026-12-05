import math
import random


def sigmoid(x):
    # Evita overflow em valores extremos.
    if x < -60:
        return 0.0
    if x > 60:
        return 1.0
    return 1.0 / (1.0 + math.exp(-x))


class NeuralNetwork:
    """
    Rede neural pequena implementada do zero.

    Arquitetura:
        inputs -> hidden -> outputs
    """

    def __init__(self, input_size, hidden_size, output_size, genes=None):
        self.input_size = input_size
        self.hidden_size = hidden_size
        self.output_size = output_size

        if genes is None:
            self.w1 = [
                [random.uniform(-1, 1) for _ in range(input_size)]
                for _ in range(hidden_size)
            ]
            self.b1 = [random.uniform(-1, 1) for _ in range(hidden_size)]

            self.w2 = [
                [random.uniform(-1, 1) for _ in range(hidden_size)]
                for _ in range(output_size)
            ]
            self.b2 = [random.uniform(-1, 1) for _ in range(output_size)]
        else:
            self.from_genes(genes)

    def copy(self):
        return NeuralNetwork(
            self.input_size,
            self.hidden_size,
            self.output_size,
            self.genes()
        )

    def forward(self, inputs):
        if len(inputs) != self.input_size:
            raise ValueError(
                f"Esperados {self.input_size} inputs, recebidos {len(inputs)}"
            )

        hidden = []

        for neuron in range(self.hidden_size):
            total = self.b1[neuron]

            for i in range(self.input_size):
                total += inputs[i] * self.w1[neuron][i]

            hidden.append(sigmoid(total))

        outputs = []

        for neuron in range(self.output_size):
            total = self.b2[neuron]

            for i in range(self.hidden_size):
                total += hidden[i] * self.w2[neuron][i]

            outputs.append(sigmoid(total))

        return outputs

    def decide(self, inputs):
        outputs = self.forward(inputs)

        # 0 = não agir
        # 1 = pular
        return 1 if outputs[1] > outputs[0] else 0

    def genes(self):
        genes = []

        for row in self.w1:
            genes.extend(row)

        genes.extend(self.b1)

        for row in self.w2:
            genes.extend(row)

        genes.extend(self.b2)

        return genes

    def from_genes(self, genes):
        expected = (
            self.hidden_size * self.input_size
            + self.hidden_size
            + self.output_size * self.hidden_size
            + self.output_size
        )

        if len(genes) != expected:
            raise ValueError(f"Quantidade de genes inválida: {len(genes)}")

        index = 0

        self.w1 = []
        for _ in range(self.hidden_size):
            row = []
            for _ in range(self.input_size):
                row.append(genes[index])
                index += 1
            self.w1.append(row)

        self.b1 = []
        for _ in range(self.hidden_size):
            self.b1.append(genes[index])
            index += 1

        self.w2 = []
        for _ in range(self.output_size):
            row = []
            for _ in range(self.hidden_size):
                row.append(genes[index])
                index += 1
            self.w2.append(row)

        self.b2 = []
        for _ in range(self.output_size):
            self.b2.append(genes[index])
            index += 1
