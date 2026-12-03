"""Original MIT packaging recipe. Cloud-only; preserves fixed client and Node licenses."""
import pathlib,os,json,hashlib,urllib.request,tarfile,io,subprocess,re,math
HERE=pathlib.Path(__file__).resolve().parent;M=json.loads((HERE/'manifest.json').read_text());T=pathlib.Path(os.environ['SMS_DEB_DIR']);ROOT=T/'package';APP=ROOT/'usr/lib/socialmediascraper-mcp/app';RUN=ROOT/'usr/lib/socialmediascraper-mcp/runtime';DOC=ROOT/'usr/share/doc/socialmediascraper-mcp';OUT=T/'out'
def sha(b):return hashlib.sha256(b).hexdigest()
def fetch(url,size,digest):
 with urllib.request.urlopen(url,timeout=120) as r:b=r.read(size+1)
 if len(b)!=size or sha(b)!=digest:raise RuntimeError('Fixed public download size/SHA mismatch')
 return b
def verify_app(app):
 c=M['bundle']
 for name,h in {**c['original13Hashes'],**c['extraHashes']}.items():
  if sha((app/name).read_bytes())!=h:raise RuntimeError('Original file changed: '+name)
 for name,(version,license) in c['dependencies'].items():
  p=app/'node_modules'/name;d=json.loads((p/'package.json').read_text())
  if (d['version'],d['license'])!=(version,license):raise RuntimeError('Dependency metadata mismatch '+name)
  if not any(re.match('licen[cs]e',f.name,re.I) and f.is_file() and f.stat().st_size for f in p.iterdir()):raise RuntimeError('Missing dependency license '+name)
if __name__=='__main__':
 if os.environ.get('GITHUB_ACTIONS')!='true':raise RuntimeError('Cloud CI builder only; no local installation')
 if T.exists():raise RuntimeError('Task directory already exists; do not replace unknown build')
 T.mkdir();APP.mkdir(parents=True);RUN.mkdir();DOC.mkdir(parents=True);OUT.mkdir()
 c=M['bundle'];data=fetch(c['bundleURL'],c['bundleBytes'],c['bundleSHA256']);tf=tarfile.open(fileobj=io.BytesIO(data),mode='r:gz')
 for m in tf.getmembers():
  parts=pathlib.PurePosixPath(m.name).parts
  if not parts or parts[0]!='socialmediascraper-mcp' or '..' in parts or m.name.startswith('/') or not(m.isdir() or m.isfile()):raise RuntimeError('Unsafe fixed bundle member')
  dest=APP.joinpath(*parts[1:])
  if m.isdir():dest.mkdir(parents=True,exist_ok=True)
  else:dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(tf.extractfile(m).read());dest.chmod(m.mode&0o755)
 verify_app(APP)
 node=fetch(M['nodeUrl'],M['nodeBytes'],M['nodeSha256']);nt=tarfile.open(fileobj=io.BytesIO(node),mode='r:xz');prefix='node-'+M['nodeVersion']+'-linux-x64/'
 for source,dest in [('bin/node',RUN/'node'),('LICENSE',DOC/'Node-LICENSE')]:
  member=nt.getmember(prefix+source)
  if not member.isfile():raise RuntimeError('Expected regular official runtime member')
  dest.write_bytes(nt.extractfile(member).read())
 (RUN/'node').chmod(0o755)
 (ROOT/'usr/bin').mkdir(parents=True)
 wrapper=ROOT/'usr/bin/socialmediascraper-mcp';wrapper.write_text('#!/bin/sh\nunset NODE_OPTIONS\nexport SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS="${SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS:-false}"\nexport SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD="${SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD:-0}"\nexec /usr/lib/socialmediascraper-mcp/runtime/node /usr/lib/socialmediascraper-mcp/app/launcher.cjs "$@"\n');wrapper.chmod(0o755)
 (DOC/'README.md').write_bytes((HERE/'README.md').read_bytes())
 license_text=['Original client license (unchanged):\n'+(APP/'LICENSE').read_text(),'\nOfficial bundled Node runtime license, including its third-party notices: see Node-LICENSE (copied unchanged).\n']
 for name,(version,license) in c['dependencies'].items():
  dep=APP/'node_modules'/name;license_text.append('\n'+name+' '+version+' ('+license+')\n')
  for f in dep.iterdir():
   if re.match('licen[cs]e',f.name,re.I) and f.is_file():license_text.append(f.read_text(errors='replace'))
 (DOC/'copyright').write_text('\n'.join(license_text))
 # Derive the real ELF shared-library dependency set; do not fabricate a nodejs provider.
 (T/'debian').mkdir();(T/'debian/control').write_text('Source: socialmediascraper-mcp\nSection: devel\nPriority: optional\nMaintainer: '+M['maintainer']+'\n\nPackage: socialmediascraper-mcp\nArchitecture: amd64\nDescription: stdio MCP adapter with fixed local Node runtime\n')
 dep=subprocess.check_output(['dpkg-shlibdeps','-O',str(RUN/'node')],cwd=T,text=True).strip();assert dep.startswith('shlibs:Depends=');deps=dep.split('=',1)[1]
 control=ROOT/'DEBIAN';control.mkdir();size=sum(math.ceil(f.stat().st_size/1024) for f in ROOT.rglob('*') if f.is_file())
 (control/'control').write_text('Package: '+M['packageName']+'\nVersion: '+M['packageVersion']+'\nArchitecture: amd64\nSection: devel\nPriority: optional\nMaintainer: '+M['maintainer']+'\nDepends: '+deps+'\nInstalled-Size: '+str(size)+'\nHomepage: '+M['homepage']+'\nDescription: SocialMediaScraper stdio MCP adapter with local Node runtime\n Unchanged MIT client and dated offline operation catalog. Paid data execution\n is off by default; the independent data service requires separate account,\n key, prepaid credits and explicit opt-in. No credentials or data credits included.\n')
 epoch=int(subprocess.check_output(['git','show','-s','--format=%ct',os.environ['GITHUB_SHA']],text=True).strip());os.environ['SOURCE_DATE_EPOCH']=str(epoch)
 for f in ROOT.rglob('*'):os.utime(f,(epoch,epoch))
 name=M['packageName']+'_'+M['packageVersion']+'_amd64.deb';deb=OUT/name
 subprocess.run(['dpkg-deb','--root-owner-group','-Zxz','-z6','--build',str(ROOT),str(deb)],check=True)
 digest=sha(deb.read_bytes());(OUT/(name+'.sha256')).write_text(digest+'  '+name+'\n')
 proof={'sourceCommit':os.environ['GITHUB_SHA'],'clientArchiveVersion':'0.1.1','serverInfoVersion':'0.1.0','packageVersion':M['packageVersion'],'architecture':'amd64','nodeVersion':M['nodeVersion'],'nodeOrigin':M['nodeUrl'],'nodeArchiveSha256':M['nodeSha256'],'embeddedNodeSha256':sha((RUN/'node').read_bytes()),'nodeLicenseSha256':sha((DOC/'Node-LICENSE').read_bytes()),'bundleSha256':c['bundleSHA256'],'derivedSharedDependencies':deps,'debFilename':name,'debBytes':deb.stat().st_size,'debSha256':digest,'sourceDateEpoch':epoch,'reproducibilityIndependentlyVerified':False,'gpgPackageSignatureVerified':False,'original13AndExtraHashesAndEightLicenseMetadataVerified':True,'nativeRuntimeVerified':False,'published':False}
 (T/'build-proof.json').write_text(json.dumps(proof,indent=2)+'\n');print('DEBIAN_BUILD '+json.dumps(proof),flush=True)
