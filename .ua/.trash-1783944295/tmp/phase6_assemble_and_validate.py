#!/usr/bin/env python3
"""Assemble full KnowledgeGraph JSON and run Phase 6 validation."""
import json
import os
import datetime

PROJECT_ROOT = "D:\\MyPythonProjects_2\\FIREBASE_IMAGE_LEVELS_ANALYZER - Copy (7)"
UA_DIR = os.path.join(PROJECT_ROOT, ".ua")

# Read all pieces
with open(os.path.join(UA_DIR, "intermediate", "assembled-graph.json")) as f:
    assembled = json.load(f)

with open(os.path.join(UA_DIR, "intermediate", "layers.json")) as f:
    layers = json.load(f)

with open(os.path.join(UA_DIR, "intermediate", "tour.json")) as f:
    tour = json.load(f)

with open(os.path.join(UA_DIR, "intermediate", "scan-result.json")) as f:
    scan = json.load(f)

# Build the full KnowledgeGraph
graph = {
    "version": "1.0.0",
    "project": {
        "name": scan.get("name", "firebase-image-levels-analyzer"),
        "languages": scan.get("languages", []),
        "frameworks": scan.get("frameworks", []),
        "description": scan.get("description", "A tool to analyze trading chart images and extract price levels"),
        "analyzedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "gitCommitHash": "045c6dfa86818fecf739b38ff46b33b18045ef5e"
    },
    "nodes": assembled["nodes"],
    "edges": assembled["edges"],
    "layers": layers,
    "tour": tour
}

# Write the assembled graph for validation
output_path = os.path.join(UA_DIR, "intermediate", "assembled-graph.json")
with open(output_path, "w") as f:
    json.dump(graph, f, indent=2)

print(f"Full graph assembled:")
print(f"  Nodes: {len(graph['nodes'])}")
print(f"  Edges: {len(graph['edges'])}")
print(f"  Layers: {len(graph['layers'])}")
print(f"  Tour steps: {len(graph['tour'])}")
print(f"Written to: {output_path}")

# Run inline validation
print("\n=== INLINE VALIDATION ===")
issues = []
warnings = []
node_ids = set()
seen = {}

# Validate nodes
for i, n in enumerate(graph["nodes"]):
    if not n.get("id"):
        issues.append(f"Node[{i}] missing id")
        continue
    if not n.get("type"):
        issues.append(f"Node[{i}] '{n['id']}' missing type")
    if not n.get("name"):
        issues.append(f"Node[{i}] '{n['id']}' missing name")
    if not n.get("summary"):
        issues.append(f"Node[{i}] '{n['id']}' missing summary")
    if not n.get("tags") or not len(n.get("tags", [])):
        issues.append(f"Node[{i}] '{n['id']}' missing tags")
    if n["id"] in seen:
        issues.append(f"Duplicate node ID '{n['id']}' at indices {seen[n['id']]} and {i}")
    else:
        seen[n["id"]] = i
    node_ids.add(n["id"])

# Validate edges
for i, e in enumerate(graph["edges"]):
    if e.get("source") not in node_ids:
        issues.append(f"Edge[{i}] source '{e.get('source')}' not found")
    if e.get("target") not in node_ids:
        issues.append(f"Edge[{i}] target '{e.get('target')}' not found")

# Validate layers
file_level_types = {"file", "config", "document", "service", "pipeline", "table", "schema", "resource", "endpoint"}
file_nodes = {n["id"] for n in graph["nodes"] if n["type"] in file_level_types}

if not isinstance(graph.get("layers"), list):
    issues.append("graph.layers is not an array")
else:
    assigned = {}
    for layer in graph["layers"]:
        if not isinstance(layer, dict):
            issues.append("Layer element is not an object")
            continue
        for field in ("id", "name", "description", "nodeIds"):
            if field not in layer:
                issues.append(f"Layer '{layer.get('id', 'unknown')}' missing field '{field}'")
        for nid in layer.get("nodeIds", []):
            if nid not in node_ids:
                issues.append(f"Layer '{layer.get('id')}' refs missing node '{nid}'")
            if nid in assigned:
                issues.append(f"Node '{nid}' appears in multiple layers")
            assigned[nid] = layer.get("id")
    for nid in file_nodes:
        if nid not in assigned:
            issues.append(f"File node '{nid}' not in any layer")

# Validate tour
if not isinstance(graph.get("tour"), list):
    if graph.get("tour") is not None:
        warnings.append("graph.tour is not an array")
else:
    for i, step in enumerate(graph["tour"]):
        if not isinstance(step, dict):
            issues.append(f"Tour step[{i}] is not an object")
            continue
        for field in ("order", "title", "description", "nodeIds"):
            if field not in step:
                issues.append(f"Tour step[{i}] missing field '{field}'")
        for nid in step.get("nodeIds", []):
            if nid not in node_ids:
                issues.append(f"Tour step[{i}] refs missing node '{nid}'")

# Check orphan nodes
endpoint_nodes = {e.get("source") for e in graph["edges"]} | {e.get("target") for e in graph["edges"]}
orphans = [n["id"] for n in graph["nodes"] if n["id"] not in endpoint_nodes]
if len(orphans) > 0:
    orphan_sample = orphans[:5]
    warnings.append(f"{len(orphans)} orphan nodes (no edges): {', '.join(orphan_sample)}...")

# Stats
stats = {
    "totalNodes": len(graph["nodes"]),
    "totalEdges": len(graph["edges"]),
    "totalLayers": len(graph["layers"]),
    "tourSteps": len(graph["tour"]),
    "nodeTypes": {},
    "edgeTypes": {}
}
for n in graph["nodes"]:
    t = n.get("type", "unknown")
    stats["nodeTypes"][t] = stats["nodeTypes"].get(t, 0) + 1
for e in graph["edges"]:
    t = e.get("type", "unknown")
    stats["edgeTypes"][t] = stats["edgeTypes"].get(t, 0) + 1

review = {
    "issues": issues,
    "warnings": warnings,
    "stats": stats,
    "passed": len(issues) == 0
}

review_path = os.path.join(UA_DIR, "intermediate", "review.json")
with open(review_path, "w") as f:
    json.dump(review, f, indent=2)

print(f"\nValidation results:")
print(f"  Issues: {len(issues)}")
print(f"  Warnings: {len(warnings)}")
print(f"  Passed: {review['passed']}")

if issues:
    print("\n  Issues:")
    for iss in issues:
        print(f"    - {iss}")
if warnings:
    print("\n  Warnings:")
    for w in warnings:
        print(f"    - {w}")

print(f"\nStats: {json.dumps(stats, indent=2)}")
