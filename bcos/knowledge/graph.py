"""
BCOS Knowledge Graph (networkx)
================================
Represents business relationships as a directed graph.
Enables relationship reasoning: Customer → Order → Revenue → Supplier → Inventory → Cash Flow

Replaces flat dict reasoning with graph traversal — far closer to how humans think.
Uses networkx (no Neo4j needed for hackathon).
"""

import logging
from typing import Dict, List, Optional

logger = logging.getLogger("bcos.knowledge.graph")

try:
    import networkx as nx
    NX_AVAILABLE = True
except ImportError:
    NX_AVAILABLE = False
    logger.warning("[KnowledgeGraph] networkx not installed. Graph reasoning disabled.")


# ── Graph Builder ─────────────────────────────────────────────────────────────

def build_business_graph(workspace: dict):
    """
    Build a directed knowledge graph of the business from workspace state.
    
    Nodes: Business entities (Revenue, Expenses, Cash, Margin, Supplier, Customer, etc.)
    Edges: Causal / dependency relationships
    """
    if not NX_AVAILABLE:
        return None

    G = nx.DiGraph()
    rev  = workspace["current_revenue"]
    exp  = workspace["current_expenses"]
    cash = workspace["current_cash"]
    margin = workspace["current_margin"]
    kpis = workspace.get("evidence", {}).get("kpis", {})

    # ── Core Financial Nodes ──────────────────────────────────────────────────
    G.add_node("Revenue",    value=rev,    type="financial", label=f"₹{rev:,.0f}")
    G.add_node("Expenses",   value=exp,    type="financial", label=f"₹{exp:,.0f}")
    G.add_node("Profit",     value=rev-exp, type="financial", label=f"₹{rev-exp:,.0f}")
    G.add_node("Margin",     value=margin, type="kpi",       label=f"{margin:.1f}%")
    G.add_node("Cash",       value=cash,   type="financial", label=f"₹{cash:,.0f}")
    G.add_node("HealthScore",value=kpis.get("health_score", 50), type="kpi", label=f"{kpis.get('health_score', 50)}/100")

    # ── Business Entity Nodes ─────────────────────────────────────────────────
    G.add_node("Customer",   type="entity", label="Customer Base")
    G.add_node("Supplier",   type="entity", label="Supply Chain")
    G.add_node("Marketing",  type="lever",  label="Marketing Spend")
    G.add_node("Operations", type="lever",  label="Operations")
    G.add_node("Inventory",  type="lever",  label="Inventory")

    # ── Goal Nodes ────────────────────────────────────────────────────────────
    target = workspace["target_margin"]
    gap    = workspace["goal_gap"]
    G.add_node("TargetMargin", value=target, type="goal",   label=f"Target: {target}%")
    G.add_node("GoalGap",      value=gap,    type="warning", label=f"Gap: {gap:.1f}%")

    # ── Causal Edges ─────────────────────────────────────────────────────────
    G.add_edge("Customer",   "Revenue",    relation="generates",    weight=0.9)
    G.add_edge("Marketing",  "Customer",   relation="acquires",     weight=0.7)
    G.add_edge("Marketing",  "Revenue",    relation="drives",       weight=0.6)
    G.add_edge("Revenue",    "Profit",     relation="minus_expenses", weight=1.0)
    G.add_edge("Expenses",   "Profit",     relation="reduces",      weight=1.0)
    G.add_edge("Supplier",   "Expenses",   relation="contributes",  weight=0.6)
    G.add_edge("Inventory",  "Expenses",   relation="contributes",  weight=0.5)
    G.add_edge("Operations", "Expenses",   relation="contributes",  weight=0.7)
    G.add_edge("Profit",     "Margin",     relation="determines",   weight=1.0)
    G.add_edge("Profit",     "Cash",       relation="flows_into",   weight=0.8)
    G.add_edge("Margin",     "HealthScore",relation="influences",   weight=0.8)
    G.add_edge("Margin",     "GoalGap",    relation="vs_target",    weight=1.0)
    G.add_edge("GoalGap",    "TargetMargin",relation="tracks",      weight=1.0)

    # ── Hypothesis-Linked Edges ───────────────────────────────────────────────
    for hyp in workspace.get("hypotheses", []):
        domain = hyp.get("domain", "CFO")
        text   = hyp.get("hypothesis", "")[:40]
        node_id = f"Hyp:{text}"
        G.add_node(node_id, type="hypothesis", label=text, priority=hyp.get("priority", 5))

        if domain == "CFO":
            G.add_edge("Expenses", node_id, relation="causes_hypothesis")
            G.add_edge("Margin",   node_id, relation="causes_hypothesis")
        elif domain == "CMO":
            G.add_edge("Marketing", node_id, relation="causes_hypothesis")
            G.add_edge("Customer",  node_id, relation="causes_hypothesis")
        elif domain == "COO":
            G.add_edge("Operations", node_id, relation="causes_hypothesis")
            G.add_edge("Inventory",  node_id, relation="causes_hypothesis")

    return G


# ── Graph Reasoning ───────────────────────────────────────────────────────────

def find_root_causes(G, target_node: str = "GoalGap") -> List[Dict]:
    """
    Traverse the graph backwards from the target node (e.g., GoalGap)
    to find root cause chains.

    Returns a ranked list of causal paths.
    """
    if G is None or not NX_AVAILABLE:
        return []

    if target_node not in G:
        return []

    # Find all nodes that have paths leading to target_node
    try:
        ancestors = nx.ancestors(G, target_node)
    except Exception:
        return []

    paths = []
    for source in ancestors:
        try:
            path = nx.shortest_path(G, source, target_node)
            if len(path) >= 2:
                paths.append({
                    "root":        source,
                    "path":        " → ".join(path),
                    "hops":        len(path) - 1,
                    "node_types":  [G.nodes[n].get("type", "unknown") for n in path],
                })
        except nx.NetworkXNoPath:
            continue

    # Sort by shortest path (most direct causes first)
    paths.sort(key=lambda x: x["hops"])
    return paths[:8]


def impact_analysis(G, source_node: str) -> List[Dict]:
    """
    Run forward impact analysis: if we change `source_node`, what is affected?
    e.g., "If we reduce Expenses, what cascades?"
    """
    if G is None or not NX_AVAILABLE:
        return []

    if source_node not in G:
        return []

    try:
        descendants = nx.descendants(G, source_node)
    except Exception:
        return []

    impacts = []
    for node in descendants:
        try:
            path = nx.shortest_path(G, source_node, node)
            impacts.append({
                "affected_node": node,
                "path":          " → ".join(path),
                "distance":      len(path) - 1,
                "node_type":     G.nodes[node].get("type", "unknown"),
            })
        except nx.NetworkXNoPath:
            continue

    impacts.sort(key=lambda x: x["distance"])
    return impacts[:6]


def get_graph_insights(workspace: dict) -> Dict:
    """
    Build graph and extract key insights for the pipeline.
    """
    G = build_business_graph(workspace)
    if G is None:
        return {"available": False, "error": "networkx not installed"}

    root_causes   = find_root_causes(G, "GoalGap")
    margin_impact = impact_analysis(G, "Marketing")

    # Find most connected nodes (hubs)
    try:
        centrality = nx.degree_centrality(G)
        top_hubs   = sorted(centrality.items(), key=lambda x: -x[1])[:3]
        hub_names  = [h[0] for h in top_hubs]
    except Exception:
        hub_names = ["Revenue", "Expenses", "Margin"]

    return {
        "available":       True,
        "node_count":      G.number_of_nodes(),
        "edge_count":      G.number_of_edges(),
        "root_cause_chains": root_causes,
        "marketing_impact":  margin_impact,
        "key_hubs":          hub_names,
        "insight": (
            f"Knowledge Graph has {G.number_of_nodes()} business entities and "
            f"{G.number_of_edges()} causal relationships. "
            f"Key leverage points: {', '.join(hub_names)}. "
            + (f"Primary root cause chain: {root_causes[0]['path']}." if root_causes else "")
        ),
        "graph_object":    G,  # Passed to UI for visualisation
    }


def get_graph_for_plotly(G) -> Dict:
    """
    Convert networkx graph to Plotly-compatible node/edge data.
    """
    if G is None or not NX_AVAILABLE:
        return {"nodes": [], "edges": []}

    # Assign positions using spring layout
    try:
        pos = nx.spring_layout(G, seed=42, k=2.0)
    except Exception:
        return {"nodes": [], "edges": []}

    node_colors = {
        "financial":  "#38bdf8",
        "kpi":        "#34d399",
        "entity":     "#c084fc",
        "lever":      "#fbbf24",
        "goal":       "#fb923c",
        "warning":    "#f87171",
        "hypothesis": "#94a3b8",
    }

    nodes = []
    for node, data in G.nodes(data=True):
        x, y = pos.get(node, (0, 0))
        nodes.append({
            "id":    node,
            "label": data.get("label", node),
            "type":  data.get("type", "unknown"),
            "color": node_colors.get(data.get("type", "unknown"), "#64748b"),
            "x":     float(x),
            "y":     float(y),
            "value": data.get("value", 0),
        })

    edges = []
    for u, v, data in G.edges(data=True):
        x0, y0 = pos.get(u, (0, 0))
        x1, y1 = pos.get(v, (0, 0))
        edges.append({
            "from":     u,
            "to":       v,
            "relation": data.get("relation", ""),
            "x0": float(x0), "y0": float(y0),
            "x1": float(x1), "y1": float(y1),
        })

    return {"nodes": nodes, "edges": edges}
