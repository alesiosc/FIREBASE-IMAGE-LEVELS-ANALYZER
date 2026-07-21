const fs = require('fs');

const graph = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const scanResult = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));

const issues = [];
const warnings = [];

// Check basic structure
if (!Array.isArray(graph.nodes)) issues.push('graph.nodes is not an array');
if (!Array.isArray(graph.edges)) issues.push('graph.edges is not an array');

const nodeIds = new Set();
const seen = new Map();

// Validate nodes
graph.nodes.forEach((n, i) => {
  if (!n.id) { issues.push(`Node[${i}] missing id`); return; }
  if (!n.type) warnings.push(`Node[${i}] '${n.id}' missing type`);
  if (!n.name) warnings.push(`Node[${i}] '${n.id}' missing name`);
  if (!n.summary) warnings.push(`Node[${i}] '${n.id}' missing summary`);
  if (seen.has(n.id)) issues.push(`Duplicate node ID '${n.id}' at indices ${seen.get(n.id)} and ${i}`);
  else seen.set(n.id, i);
  nodeIds.add(n.id);
});

// Validate edges
graph.edges.forEach((e, i) => {
  if (!e.source) issues.push(`Edge[${i}] missing source`);
  if (!e.target) issues.push(`Edge[${i}] missing target`);
  if (!e.type) issues.push(`Edge[${i}] missing type`);
  if (e.source && !nodeIds.has(e.source)) issues.push(`Edge[${i}] source '${e.source}' not found in nodes`);
  if (e.target && !nodeIds.has(e.target)) issues.push(`Edge[${i}] target '${e.target}' not found in nodes`);
});

// Check for dangling edges
const edgeRefs = new Set();
graph.edges.forEach(e => { edgeRefs.add(e.source); edgeRefs.add(e.target); });
const orphans = graph.nodes.filter(n => !edgeRefs.has(n.id));
if (orphans.length > 0) {
  warnings.push(`${orphans.length} orphan nodes (no edges): ${orphans.slice(0,5).map(n=>n.id).join(', ')}${orphans.length>5 ? '...' : ''}`);
}

// Check file-level nodes have corresponding files in scan
const fileNodeIds = graph.nodes.filter(n => n.type === 'file' || n.type === 'config' || n.type === 'document' || n.type === 'script');
const scanPaths = new Set(scanResult.files.map(f => f.path));

const missingFromScan = fileNodeIds.filter(n => {
  const fp = n.filePath || (n.id.startsWith('file:') ? n.id.slice(5) : null);
  return fp && !scanPaths.has(fp);
});
if (missingFromScan.length > 0) {
  warnings.push(`${missingFromScan.length} file nodes not in scan inventory (backup copies?): ${missingFromScan.slice(0,3).map(n=>n.id).join(', ')}...`);
}

// Stats
const typeCounts = {};
graph.nodes.forEach(n => { typeCounts[n.type] = (typeCounts[n.type]||0)+1; });
const edgeTypeCounts = {};
graph.edges.forEach(e => { edgeTypeCounts[e.type] = (edgeTypeCounts[e.type]||0)+1; });

const stats = {
  totalNodes: graph.nodes.length,
  totalEdges: graph.edges.length,
  nodeTypes: typeCounts,
  edgeTypes: edgeTypeCounts,
  orphans: orphans.length
};

const review = { issues, warnings, stats, passed: issues.length === 0 };
fs.writeFileSync(process.argv[4], JSON.stringify(review, null, 2));
console.log('Issues:', issues.length);
console.log('Warnings:', warnings.length);
console.log('Stats:', JSON.stringify(stats, null, 2));
