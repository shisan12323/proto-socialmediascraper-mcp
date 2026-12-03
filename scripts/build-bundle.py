import pathlib,json,hashlib,urllib.request,tarfile,subprocess,os,shutil,shlex
D=pathlib.Path.cwd();work=pathlib.Path(os.environ['RUNNER_TEMP'])/'sms-proto-bundle';work.mkdir();dist=work/'distfiles';dist.mkdir();app=work/'socialmediascraper-mcp';app.mkdir();plan=json.loads((D/'distfiles-plan.json').read_text())
for x in plan:
 with urllib.request.urlopen(x['url'],timeout=60) as r:b=r.read()
 assert hashlib.sha256(b).hexdigest()==x['sha256'];(dist/x['name']).write_bytes(b)
expected={}
with tarfile.open(dist/'socialmediascraper-mcp-0.1.1.tgz') as t:
 for m in t.getmembers():
  if not m.isfile():continue
  n=m.name.removeprefix('package/');assert n!=m.name and '..' not in pathlib.PurePosixPath(n).parts
  b=t.extractfile(m).read();expected[n]=hashlib.sha256(b).hexdigest();f=app/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
assert len(expected)==13
(work/'original-hashes.json').write_text(json.dumps(expected))
for n in ['npm-shrinkwrap.json','smoke.cjs']:shutil.copy2(dist/n,app/n)
shutil.copy2(app/'npm-shrinkwrap.json',app/'package-lock.json');shutil.copy2(D/'launcher.cjs',app/'launcher.cjs')
for n in ['userconfig','globalconfig']:(work/n).write_text('')
env={**os.environ,'NPM_CONFIG_USERCONFIG':str(work/'userconfig'),'NPM_CONFIG_GLOBALCONFIG':str(work/'globalconfig'),'NPM_CONFIG_CACHE':str(work/'cache'),'NODE_AUTH_TOKEN':'','NPM_TOKEN':'','SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS':'false','SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD':'0'}
for x in plan[3:]:subprocess.run(['npm','cache','add','--offline','--ignore-scripts',str(dist/x['name'])],env=env,cwd=app,check=True,timeout=60)
subprocess.run(['npm','ci','--offline','--omit=dev','--ignore-scripts','--no-audit','--no-fund'],env=env,cwd=app,check=True,timeout=120)
subprocess.run(['node',str(D/'scripts/verify-installed.cjs'),str(app),str(work/'original-hashes.json')],env=env,check=True)
wrapper=work/'check-launcher';wrapper.write_text('#!/bin/sh\nexec '+shlex.quote(shutil.which('node'))+' '+shlex.quote(str(app/'launcher.cjs'))+' "$@"\n');wrapper.chmod(0o755)
subprocess.run(['node',str(app/'smoke.cjs'),str(wrapper)],env=env,check=True,timeout=60)
out=D/'bundle-assets';out.mkdir();target=out/'socialmediascraper-mcp-0.1.1-proto-linux-x64.tar.gz'
subprocess.run(['tar','--sort=name','--mtime=@0','--owner=0','--group=0','--numeric-owner','-czf',str(target),'-C',str(work),'socialmediascraper-mcp'],check=True)
(out/'SHA256SUMS').write_text(hashlib.sha256(target.read_bytes()).hexdigest()+'  '+target.name+'\n')
(out/'original-hashes.json').write_text(json.dumps(expected,indent=2)+'\n')
proof={'toolArchiveVersion':'0.1.1','protocolServerInfoVersion':'0.1.0','original13Hashes':expected,'productionDependencies':8,'lockSHA256':hashlib.sha256((app/'npm-shrinkwrap.json').read_bytes()).hexdigest(),'lockAliasEquality':(app/'npm-shrinkwrap.json').read_bytes()==(app/'package-lock.json').read_bytes(),'bundleSHA256':hashlib.sha256(target.read_bytes()).hexdigest(),'bundleBytes':target.stat().st_size,'node':subprocess.check_output(['node','--version'],text=True).strip(),'npm':subprocess.check_output(['npm','--version'],text=True).strip(),'actualBundleLauncherMCP18':True,'prototypeRuntimeVerified':False,'providerCalls':0}
(out/'bundle-proof.json').write_text(json.dumps(proof,indent=2)+'\n');print('PROTO_BUNDLE_BUILD_HASH13_DEPS8_LICENSE_LOCK_MCP18_OK '+json.dumps(proof))
