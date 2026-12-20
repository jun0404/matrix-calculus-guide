#!/usr/bin/env node
/* Render every formula of the given chapters with the same KaTeX version and macros as the page, and fail on any
   formula that KaTeX cannot parse. The page itself renders with throwOnError: false, which would show the broken
   source in red to the reader, so this check has to be run before a chapter is published.

     npm install katex@0.19.1          (once, anywhere on NODE_PATH; node_modules is not committed)
     node tools/katex-check.js ID [ID...]      (all chapters when no id is given)
*/
'use strict';
const fs = require('fs');
const path = require('path');
const katex = require('katex');

const root = path.dirname(__dirname);
const page = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
const m = page.match(/<script id="guide-data" type="application\/json">([\s\S]*?)<\/script>/);
const MACROS = JSON.parse(m[1]).macros;

let ids = process.argv.slice(2);
if (!ids.length) ids = fs.readdirSync(path.join(root, 'ch')).filter(f => f.endsWith('.json')).map(f => f.slice(0, -5)).sort();

let total = 0, bad = 0;
for (const id of ids) {
  const ch = JSON.parse(fs.readFileSync(path.join(root, 'ch', id + '.json'), 'utf8'));
  ch.blocks.forEach((b, bi) => {
    b.c.forEach(tok => {
      if (typeof tok === 'string') return;
      total++;
      try {
        katex.renderToString(tok[0], { displayMode: tok[1] === 1, throwOnError: true, output: 'html', macros: Object.assign({}, MACROS), strict: false });
      } catch (e) {
        bad++;
        console.log('FAIL ' + id + ' block ' + bi + ': ' + String(e.message).split('\n')[0] + '\n     ' + tok[0].slice(0, 160));
      }
    });
  });
}
console.log('katex ' + katex.version + ': ' + total + ' formulas in ' + ids.length + ' chapter(s), ' + bad + ' failed');
process.exit(bad ? 1 : 0);
