"""Only after real native checks: append three new assets; never overwrite old release data."""
import os,pathlib,json,subprocess,hashlib,urllib.request
from build import M,T,OUT
REPO='shisan12323/proto-socialmediascraper-mcp';TAG='v0.1.1';OLD={'bundle-proof.json':'sha256:0acc40c19f091462d695036fe849a6792f8191f0778a5eed1117c58cc83b1b87','original-hashes.json':'sha256:c18ac734ea85e507141ce9fc071dcd7a3e71b0f615ca3f40ab629016bb92f834','SHA256SUMS':'sha256:1c2c50bf7a6344beac9c738dfdbc7d23b337f22d68f1886ffa4a3c9fab5d8949','socialmediascraper-mcp-0.1.1-proto-linux-x64.tar.gz':'sha256:d3c9416421430b08efc1021b1fad5f8aa619a71c19704fde6d068b75203e9495'}
assert os.environ.get('GITHUB_ACTIONS')=='true' and os.environ['GITHUB_REPOSITORY']==REPO and os.environ['GITHUB_ACTOR']=='shisan12323'
def api(path):return json.loads(subprocess.check_output(['gh','api',path],text=True))
def release():
 r=api('repos/'+REPO+'/releases/tags/'+TAG);assert r['id']==467564620 and r['draft'] is False
 assets={a['name']:a for a in r['assets']};assert all(assets[n]['digest']==h for n,h in OLD.items());return assets
assert api('repos/'+REPO)['full_name']==REPO
proofFile=OUT/('debian-'+M['packageVersion']+'-native-proof.json');proof=json.loads(proofFile.read_text());assert proof['nativeRuntimeVerified'] and proof['originalMcpAssertions']==18 and proof['providerCalls']==0 and proof['paidCalls']==0 and proof['sourceCommit']==os.environ['GITHUB_SHA']
name=proof['debFilename'];files=[proofFile,OUT/(name+'.sha256'),OUT/name];before=release();assert not any(f.name in before for f in files),'Existing/partial result: inspect it, do not repeat uploads'
print('DEBIAN_PUBLISH_INTENT '+json.dumps({'repo':REPO,'release':TAG,'source':os.environ['GITHUB_SHA'],'newAssets':[f.name for f in files],'oldAssetsProtected':list(OLD),'replaceOrClobber':False}),flush=True)
for f in files:
 release();subprocess.run(['gh','release','upload',TAG,str(f),'--repo',REPO],check=True)
after=release();items=[]
for f in files:
 a=after[f.name];h=hashlib.sha256(f.read_bytes()).hexdigest();assert a['digest']=='sha256:'+h and a['size']==f.stat().st_size;items.append({'name':f.name,'id':a['id'],'bytes':a['size'],'sha256':h,'url':a['browser_download_url']})
# No Cookie/Authorization is supplied to this ordinary public download; never log its signed redirect URL.
a=after[name]
with urllib.request.urlopen(a['browser_download_url'],timeout=120) as r:b=r.read(a['size']+1);status=r.status
assert status==200 and len(b)==a['size'] and hashlib.sha256(b).hexdigest()==proof['debSha256']
print('DEBIAN_RELEASE_PUBLISHED '+json.dumps({'repo':REPO,'release':TAG,'assets':items,'originalFourAssetsDigestUnchanged':True,'publicAnonymousDebDownloadStatus':status,'publicAnonymousDebShaVerified':True,'replacedOldAssets':False,'debianArchiveAccepted':False,'newPublicationHost':False,'providerCalls':0,'modelCalls':0,'paidCalls':0,'browserCalls':0}),flush=True)
