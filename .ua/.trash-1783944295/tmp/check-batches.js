const fs = require('fs');
const b = JSON.parse(fs.readFileSync('D:/MyPythonProjects_2/FIREBASE_IMAGE_LEVELS_ANALYZER - Copy (7)/.ua/intermediate/batches.json', 'utf8'));
console.log('totalBatches:', b.totalBatches);
console.log('totalFiles:', b.totalFiles);
console.log('batch sizes:', b.batches.map((bb,i) => i+': '+bb.files.length+' files').join(', '));
if (b.batches.length > 0) {
  const b0 = b.batches[0];
  console.log('sample batch[0] files:', JSON.stringify(b0.files.map(f => f.path).slice(0,5)));
  console.log('batchImportData keys:', Object.keys(b0.batchImportData||{}).length);
  console.log('neighborMap keys:', Object.keys(b0.neighborMap||{}).length);
}
