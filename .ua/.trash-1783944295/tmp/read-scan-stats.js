const fs = require('fs');
const data = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
console.log('scriptCompleted:', data.scriptCompleted);
console.log('totalFiles:', data.totalFiles);
console.log('filteredByIgnore:', data.filteredByIgnore);
console.log('estimatedComplexity:', data.estimatedComplexity);
console.log('stats:', JSON.stringify(data.stats, null, 2));
const langs = [...new Set(data.files.map(f => f.language))].sort();
console.log('languages:', JSON.stringify(langs));
// Count by category
const catCounts = {};
data.files.forEach(f => { catCounts[f.fileCategory] = (catCounts[f.fileCategory] || 0) + 1; });
console.log('categories:', JSON.stringify(catCounts));
