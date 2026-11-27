"""Verifica balance, contratos y reproducción de artefactos en dos ejecuciones."""
import contextlib, io, json, tempfile, hashlib
from pathlib import Path
from pipeline import run, ROOT
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
with tempfile.TemporaryDirectory() as tmp:
    a=Path(tmp)/'a'; b=Path(tmp)/'b'
    with contextlib.redirect_stdout(io.StringIO()):
        m=run(True,output=a);run(True,output=b)
    q=m['calidad']
    assert q['cursos_api']==q['excluidos']+q['duplicados_entre_versiones']+q['cursos_modelados']
    assert sum(g['cursos'] for g in m['grupos'])==q['cursos_modelados']
    assert -1<=m['seleccion']['silhouette']<=1
    files=sorted(p.name for p in a.iterdir() if p.name!='entorno.json')
    for name in files: assert digest(a/name)==digest(b/name),name
    evidence={'estado':'OK','artefactos_identicos':files,'sha256_evaluacion':digest(a/'05_evaluacion.json'),'comprobaciones':['integridad snapshot','balance de preparación','tamaño de grupos','rango silhouette','doble ejecución offline idéntica']}
    (ROOT/'resultados'/'verificacion.json').write_text(json.dumps(evidence,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(evidence,indent=2,ensure_ascii=False))
