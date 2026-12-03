"""Actual local .deb apt/dpkg lifecycle and unchanged original MCP self-test. Cloud only."""
import pathlib,os,subprocess,json,hashlib,tarfile,io,stat
from build import M,T,OUT,sha,verify_app
P=pathlib.Path('/usr/lib/socialmediascraper-mcp');DOC=pathlib.Path('/usr/share/doc/socialmediascraper-mcp');BIN=pathlib.Path('/usr/bin/socialmediascraper-mcp');proof=json.loads((T/'build-proof.json').read_text());deb=OUT/proof['debFilename'];checks=[]
assert os.geteuid()==0 and os.environ.get('GITHUB_ACTIONS')=='true', 'Cloud CI root namespace only; not a workstation installer'
def check(n,v):
 if not v:raise AssertionError(n)
 checks.append(n);print('DEBIAN_CHECK '+n,flush=True)
check('real empty Linux network namespace',set(l.split(':',1)[0].strip() for l in pathlib.Path('/proc/net/dev').read_text().splitlines()[2:])=={'lo'})
check('actual amd64 dpkg host',subprocess.check_output(['dpkg','--print-architecture'],text=True).strip()=='amd64')
check('built local deb matches recorded SHA256',sha(deb.read_bytes())==proof['debSha256'])
fields=subprocess.check_output(['dpkg-deb','-f',str(deb),'Package','Version','Architecture','Homepage'],text=True)
check('native dpkg metadata matches package and website',all(x in fields for x in ['socialmediascraper-mcp','0.1.1-1','amd64','https://socialmediascraper.org/']))
control=subprocess.check_output(['dpkg-deb','--ctrl-tarfile',str(deb)]);names={m.name.lstrip('./') for m in tarfile.open(fileobj=io.BytesIO(control)).getmembers() if m.isfile()}
check('no maintainer scripts or configuration-file hooks',names=={'control'})
check('no unknown preexisting install paths overwritten',not BIN.exists() and not P.exists() and not DOC.exists())
install=subprocess.run(['apt-get','--no-download','-y','install',str(deb)],text=True,capture_output=True);print(install.stdout);print(install.stderr);install.check_returncode()
check('actual offline apt installs local package',subprocess.check_output(['dpkg-query','-W','-f=${Status}',M['packageName']],text=True)=='install ok installed')
check('actual installed wrapper and runtime executable',BIN.is_file() and os.access(BIN,os.X_OK) and os.access(P/'runtime/node',os.X_OK))
check('actual private Node runtime version',subprocess.check_output([str(P/'runtime/node'),'--version'],text=True).strip()==M['nodeVersion'])
check('installed embedded Node binary and full license bytes unchanged',sha((P/'runtime/node').read_bytes())==proof['embeddedNodeSha256'] and sha((DOC/'Node-LICENSE').read_bytes())==proof['nodeLicenseSha256'])
verify_app(P/'app');check('installed original files locks and eight dependency/license metadata unchanged',True)
check('package payload has no setuid/setgid files',all(not(f.stat().st_mode&(stat.S_ISUID|stat.S_ISGID)) for f in P.rglob('*')))
# PATH intentionally has no node or external commands; installed wrapper uses its private Node.
empty=T/'empty-path';empty.mkdir();userenv=['runuser','-u','runner','--','env','-i','PATH='+str(empty),'LANG=C.UTF-8','SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false','SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0']
uid=int(subprocess.check_output(userenv+[str(P/'runtime/node'),'-p','process.getuid()'],text=True));check('actual MCP process user is nonroot',uid>0)
p=subprocess.run(userenv+[str(P/'runtime/node'),str(P/'app/smoke.cjs'),str(BIN)],text=True,capture_output=True,timeout=90)
if p.returncode:print(p.stderr[-6000:],flush=True);raise AssertionError('Installed nonroot original MCP smoke failed')
print(p.stdout,flush=True);check('installed stdio original18 pass without any PATH Node','HOMEBREW_MCP_PREVIEW_OK checks=18' in p.stdout)
remove=subprocess.run(['apt-get','--no-download','-y','remove',M['packageName']],text=True,capture_output=True);print(remove.stdout);print(remove.stderr);remove.check_returncode()
s=subprocess.run(['dpkg-query','-W','-f=${Status}',M['packageName']],text=True,capture_output=True)
check('native apt removal leaves no installed package',s.returncode!=0 or s.stdout!='install ok installed')
check('native removal deletes own wrapper runtime app and docs',not BIN.exists() and not P.exists() and not DOC.exists())
proof.pop('published',None)
proof.update(publicationScope='Pre-upload native verification; actual publication result is recorded separately by publish.py',nativeRuntimeVerified=True,aptInstallWarnings=install.stderr,aptRemoveWarnings=remove.stderr,nativeChecks=checks,integrationCheckpointCount=len(checks),originalMcpAssertions=18,sameOriginal18NotAdditionalUniqueIntegrationCount=True,networkNamespaceVerified=True,nonrootUid=uid,noSystemNodeRequiredVerified=True,providerCalls=0,modelCalls=0,paidCalls=0,browserCalls=0,publicRunUrl='https://github.com/'+os.environ['SMS_REPOSITORY']+'/actions/runs/'+os.environ['SMS_RUN_ID'],hostScope='Ubuntu24.04 Linuxamd64 only; no IDE/hosted OAuth/other OS test',published=False)
(OUT/('debian-'+M['packageVersion']+'-native-proof.json')).write_text(json.dumps(proof,indent=2)+'\n');print('DEBIAN_NATIVE_VERIFIED '+json.dumps(proof),flush=True)
