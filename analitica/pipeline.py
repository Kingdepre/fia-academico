"""CRISP-DM: perfiles curriculares exploratorios a partir de la API real de FIA."""
import argparse, csv, hashlib, json, platform, unicodedata, urllib.request
from pathlib import Path
import numpy as np
import sklearn
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, adjusted_rand_score
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent
SEED = 42
def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True)+'\n', encoding='utf-8')
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def normal(s): return ' '.join(unicodedata.normalize('NFKC',s).casefold().split())

def run(offline=False, base='http://127.0.0.1:18083', output=None):
    data=ROOT/'data'; out=Path(output) if output else ROOT/'resultados'
    out.mkdir(parents=True,exist_ok=True)
    if not offline:
        for resource in ('planes','cursos'):
            url=base.rstrip('/')+'/api/v1/'+resource
            with urllib.request.urlopen(url,timeout=60) as response:
                rows=json.load(response)
                if response.status != 200 or not isinstance(rows,list): raise ValueError('Respuesta API inválida')
            save(data/(resource+'.json'), rows)
        save(data/'manifest.json',{'endpoints':['/api/v1/planes','/api/v1/cursos'], 'sha256':{n:sha(data/n) for n in ('planes.json','cursos.json')},'origen':'API de FIA Académico, perfil demo H2. Incluye catálogo importado y registros de demostración.'})
    manifest=json.loads((data/'manifest.json').read_text(encoding='utf-8'))
    for name,digest in manifest['sha256'].items():
        if sha(data/name)!=digest: raise ValueError('Integridad SHA-256 incorrecta: '+name)
    raw=json.loads((data/'cursos.json').read_text(encoding='utf-8'))
    plans=json.loads((data/'planes.json').read_text(encoding='utf-8'))
    valid_ids={p['id'] for p in plans}; clean=[]; excluded=[]; seen=set(); duplicates=0
    for row in sorted(raw,key=lambda x:x['id']):
        reason=None
        if row.get('planId') not in valid_ids: reason='plan inexistente'
        elif not row.get('source') or not row['source'].lower().endswith('.pdf'): reason='sin fuente curricular PDF'
        elif any(not isinstance(row.get(k),(int,float)) for k in ('credits','ht','hp')): reason='dato numérico ausente'
        elif not (0<row['credits']<=12 and 0<=row['ht']<=16 and 0<=row['hp']<=16 and row['ht']+row['hp']>0): reason='horas ambiguas o valores fuera del rango conservador'
        if reason:
            excluded.append({'id':row['id'],'motivo':reason});continue
        key=(normal(row['school']),normal(row['name']),row['credits'],row['ht'],row['hp'])
        if key in seen: duplicates+=1;continue
        seen.add(key)
        clean.append({'id':row['id'],'escuela':row['school'],'curso':row['name'],'creditos':row['credits'],'ht':row['ht'],'hp':row['hp'],'proporcion_practica':round(row['hp']/(row['ht']+row['hp']),8)})
    if len(clean)<20: raise ValueError('Datos insuficientes para evaluar agrupamientos')
    X=np.array([[r['creditos'],r['proporcion_practica']] for r in clean]); scaler=StandardScaler(); Z=scaler.fit_transform(X)
    models={}; scores=[]
    for k in (2,3,4,5):
        m=KMeans(n_clusters=k,random_state=SEED,n_init=20,max_iter=300).fit(Z); models[k]=m
        scores.append({'k':k,'silhouette':round(float(silhouette_score(Z,m.labels_)),6),'inercia':round(float(m.inertia_),6)})
    best=max(scores,key=lambda r:r['silhouette']); model=models[best['k']]
    stability=[]
    for seed in (7,21,84):
        other=KMeans(n_clusters=best['k'],random_state=seed,n_init=20,max_iter=300).fit(Z)
        stability.append({'semilla':seed,'ARI':round(float(adjusted_rand_score(model.labels_,other.labels_)),6)})
    groups=[]
    for label in range(best['k']):
        mask=model.labels_==label
        groups.append({'grupo':label+1,'cursos':int(mask.sum()),'creditos_medios':round(float(X[mask,0].mean()),3),'proporcion_practica_media':round(float(X[mask,1].mean()),3)})
    for r,label in zip(clean,model.labels_): r['grupo']=int(label)+1
    with (out/'cursos_preparados.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(clean[0]));writer.writeheader();writer.writerows(clean)
    quality={'planes':len(plans),'cursos_api':len(raw),'excluidos':len(excluded),'duplicados_entre_versiones':duplicates,'cursos_modelados':len(clean),'motivos_exclusion':{reason:sum(r['motivo']==reason for r in excluded) for reason in sorted({r['motivo'] for r in excluded})}}
    save(out/'01_negocio.json',{'pregunta':'¿Qué perfiles curriculares agrupan cursos similares por créditos y proporción de horas prácticas?','uso':'Exploración para revisión académica. No asigna docentes ni predice rendimiento.','criterio':'Comparar k=2..5 por silhouette y revisar estabilidad ARI entre semillas. No demuestra utilidad institucional.'})
    save(out/'02_datos.json',quality)
    save(out/'03_preparacion.json',{'variables':['creditos','hp/(ht+hp)'],'escalado':'StandardScaler','deduplicacion':'escuela + nombre normalizado + créditos + HT + HP','rango_conservador':'0<=HT,HP<=16, HT+HP>0. Se excluyen magnitudes ambiguas, sin convertirlas a semanas.','excluidos':excluded})
    save(out/'04_modelado.json',{'algoritmo':'KMeans','semilla':SEED,'n_init':20,'max_iter':300,'candidatos':scores,'k_elegido':best['k'],'scaler_mean':scaler.mean_.tolist(),'scaler_scale':scaler.scale_.tolist(),'centros_estandarizados':model.cluster_centers_.tolist()})
    metrics={'calidad':quality,'seleccion':best,'candidatos':scores,'estabilidad':stability,'grupos':groups,'alcance':'Evaluación interna exploratoria sobre el mismo catálogo, sin etiquetas ni test predictivo. Silhouette no es accuracy. Validación por especialistas pendiente.'}
    save(out/'05_evaluacion.json',metrics)
    save(out/'06_despliegue.json',{'ejecucion':'python analitica/pipeline.py --offline','salida':'analitica/resultados/informe.html','modo':'reporte local reproducible','actualizar':'python analitica/pipeline.py --base-url http://127.0.0.1:18083','monitoreo':'Revisar cambios de catálogo, exclusiones, silhouette y tamaños de grupos antes de usar los resultados.'})
    save(out/'entorno.json',{'python':platform.python_version(),'numpy':np.__version__,'scikit-learn':sklearn.__version__})
    import html
    rows=''.join('<tr>'+''.join('<td>'+html.escape(str(v))+'</td>' for v in g.values())+'</tr>' for g in groups)
    score_rows=''.join(f"<tr><td>{r['k']}</td><td>{r['silhouette']}</td><td>{r['inercia']}</td></tr>" for r in scores)
    report=f'''<!doctype html><html lang="es"><meta charset="utf-8"><title>FIA Académico · CRISP-DM</title><style>body{{font:18px system-ui;color:#173448;background:#f3f6f8;margin:45px auto;max-width:1120px}}h1{{font-size:42px}}h2{{margin-top:32px}}table{{border-collapse:collapse;width:100%;background:white}}th,td{{padding:13px;border-bottom:1px solid #d8e1e8;text-align:left}}.lead{{font-size:23px}}small{{color:#536573}}</style><h1>FIA Académico · Análisis curricular</h1><p class="lead">Perfiles de cursos por créditos y proporción de horas prácticas</p><p>API REST propia · CRISP-DM · Semilla 42</p><h2>Datos y preparación</h2><p>{len(raw):,} cursos de la API · {len(plans)} planes · {len(clean)} perfiles únicos modelados</p><p>{len(excluded)} registros excluidos · {duplicates} duplicados entre versiones eliminados</p><p>Filtro conservador: HT y HP entre 0 y 16. No se convierten horas ambiguas.</p><h2>Evaluación de K-means</h2><table><tr><th>k</th><th>Silhouette</th><th>Inercia</th></tr>{score_rows}</table><p>Selección: k={best['k']} · Silhouette={best['silhouette']:.4f} · ARI mínimo={min(s['ARI'] for s in stability):.4f}</p><h2>Perfiles obtenidos</h2><table><tr><th>Grupo</th><th>Cursos</th><th>Créditos medios</th><th>Proporción práctica media</th></tr>{rows}</table><p><strong>Alcance:</strong> agrupamiento exploratorio del catálogo. No predice notas, deserción o demanda. La utilidad académica requiere revisión de especialistas.</p><small>Fuente: snapshot de /api/v1/cursos y /api/v1/planes. Integridad SHA-256 verificada por el pipeline.</small></html>'''
    (out/'informe.html').write_text(report,encoding='utf-8')
    print(json.dumps(metrics,ensure_ascii=False,indent=2))
    return metrics
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--offline',action='store_true');p.add_argument('--base-url',default='http://127.0.0.1:18083');p.add_argument('--output');a=p.parse_args();run(a.offline,a.base_url,a.output)
