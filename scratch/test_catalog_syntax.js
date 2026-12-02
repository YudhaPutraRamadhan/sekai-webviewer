const fs = require('fs');
const code = fs.readFileSync('scratch/all_characters_expression_catalog.js', 'utf8');
const fn = new Function(code + "\nreturn characterExpressionCatalog;");
const cat = fn();
console.log("Catalog valid JS! Total keys:", Object.keys(cat).length);
for (const [k, v] of Object.entries(cat)) {
  console.log(`- ${k}: ${Object.keys(v.eyes).length} eyes, ${Object.keys(v.mouths).length} mouths`);
}
