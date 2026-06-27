from claims_fraud_graph import ClaimsGraph, generate_claims_graph, to_csv


def test_deterministic_with_seed():
    g1 = generate_claims_graph(seed=42)
    g2 = generate_claims_graph(seed=42)
    assert g1.nodes == g2.nodes
    assert g1.edges == g2.edges


def test_fraud_rings_injected_and_labelled():
    g = generate_claims_graph(n_claimants=200, n_claims=300, n_fraud_rings=5, ring_size=4, seed=1)
    assert g.fraud_ring_ids == [0, 1, 2, 3, 4]
    assert len(g.fraud_claim_ids) == 5 * 4
    fraud_amounts = [n["amount"] for n in g.nodes_of_type("claim") if n.get("fraud")]
    assert fraud_amounts and min(fraud_amounts) >= 6000  # rings file inflated claims


def test_co_claimant_edges_form_rings():
    g = generate_claims_graph(n_fraud_rings=3, ring_size=4, seed=7)
    co = [e for e in g.edges if e["type"] == "co_claimant"]
    assert len(co) == 3 * 4  # one outgoing co_claimant edge per ring member


def test_to_csv_writes_headers(tmp_path):
    g = generate_claims_graph(n_claimants=50, n_claims=80, n_fraud_rings=2, seed=3)
    nodes_path, edges_path = to_csv(g, str(tmp_path))
    assert open(nodes_path, encoding="utf-8").readline().strip()  # header present
    assert open(edges_path, encoding="utf-8").readline().strip()


def test_ring_size_validated():
    try:
        generate_claims_graph(ring_size=1)
    except ValueError:
        return
    raise AssertionError("ring_size=1 should raise ValueError")
