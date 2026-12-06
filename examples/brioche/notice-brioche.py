"""Independent native cross-distro quality checks, not extra feature or publication counts."""
import os,pathlib,subprocess,json,hashlib,shutil
assert os.environ.get('GITHUB_ACTIONS')=='true'
root=pathlib.Path.cwd();runner=pathlib.Path(os.environ['RUNNER_TEMP']);work=runner/'sms-brioche-portable';assert not work.exists();work.mkdir();repo=work/'source';out=work/'package';env=os.environ.copy()
for key in ['GH_TOKEN','GITHUB_TOKEN','SOCIALMEDIASCRAPER_API_KEY']:env.pop(key,None)
env['BRIOCHE_DATA_DIR']=str(runner/'sms-brioche-quality-data');env['SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS']='false';env['SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD']='0'
def run(args,cwd=root,timeout=900):
 print('QUALITY_COMMAND '+json.dumps(args),flush=True)
 r=subprocess.run(args,cwd=cwd,env=env,capture_output=True,text=True,timeout=timeout);print(r.stdout,flush=True);print(r.stderr,flush=True)
 if r.returncode:raise RuntimeError(str(r.returncode)+': '+json.dumps(args))
 return r.stdout
binary=pathlib.Path(shutil.which('brioche'));digest=hashlib.sha256(binary.read_bytes()).hexdigest();assert digest=='3f394c11e366ea39a5a04bf04783c38fd962f1d466d77ee1e6d8660051eff5ea','Brioche nightly changed; do not call this the same-tool QA'
assert shutil.which('docker');run(['brioche','--version']);run(['git','clone','https://github.com/shisan12323/brioche-packages.git',str(repo)]);run(['git','checkout','942d3e71a2447566a50e3e43f072b74d4671a940'],repo)
q=repo/'packages/socialmediascraper_mcp';expected=json.loads((root/'examples/brioche/verified-package-files.json').read_text())
for name,sha in expected.items():assert hashlib.sha256((q/name).read_bytes()).hexdigest()==sha,name
run(['brioche','build','./packages/socialmediascraper_mcp','-o',str(out),'--locked'],repo)

notice=out/'brioche-run.d/recipe-0/LICENSE';raw=notice.read_bytes();assert len(raw)==145485;assert hashlib.sha256(raw).hexdigest()=='c738ae413cf561f174e34f6961f8ca458aae2369a73640dda6234c629b98bcc4'
node=out/'brioche-run.d/recipe-0/bin/node';version=run([str(node),'--version']).strip();assert version=='v22.23.4'
print('BRIOCHE_NODE_NOTICE '+json.dumps({'proposedSource':'942d3e71a2447566a50e3e43f072b74d4671a940','nodeVersion':version,'licenceBytes':len(raw),'licenceSha256':hashlib.sha256(raw).hexdigest(),'sourceReference':'https://raw.githubusercontent.com/nodejs/node/v22.23.4/LICENSE','noticeVerbatim':True,'nativeBriocheBuild':True,'sameProposedFiveFilesExact':True,'extraMcpTests':0,'newUpstreamRequests':0,'paidProviderModelCalls':0,'browserCalls':0},sort_keys=True),flush=True)
