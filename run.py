from __future__ import annotations

import argparse
from pathlib import Path

from genesis import Config, Simulation
from genesis.analysis import analyze_simulation, print_summary, save_summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a GENESIS artificial-life simulation.")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--ticks", type=int, default=1500)
    parser.add_argument("--output", type=Path, default=Path("output/run"))
    args = parser.parse_args()

    config = Config(random_seed=args.seed, max_ticks=args.ticks)
    simulation = Simulation(config)
    simulation.run()
    simulation.telemetry.write(
        args.output,
        simulation.organisms,
        config,
        seed=args.seed,
        completed_ticks=simulation.tick,
    )

    summary = analyze_simulation(simulation)
    print_summary(summary)
    save_summary(summary, args.output)

    survivors = simulation.alive_count
    deaths = len(simulation.organisms) - survivors
    print(f"GENESIS run complete")
    print(f"seed: {args.seed}")
    print(f"ticks: {simulation.tick}")
    print(f"survivors: {survivors}")
    print(f"deaths: {deaths}")
    print(f"output: {args.output.resolve()}")


if __name__ == "__main__":
    main()
