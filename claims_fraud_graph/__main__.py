"""Command-line entry point: generate a synthetic claims-fraud graph to CSV."""
from __future__ import annotations

import argparse

from .generator import generate_claims_graph, to_csv


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="claims_fraud_graph", description=__doc__)
    p.add_argument("--claimants", type=int, default=500)
    p.add_argument("--claims", type=int, default=900)
    p.add_argument("--rings", type=int, default=8)
    p.add_argument("--ring-size", type=int, default=4)
    p.add_argument("--seed", type=int, default=None)
    p.add_argument("--out", default="out")
    args = p.parse_args(argv)

    graph = generate_claims_graph(
        n_claimants=args.claimants,
        n_claims=args.claims,
        n_fraud_rings=args.rings,
        ring_size=args.ring_size,
        seed=args.seed,
    )
    nodes_path, edges_path = to_csv(graph, args.out)
    print(
        f"{len(graph.nodes)} nodes, {len(graph.edges)} edges, "
        f"{len(graph.fraud_claim_ids)} fraud claims across {len(graph.fraud_ring_ids)} rings"
    )
    print(f"wrote {nodes_path} and {edges_path}")


if __name__ == "__main__":
    main()
