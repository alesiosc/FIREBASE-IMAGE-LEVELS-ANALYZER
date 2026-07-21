const fs = require('fs');

const scanResult = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const importMapResult = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
const pkg = JSON.parse(fs.readFileSync(process.argv[4], 'utf8'));

// Build scan result with all fields the pipeline expects
const finalResult = {
  scriptCompleted: true,
  name: pkg.name || "firebase-image-levels-analyzer",
  rawDescription: pkg.description || "A tool to analyze trading chart images and extract price levels",
  description: pkg.description || "A tool to analyze trading chart images and extract price levels",
  languages: ["python", "javascript", "markdown", "yaml", "css", "html", "batch", "powershell", "json"],
  frameworks: ["fastapi", "react"],
  readmeHead: "No README.md found in project root",
  files: scanResult.files,
  totalFiles: scanResult.totalFiles,
  filteredByIgnore: scanResult.filteredByIgnore,
  estimatedComplexity: scanResult.estimatedComplexity,
  stats: scanResult.stats,
  importMap: importMapResult.importMap || {}
};

fs.writeFileSync(process.argv[5], JSON.stringify(finalResult, null, 2));
console.log('Final scan result written.');
console.log('Name:', finalResult.name);
console.log('Files:', finalResult.totalFiles);
console.log('Import map entries:', Object.keys(finalResult.importMap).length);
