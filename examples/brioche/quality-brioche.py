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
node='/package/brioche-run.d/recipe-0/bin/node';program='/package/bin/socialmediascraper-mcp';results=[]
for image in ['alpine:3.23','nixos/nix:latest']:
 run(['docker','pull',image]);meta=json.loads(run(['docker','image','inspect',image,'--format','{{json .RepoDigests}}']).strip());print('QUALITY_IMAGE '+json.dumps({'image':image,'digests':meta}),flush=True)
 prefix=['docker','run','--rm','--network','none','--read-only','--cap-drop','ALL','--security-opt','no-new-privileges','--user','1001:1001','--tmpfs','/tmp:rw,exec,nosuid,nodev,size=256m','-e','PATH=','-e','SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false','-e','SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0','-v',str(out)+':/package:ro','-v',str(q)+':/tests:ro','--entrypoint',node,image]
 info=json.loads(run(prefix+['-e',"if(process.getuid()!==1001)throw Error('nonroot required'); console.log(JSON.stringify({uid:process.getuid(),gid:process.getgid(),node:process.version,platform:process.platform,arch:process.arch}))"],timeout=90).strip());assert info['uid']==1001 and info['node']=='v22.23.4'
 stdio=run(prefix+['/tests/smoke.cjs',program],timeout=90);assert 'HOMEBREW_MCP_PREVIEW_OK checks=18' in stdio and 'providerKeys=0 paidCalls=0' in stdio
 integrity=run(prefix+['/tests/integrity.cjs','/package/share/socialmediascraper-mcp'],timeout=90);assert 'BUNDLE_INTEGRITY_OK sourceFiles=17 dependencies=8' in integrity
 results.append({'image':image,'digests':meta,'runtime':info,'stdioChecks':18,'integritySourceFiles':17,'dependencyNotices':8,'network':'none','readOnly':True,'capabilitiesDropped':'ALL','noNewPrivileges':True,'hostNodeNeeded':False})
print('BRIOCHE_PORTABLE_QUALITY '+json.dumps({'source':'942d3e71a2447566a50e3e43f072b74d4671a940','briocheBinarySHA256':digest,'results':results,'uniqueMcpCases':18,'repetitionsNotExtraCases':True,'providerModelPaidCalls':0,'browserCalls':0,'newPackageOrUpstreamRequests':0,'officialIndexPublished':False},sort_keys=True),flush=True)
