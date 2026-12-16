"""
Graph Topological Network Analyzer (pure Python + Brandes Betweenness Centrality):
Computes Degree, Weighted Strength, Betweenness Centrality, Closeness Centrality,
Clustering Coefficient, and Shortest Paths to Mitochondrial Core Transporters & Hubs.
"""

from collections import deque
from literature_knowledge import MITO_CORE_PANEL

CORE_GENES = {p["gene"] for p in MITO_CORE_PANEL}


def compute_network_topology(nodes_meta: dict, edges: list) -> dict:
    """
    nodes_meta: {gene: {"category": ..., "badge": ..., "is_input": bool, ...}}
    edges: [{"source": A, "target": B, "combined_score": 0.9, ...}]
    """
    nodes = sorted(set(nodes_meta.keys()) | {e["source"] for e in edges} | {e["target"] for e in edges})
    adj = {n: {} for n in nodes}
    for e in edges:
        u, v = e["source"], e["target"]
        if u == v:
            continue
        w = float(e.get("combined_score", 0.5))
        if v not in adj[u] or w > adj[u][v]:
            adj[u][v] = w
            adj[v][u] = w

    n_nodes = len(nodes)
    n_edges = sum(len(nbrs) for nbrs in adj.values()) // 2
    density = round((2.0 * n_edges) / (n_nodes * (n_nodes - 1)), 4) if n_nodes > 1 else 0.0

    # Brandes betweenness centrality
    betweenness = {n: 0.0 for n in nodes}
    closeness = {n: 0.0 for n in nodes}
    shortest_to_core = {}

    for s in nodes:
        S = []
        P = {w: [] for w in nodes}
        sigma = {w: 0.0 for w in nodes}
        sigma[s] = 1.0
        dist = {w: -1 for w in nodes}
        dist[s] = 0
        Q = deque([s])
        while Q:
            v = Q.popleft()
            S.append(v)
            for w in adj[v]:
                if dist[w] < 0:
                    Q.append(w)
                    dist[w] = dist[v] + 1
                if dist[w] == dist[v] + 1:
                    sigma[w] += sigma[v]
                    P[w].append(v)

        # Closeness & shortest path to mito core
        reachable = [d for d in dist.values() if d > 0]
        if reachable:
            closeness[s] = round((len(reachable) / sum(reachable)) * (len(reachable) / max(1, n_nodes - 1)), 4)

        core_dists = [(g, dist[g]) for g in CORE_GENES if g in dist and dist[g] >= 0 and g != s]
        if core_dists:
            best_g, best_d = min(core_dists, key=lambda x: x[1])
            shortest_to_core[s] = {"nearest_core": best_g, "hops": best_d}
        else:
            shortest_to_core[s] = {"nearest_core": None, "hops": None}

        delta = {w: 0.0 for w in nodes}
        while S:
            w = S.pop()
            for v in P[w]:
                if sigma[w] > 0:
                    delta[v] += (sigma[v] / sigma[w]) * (1.0 + delta[w])
            if w != s:
                betweenness[w] += delta[w]

    norm = ((n_nodes - 1) * (n_nodes - 2)) if n_nodes > 2 else 1.0
    node_metrics = []
    clustering_sum = 0.0

    for u in nodes:
        nbrs = list(adj[u].keys())
        k = len(nbrs)
        weighted_deg = round(sum(adj[u].values()), 3)
        # Local clustering coefficient
        cc = 0.0
        if k >= 2:
            links = 0
            for i in range(k):
                for j in range(i + 1, k):
                    if nbrs[j] in adj[nbrs[i]]:
                        links += 1
            cc = round((2.0 * links) / (k * (k - 1)), 4)
        clustering_sum += cc
        bc = round(betweenness[u] / norm, 4)

        meta = nodes_meta.get(u, {})
        role = "Core Mito Hub" if u in CORE_GENES else ("Bottleneck / Bridge" if bc >= 0.06 else ("Hub Node" if k >= 5 else "Peripheral"))
        node_metrics.append({
            "gene": u,
            "degree": k,
            "weighted_degree": weighted_deg,
            "betweenness_centrality": bc,
            "closeness_centrality": closeness[u],
            "clustering_coefficient": cc,
            "nearest_mito_core": shortest_to_core[u]["nearest_core"],
            "hops_to_core": shortest_to_core[u]["hops"],
            "topology_role": role,
            "is_core": u in CORE_GENES,
            "is_input": meta.get("is_input", False),
            "badge": meta.get("badge", "canonical" if u in CORE_GENES else "non_canonical"),
            "category": meta.get("category", "Mitochondrial Core Hub" if u in CORE_GENES else "Query Protein"),
        })

    node_metrics.sort(key=lambda x: (-x["betweenness_centrality"], -x["degree"]))
    avg_cc = round(clustering_sum / max(1, n_nodes), 4)

    return {
        "summary": {
            "total_nodes": n_nodes,
            "total_edges": n_edges,
            "network_density": density,
            "avg_clustering_coefficient": avg_cc,
            "top_hub": node_metrics[0]["gene"] if node_metrics else None,
        },
        "nodes": node_metrics,
        "edges": edges,
    }
