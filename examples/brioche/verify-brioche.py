"""Actual native CLI/lifecycle verification, only in a disposable public runner."""
import os,subprocess,pathlib,json,hashlib,shutil,base64,time,stat
assert os.environ.get('GITHUB_ACTIONS')=='true'
root=pathlib.Path.cwd(); checkout=root/'brioche-upstream'; runner=pathlib.Path(os.environ['RUNNER_TEMP']); work=runner/'sms-brioche-verification';assert not work.exists();work.mkdir()
env=os.environ.copy();env['BRIOCHE_DATA_DIR']=str(runner/'sms-brioche-data')
for key in ['GH_TOKEN','GITHUB_TOKEN','SOCIALMEDIASCRAPER_API_KEY']:env.pop(key,None)
env['SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS']='false';env['SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD']='0'
data=pathlib.Path(env['BRIOCHE_DATA_DIR']);assert str(data).startswith(str(runner))
def run(args,cwd=checkout,extra=None,timeout=900):
 print('NATIVE_COMMAND '+json.dumps(args),flush=True)
 r=subprocess.run(args,cwd=cwd,env=env if extra is None else extra,timeout=timeout,text=True,capture_output=True)
 print(r.stdout,flush=True);print(r.stderr,flush=True)
 if r.returncode:raise RuntimeError('Native command failed '+str(r.returncode)+': '+json.dumps(args))
 return r.stdout
version=run(['brioche','--version'],root);run(['brioche','install','--help'],root)
run(['git','clone','https://github.com/brioche-dev/brioche-packages.git',str(checkout)],root)
run(['git','checkout','66f2bc3d8f0abf2ab9a453b2ac1f603955220338'])
assert run(['git','rev-parse','HEAD']).strip()=='66f2bc3d8f0abf2ab9a453b2ac1f603955220338'
q=checkout/'packages/socialmediascraper_mcp';assert not q.exists();shutil.copytree(root/'examples/brioche/packages/socialmediascraper_mcp',q)
recipe='./packages/socialmediascraper_mcp';out=work/'output';testout=work/'test-output'
run(['brioche','check',recipe]);run(['brioche','fmt',recipe]);run(['brioche','fmt','--check',recipe])
raw=(q/'project.bri').read_bytes();print('FORMATTED_RECIPE_FILE '+json.dumps({'name':'project.bri','sha256':hashlib.sha256(raw).hexdigest(),'base64':base64.b64encode(raw).decode()}),flush=True)
run(['brioche','build',recipe,'-o',str(out),'--locked'])
run(['brioche','build',recipe+'^test','-o',str(testout),'--locked'])
stdio=(testout/'stdio.txt').read_text();integrity=(testout/'integrity.txt').read_text();print('NATIVE_RECIPE_TEST '+stdio,flush=True);print('NATIVE_RECIPE_INTEGRITY '+integrity,flush=True)
assert 'checks=18' in stdio and 'providerKeys=0 paidCalls=0' in stdio;assert 'sourceFiles=17 dependencies=8' in integrity
node=out/'brioche-run.d/recipe-0/bin/node';assert node.is_file();runtime=run([str(node),'--version'],root).strip();assert runtime.startswith('v22.')
installed=data/'installed';installed.mkdir(parents=True,exist_ok=True);assert not any(installed.iterdir());sentinel=installed/'synthetic-user-data.txt';sentinel.write_text('preserve unrelated synthetic content')
def snap():
 result={}
 for path in installed.rglob('*'):
  rel=str(path.relative_to(installed))
  if path.is_symlink():result[rel]=['symlink',os.readlink(path)]
  elif path.is_dir():result[rel]=['dir']
  else:result[rel]=['file',hashlib.sha256(path.read_bytes()).hexdigest()]
 return result
before=snap();run(['brioche','install',recipe,'--locked'])
for k,v in before.items():assert snap()[k]==v
program=installed/'bin/socialmediascraper-mcp';assert program.is_file(); installednode=installed/'brioche-run.d/recipe-0/bin/node';assert installednode.is_file()
empty=env.copy();empty['PATH']=''
installedstdio=run([str(installednode),str(q/'smoke.cjs'),str(program)],root,extra=empty,timeout=60);assert 'checks=18' in installedstdio
run([str(installednode),str(q/'integrity.cjs'),str(installed/'share/socialmediascraper-mcp')],root,extra=empty,timeout=60)
# Native manager has no uninstall command in the checked CLI; remove only newly created paths.
after=snap();new=[x for x in after if x not in before]
for rel in sorted(new,key=lambda x:x.count('/')):
 z=installed/rel
 if not z.is_symlink() and z.is_dir():z.chmod(0o755)
for rel in sorted(new,key=lambda x:x.count('/'),reverse=True):
 z=installed/rel
 if z.is_symlink() or z.is_file():z.unlink()
 elif z.is_dir():z.rmdir()
assert snap()==before and sentinel.read_text()=='preserve unrelated synthetic content'
print('OWN_INSTALLED_PATHS_REMOVED sentinelPreserved=true cacheRemoved=false nativeUninstallCommand=false',flush=True)
update=run(['brioche','run',recipe+'^liveUpdate'],timeout=300);print('NATIVE_LIVE_UPDATE '+update,flush=True)
assert 'socialmediascraper_mcp' in update and '0.1.1' in update
proof={'briocheVersion':version.strip(),'briocheBinarySHA256':hashlib.sha256(pathlib.Path(shutil.which('brioche')).read_bytes()).hexdigest(),'nodeRuntime':runtime,'platform':os.uname().machine,'upstreamBase':'66f2bc3d8f0abf2ab9a453b2ac1f603955220338','nativeBuild':True,'nativeRecipeTest':True,'nativeInstall':True,'emptyPATHInstalledStdio':True,'manualOwnInstalledPathsCleanup':True,'nativeUninstallCommand':False,'cacheRemoved':False,'liveUpdateActual':True,'uniqueMcpCases':18,'repetitionsNotNewCases':True,'integritySourceFiles':17,'dependencyVersionLicenseChecks':8,'browserCalls':0,'paidProviderModelCalls':0,'packageRegistryPublished':False}
print('BRIOCHE_NATIVE_PROOF '+json.dumps(proof,sort_keys=True),flush=True)
for f in sorted(q.iterdir()):
 if f.is_file():
  raw=f.read_bytes();assert len(raw)<65536;print('VERIFIED_RECIPE_FILE '+json.dumps({'name':f.name,'sha256':hashlib.sha256(raw).hexdigest(),'base64':base64.b64encode(raw).decode()}),flush=True)
