// Original MIT launch guard; the unchanged client is loaded in the same process.
'use strict';
if(process.platform!=='linux'||process.arch!=='x64')throw new Error('This proto bundle was verified only for Linux x64');
if(Number(process.versions.node.split('.')[0])<20)throw new Error('Existing Node>=20 required; Node is not bundled');
import('./src/cli.js').catch(error=>{console.error(error);process.exitCode=1;});
