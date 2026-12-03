// Original MIT verification of the actual vfox-installed artifact.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const root = process.argv[2];
const expected = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
const pkg = JSON.parse(fs.readFileSync(path.join(root, 'package.json')));
assert.equal(pkg.name, 'socialmediascraper-mcp');
assert.equal(pkg.version, '0.1.1');
assert.equal(pkg.license, 'MIT');
for (const [file, sha] of Object.entries(expected)) {
  assert.equal(crypto.createHash('sha256').update(fs.readFileSync(path.join(root, file))).digest('hex'), sha, `Original source differs: ${file}`);
}
const lockBytes = fs.readFileSync(path.join(root, 'npm-shrinkwrap.json'));
assert.equal(crypto.createHash('sha256').update(lockBytes).digest('hex'), '3668fd9e3a8b40dd516329dcb7929032765f7bdc87f00fb51d0c372895a0997f');
assert.ok(fs.readFileSync(path.join(root, "package-lock.json")).equals(lockBytes));
const lock = JSON.parse(lockBytes);
let count = 0;
for (const [name, info] of Object.entries(lock.packages)) {
  if (!name || info.dev) continue;
  const dependency = path.join(root, name);
  const metadata = JSON.parse(fs.readFileSync(path.join(dependency, 'package.json')));
  assert.equal(metadata.version, info.version);
  assert.equal(metadata.license, info.license);
  assert.ok(fs.readdirSync(dependency).some(file => /^(license|licence|copying)(\..*)?$/i.test(file)), `Bundled license text missing: ${name}`);
  count++;
}
assert.equal(count, 8);
console.log(`VFOX_INSTALLED_SOURCE_LOCK_OK originalFiles=${Object.keys(expected).length} dependencies=${count} licenseTexts=${count} node=${process.version} arch=${process.arch}`);
