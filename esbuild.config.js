const esbuild = require('esbuild');

esbuild.build({
  entryPoints: ['./src/pkts/index.ts'],
  bundle: true,
  outfile: 'dist/pebble-js-app.js',
  sourcemap: true,
  platform: 'browser',
  target: 'es5', // Use es5 for iOS compatibility
  format: 'iife',
  minify: true,
  treeShaking: true
})
.catch(() => process.exit(1));
