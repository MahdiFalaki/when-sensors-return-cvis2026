"""Check the candidate allowlist, byte identities and bounded privacy patterns."""
import hashlib,json,re,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
manifest=json.loads((R/'RELEASE_FILES.json').read_text())
ignored={'.git','.venv','__pycache__','outputs'}
# Only the two author-approved, exact manuscript figure images are exempt.
approved_figures={'figures/figure1-protocol.png': '3c3e21b8133a25e88805e3f653f0abf6c44151eb07bd62f27275461908991904', 'figures/figure2c-recovery.png': '42482c16064fdcbab18591a26f75c40202a85d64128fc78ce840cdf435e526f4'}
actual={str(p.relative_to(R)) for p in R.rglob('*') if p.is_file() and not any(x in ignored for x in p.relative_to(R).parts) and p.name not in ('RELEASE_FILES.json','.DS_Store')}
expected={x['path'] for x in manifest['files']};errors=[]
if actual!=expected:errors.append('allowlist differs: extra='+str(sorted(actual-expected))+' missing='+str(sorted(expected-actual)))
patterns=[re.compile(x) for x in [rb'/' + rb'Volumes' + rb'/',rb'/' + rb'Users' + rb'/',rb'/' + rb'private' + rb'/',rb'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}',rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',rb'\bAKIA[0-9A-Z]{16}\b',rb'\b(?:ghp_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{40,})\b',rb'\bsk-(?:proj-)?[A-Za-z0-9_-]{24,}\b']]
for item in manifest['files']:
 p=R/item['path']
 if p.is_symlink() or not p.is_file():errors.append('invalid file '+item['path']);continue
 b=p.read_bytes()
 if hashlib.sha256(b).hexdigest()!=item['sha256']:errors.append('hash mismatch '+item['path'])
 if item['path'] in approved_figures:
  if hashlib.sha256(b).hexdigest()!=approved_figures[item['path']] or not b.startswith(bytes.fromhex('89504e470d0a1a0a')):errors.append('unapproved figure bytes '+item['path'])
 else:
  if any(rx.search(b) for rx in patterns):errors.append('private path or credential pattern '+item['path'])
  if p.suffix.lower() in {'.npz','.npy','.pt','.pth','.ckpt','.tar','.zip','.pdf','.jpg','.jpeg','.png'}:errors.append('excluded asset '+item['path'])
print('Checked',len(manifest['files']),'candidate files;',len(errors),'issues')
for e in errors:print('ERROR:',e)
if errors:sys.exit(1)
