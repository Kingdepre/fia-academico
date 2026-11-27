"""Pruebas HTTP de solo lectura. No requiere dependencias externas."""
import json, urllib.request, urllib.error
from pathlib import Path
base='http://127.0.0.1:18083'
results=[]
for route in ['/actuator/health','/api/v1/planes','/api/v1/cursos','/api/v1/cursos/resumen?planId=37','/v3/api-docs']:
    with urllib.request.urlopen(base+route,timeout=60) as r:
        obj=json.load(r); assert r.status==200
        if 'resumen?' in route: assert obj['cursos']==72 and obj['creditos']==207
        if route=='/v3/api-docs': assert '/api/v1/cursos' in obj['paths']
        results.append({'ruta':route,'http':r.status,'registros':len(obj) if isinstance(obj,list) else None})
try:
    urllib.request.urlopen(base+'/api/v1/estudiantes',timeout=30)
    raise AssertionError('La ruta protegida permitió acceso anónimo')
except urllib.error.HTTPError as e:
    assert e.code==401;results.append({'ruta':'/api/v1/estudiantes','http':401,'prueba':'acceso anónimo rechazado'})
dest=Path(__file__).resolve().parent/'resultados'/'pruebas_http.json'
dest.write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(dest.read_text(encoding='utf-8'))
