"""Record candidate file hashes; membership is not a rights clearance."""
import hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];ignored={'.git','.venv','__pycache__','outputs'}
files=[]
for p in sorted(R.rglob('*')):
 if p.is_symlink():raise ValueError('symlink not allowed: '+str(p))
 if not p.is_file() or p.name in ('RELEASE_FILES.json','.DS_Store') or any(x in ignored for x in p.relative_to(R).parts):continue
 b=p.read_bytes();files.append({'path':str(p.relative_to(R)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
(R/'RELEASE_FILES.json').write_text(json.dumps({'status':'CODE_WITH_AUTHORIZED_PAPER_FIGURES','files':files},indent=2)+'\n')
print('Recorded',len(files),'files; release permissions are not implied')
