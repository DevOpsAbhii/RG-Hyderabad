#!/usr/bin/env node
const { Resvg } = require('@resvg/resvg-js');
const fs = require('fs');
const [,, inFile, outFile, scale] = process.argv;
const svg = fs.readFileSync(inFile, 'utf8');
const resvg = new Resvg(svg, {
  fitTo: scale ? { mode: 'width', value: parseInt(scale, 10) } : { mode: 'original' },
  background: 'rgba(0,0,0,0)',
});
const png = resvg.render().asPng();
fs.writeFileSync(outFile, png);
console.log('wrote', outFile, png.length, 'bytes');
