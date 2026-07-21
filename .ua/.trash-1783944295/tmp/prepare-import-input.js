const fs = require('fs');
const scanResult = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const input = {
  projectRoot: process.argv[3],
  files: scanResult.files.map(f => ({ path: f.path, language: f.language, fileCategory: f.fileCategory }))
};
fs.writeFileSync(process.argv[4], JSON.stringify(input, null, 2));
console.log('Written input to', process.argv[4]);
