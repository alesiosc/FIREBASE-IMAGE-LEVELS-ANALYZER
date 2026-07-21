#!/usr/bin/env python3
"""Extract file-level node info and edges from assembled graph for Phase 4."""
import json

with open('.ua/intermediate/assembled-graph.json') as f:
    g = json.load(f)

# File-level nodes
file_types = {'file','config','document','service','pipeline','table','schema','resource','endpoint'}
file_nodes = [n for n in g['nodes'] if n['type'] in file_types]
import_edges = [e for e in g['edges'] if e.get('type') == 'imports']

print(f"TOTAL_NODES={len(g['nodes'])}")
print(f"FILE_NODES={len(file_nodes)}")
print(f"TOTAL_EDGES={len(g['edges'])}")
print(f"IMPORT_EDGES={len(import_edges)}")
print()

# Print file-level nodes for architecture analysis
print("=== FILE-LEVEL NODES ===")
for n in sorted(file_nodes, key=lambda x: x.get('filePath','')):
    fp = n.get('filePath','')
    t = n['type']
    tags = ','.join(n.get('tags',[]))
    summary = n.get('summary','')[:100]
    print(f"  [{t}] {fp}")
print()

# Print all edges
print("=== ALL EDGES ===")
for e in g['edges']:
    print(f"  {e['source']} --[{e['type']}]--> {e['target']}")
print()

# Print directory hierarchy for layers
dirs = set()
for n in file_nodes:
    fp = n.get('filePath','')
    parts = fp.split('/')
    for i in range(1, len(parts)):
        dirs.add('/'.join(parts[:i]))

print("=== DIRECTORIES ===")
for d in sorted(dirs):
    print(f"  {d}/")
