"""Generate synthetic insurance claims-fraud graphs.

All data is 100% synthetic. Fraud is injected as multi-party *rings*: a small set
of claimants sharing a garage and clinic, filing inflated claims, linked in a
cycle of ``co_claimant`` edges. Fraud nodes are labelled (``fraud=1`` + ``ring``).
"""
from __future__ import annotations

import csv
import os
import random
from dataclasses import dataclass, field
from typing import Dict, List, Tuple


@dataclass
class ClaimsGraph:
    """A synthetic claims graph of typed nodes and edges."""

    nodes: List[Dict]
    edges: List[Dict]
    fraud_ring_ids: List[int] = field(default_factory=list)

    @property
    def fraud_claim_ids(self) -> List[str]:
        return [n["id"] for n in self.nodes if n["type"] == "claim" and n.get("fraud")]

    def nodes_of_type(self, node_type: str) -> List[Dict]:
        return [n for n in self.nodes if n["type"] == node_type]


def generate_claims_graph(
    n_claimants: int = 500,
    n_claims: int = 900,
    n_fraud_rings: int = 8,
    ring_size: int = 4,
    n_providers: int = 40,
    seed: int | None = None,
) -> ClaimsGraph:
    """Build a synthetic claims graph with ``n_fraud_rings`` injected fraud rings."""
    if ring_size < 2:
        raise ValueError("ring_size must be >= 2 to form a ring")
    rng = random.Random(seed)
    nodes: List[Dict] = []
    edges: List[Dict] = []

    garages = [f"garage_{i}" for i in range(n_providers)]
    clinics = [f"clinic_{i}" for i in range(n_providers)]
    for g in garages:
        nodes.append({"id": g, "type": "garage"})
    for c in clinics:
        nodes.append({"id": c, "type": "clinic"})

    for i in range(n_claimants):
        claimant = f"claimant_{i}"
        policy = f"policy_{i}"
        nodes.append({"id": claimant, "type": "claimant", "risk_score": round(rng.random(), 3)})
        nodes.append({"id": policy, "type": "policy", "premium": round(rng.uniform(200, 1500), 2)})
        edges.append({"src": claimant, "dst": policy, "type": "holds"})

    claim_idx = 0
    for _ in range(n_claims):
        claim = f"claim_{claim_idx}"
        claim_idx += 1
        claimant = f"claimant_{rng.randrange(n_claimants)}"
        nodes.append({"id": claim, "type": "claim", "amount": round(rng.uniform(100, 5000), 2), "fraud": 0})
        edges.append({"src": claimant, "dst": claim, "type": "files"})
        edges.append({"src": claim, "dst": rng.choice(garages), "type": "repaired_by"})
        if rng.random() < 0.5:
            edges.append({"src": claim, "dst": rng.choice(clinics), "type": "treated_by"})

    fraud_ring_ids: List[int] = []
    for ring in range(n_fraud_rings):
        members = [f"claimant_{rng.randrange(n_claimants)}" for _ in range(ring_size)]
        garage = rng.choice(garages)
        clinic = rng.choice(clinics)
        for j, claimant in enumerate(members):
            claim = f"claim_{claim_idx}"
            claim_idx += 1
            nodes.append(
                {"id": claim, "type": "claim", "amount": round(rng.uniform(6000, 15000), 2), "fraud": 1, "ring": ring}
            )
            edges.append({"src": claimant, "dst": claim, "type": "files"})
            edges.append({"src": claim, "dst": garage, "type": "repaired_by"})
            edges.append({"src": claim, "dst": clinic, "type": "treated_by"})
            nxt = members[(j + 1) % ring_size]
            edges.append({"src": claimant, "dst": nxt, "type": "co_claimant", "ring": ring})
        fraud_ring_ids.append(ring)

    return ClaimsGraph(nodes=nodes, edges=edges, fraud_ring_ids=fraud_ring_ids)


def to_csv(graph: ClaimsGraph, outdir: str) -> Tuple[str, str]:
    """Write ``nodes.csv`` and ``edges.csv`` to ``outdir``; return their paths."""
    os.makedirs(outdir, exist_ok=True)
    nodes_path = os.path.join(outdir, "nodes.csv")
    edges_path = os.path.join(outdir, "edges.csv")

    node_keys = sorted({k for n in graph.nodes for k in n})
    with open(nodes_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=node_keys)
        writer.writeheader()
        writer.writerows(graph.nodes)

    edge_keys = sorted({k for e in graph.edges for k in e})
    with open(edges_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=edge_keys)
        writer.writeheader()
        writer.writerows(graph.edges)

    return nodes_path, edges_path
