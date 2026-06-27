"""Synthetic insurance claims-fraud graph generator."""
from .generator import generate_claims_graph, ClaimsGraph, to_csv

__all__ = ["generate_claims_graph", "ClaimsGraph", "to_csv"]
__version__ = "0.1.0"
