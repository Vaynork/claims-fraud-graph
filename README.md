# claims-fraud-graph

> Synthetic **insurance claims-fraud** graph generator — staged-accident & organised-fraud rings for training and benchmarking graph-based claims-fraud detection.

[![CI](https://github.com/Vaynork/claims-fraud-graph/actions/workflows/ci.yml/badge.svg)](https://github.com/Vaynork/claims-fraud-graph/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-Apache--2.0-green)](LICENSE)

Open-source insurance-AI starter. Generates fully **synthetic** claims networks (claimants, policies, claims, garages, clinics) with injected fraud rings, so you can develop and benchmark **graph / GNN claims-fraud detection** without touching real policyholder data.

> ⚠️ Starter / research code. 100% synthetic data — no real claims. Not affiliated with any insurer.

## Install

```bash
git clone https://github.com/Vaynork/claims-fraud-graph
cd claims-fraud-graph
pip install -e ".[dev]"
```

No runtime dependencies — pure standard library.

## Quickstart

```python
from claims_fraud_graph import generate_claims_graph, to_csv

g = generate_claims_graph(n_claimants=500, n_claims=900, n_fraud_rings=8, seed=42)
print(len(g.nodes), "nodes", len(g.edges), "edges")
print("fraud claims:", len(g.fraud_claim_ids))

to_csv(g, "out/")          # writes out/nodes.csv and out/edges.csv
```

Or from the command line:

```bash
python -m claims_fraud_graph --claimants 500 --rings 8 --seed 42 --out out/
```

## What it generates

- **Nodes** — claimants (with a risk score), policies, claims (with an amount), garages, clinics.
- **Edges** — `holds`, `files`, `repaired_by`, `treated_by`, and `co_claimant`.
- **Fraud rings** — small groups of claimants sharing a garage/clinic, filing **inflated** claims with cyclic `co_claimant` links. This is the multi-party structure that organised claims fraud exhibits and that single-claim rules engines miss. Fraud claims are labelled (`fraud=1`, plus a `ring` id) so you have ground truth.

## Why

Graph-structured fraud (rings, referral loops between claimants, garages and clinics) is hard to label and rarely shared between insurers. Synthetic generation gives you scale, ground-truth labels and privacy by construction — ideal for prototyping GNNs, benchmarking a detection model, or load-testing a graph database (Neptune / Neo4j / TigerGraph).

## License

[Apache-2.0](LICENSE).
