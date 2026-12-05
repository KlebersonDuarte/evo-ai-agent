import argparse
import os

from trainer import Trainer, Player, BRAIN_PATH


def main():
    parser = argparse.ArgumentParser(
        description="EvoAI Agent — IA evolutiva criada do zero"
    )

    parser.add_argument(
        "mode",
        choices=["train", "play"],
        help="train = treinar; play = executar o melhor cérebro"
    )

    parser.add_argument(
        "--generations",
        type=int,
        default=50,
        help="quantidade de gerações de treinamento"
    )

    parser.add_argument(
        "--headless",
        action="store_true",
        help="treina sem abrir a janela do pygame"
    )

    parser.add_argument(
        "--speed",
        type=int,
        default=None,
        help=(
            "velocidade inicial de simulação por frame renderizado "
            "(padrão: DEFAULT_SPEED em config.py; ajustável ao vivo com 1-5)"
        )
    )

    args = parser.parse_args()

    if args.mode == "train":
        trainer = Trainer(render=not args.headless, initial_speed=args.speed)
        trainer.train(args.generations)

    elif args.mode == "play":
        if not os.path.exists(BRAIN_PATH):
            print(
                "Nenhum cérebro salvo. Execute primeiro:\n"
                "python main.py train"
            )
            return

        player = Player()
        player.run()


if __name__ == "__main__":
    main()
