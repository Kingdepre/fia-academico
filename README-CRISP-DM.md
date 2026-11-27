# FIA Académico: APIs y CRISP-DM

Portal de planes, carga académica, matrícula y pagos, con análisis curricular reproducible.

## Ejecución rápida del ZIP

1. Instalar OpenJDK 21 o posterior y comprobar `java -version`.
2. Extraer el ZIP completo. Ejecutar `iniciar-entrega.cmd` desde la carpeta del proyecto.
3. Abrir http://127.0.0.1:18083/portal/ y entrar con `admin` / `AdminFia2026!` (solo demo local).
4. Abrir http://127.0.0.1:18083/swagger-ui/index.html en otra pestaña (Ctrl+T).
5. En `GET /api/v1/cursos/resumen`, pulsar Try it out, indicar `planId=37` y Execute. Debe responder 200, 72 cursos y 207 créditos con la base entregada.

El JAR incluye Angular compilado. No hace falta Node ni Oracle para esta demo H2. El lanzador restaura `demo-publica/fia-v3-backup.sql` únicamente si no existe una base local. Las cuentas de estudiantes de esa semilla son ficticias. No sobrescribe los cambios de una sesión anterior.

## Despliegue público de demostración en Render

El archivo `Dockerfile` prepara el JAR y la semilla pública ficticia para Render. La ruta desplegada utiliza una base H2 persistente bajo `/var/data`; en Render debe añadirse un persistent disk montado exactamente en `/var/data`. Los discos requieren un servicio pagado. La imagen conecta al puerto `PORT` y escucha en `0.0.0.0`. No se recomienda publicar la demo con una clave conocida ni usarla para información real.

1. Crea un repositorio vacío en GitHub y sube el contenido de esta carpeta, incluida `Dockerfile`. Como `.gitignore` excluye `target/`, incluye el JAR para construir la imagen:

   ```powershell
   git add .
   git add -f target/fia-academico-1.0.0.jar
   git commit -m "Preparar FIA Academico para Render"
   git push -u origin main
   ```

2. En Render, elige **New > Web Service**, conecta el repositorio y selecciona **Docker**. Mantén `Dockerfile` como ruta y configura una instancia con disco persistente.
3. En la sección **Disks**, agrega un disco con mount path `/var/data`; sin él la base local no conservará cambios después del reinicio.
4. En **Environment** define `ADMIN_PASSWORD` con una contraseña nueva, privada y robusta. Nunca publiques la clave de la demo local.
5. Despliega y espera el estado **Live**. Abre `https://<servicio>.onrender.com/portal/` y `https://<servicio>.onrender.com/swagger-ui/index.html`.

La primera visita a una instancia gratuita puede tardar porque el servicio entra en reposo; el sistema completo con almacenamiento persistente requiere verificar los costos vigentes de Render. Los servicios gratuitos no admiten discos persistentes. La base local H2 es apropiada para una exposición, no para producción institucional. Para uso real migra y valida PostgreSQL/Oracle, copias de seguridad, autenticación SSO, secretos, roles y privacidad antes de permitir datos personales.

## Repetir CRISP-DM

Instalar Python 3.12. Ejecutar `replicar-analisis.cmd`. La primera instalación requiere Internet. Después de instalar dependencias, el análisis offline no requiere servidor ni Internet.

Comandos equivalentes en PowerShell desde la raíz:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r analitica/requirements-lock.txt
$env:OMP_NUM_THREADS='1'
.\.venv\Scripts\python.exe analitica/pipeline.py --offline
.\.venv\Scripts\python.exe analitica/verificar.py
Start-Process analitica/resultados/informe.html
```

Con FIA en ejecución, refrescar el snapshot y probar HTTP:

```powershell
.\.venv\Scripts\python.exe analitica/pipeline.py --base-url http://127.0.0.1:18083
.\.venv\Scripts\python.exe analitica/probar_api.py
```

Refrescar reemplaza el snapshot analítico con el catálogo actual. Guardar una copia antes si se desea conservar las cifras de la presentación. `probar_api.py` comprueba las cifras del plan 37 de la semilla entregada.

## Resultados comprobados

- API: 39 planes, 2642 cursos.
- Preparación: 9 exclusiones, 1867 repeticiones entre versiones, 766 perfiles únicos.
- Variables: créditos y HP/(HT+HP), estandarizadas.
- K-means: k de 2 a 5, semilla 42, 20 inicializaciones.
- Mejor opción ensayada: k=5, silhouette 0.739648. ARI mínimo entre semillas: 0.987539.
- Ocho artefactos idénticos en dos ejecuciones offline dentro del mismo entorno.

Es un agrupamiento exploratorio. No predice notas, demanda, deserción ni desempeño docente. Silhouette no es accuracy. Se necesita revisión académica antes de usar los perfiles para tomar decisiones. El valor k=5 es el mejor del rango ensayado, no un óptimo universal.

## Seis fases

1. Negocio: identificar perfiles de cursos para orientar una revisión curricular.
2. Datos: consumir la API REST propia y guardar JSON con SHA-256.
3. Preparación: validar relaciones, excluir magnitudes horarias ambiguas, eliminar repeticiones y estandarizar.
4. Modelado: comparar K-means con k=2,3,4,5.
5. Evaluación: silhouette, estabilidad ARI y revisión de tamaños y centroides.
6. Despliegue: reporte HTML, CSV por curso, JSON por fase y comandos para repetir y actualizar.

Cada fase tiene su archivo `analitica/resultados/01_...json` hasta `06_...json`.

## Sistema libre y alcance

Código propio con licencia MIT, incluido el módulo analítico. Demo con OpenJDK, Spring Boot, Angular, H2, Python y scikit-learn. Los PDF curriculares y documentos de terceros conservan sus derechos y no quedan relicenciados. Oracle es una integración opcional y no forma parte de la ruta libre de demostración. Los pagos son registros y revisión administrativa, sin conexión bancaria ni comprobante tributario.

## GitHub y construcción desde el código

El usuario publicará su repositorio. Esta entrega no afirma que exista una publicación.

1. Crear el repositorio y subir el código, `analitica/`, `demo-publica/`, `docs/`, `evidencias/` y los scripts. `.gitignore` excluye `data/`, `.venv/`, `target/` y `node_modules/`.
2. El JAR del ZIP puede adjuntarse a una Release. No se sube automáticamente por `.gitignore`.
3. Desde un clon: instalar JDK 21+ y Maven 3.9, ejecutar `mvn test` y `mvn package`, después `iniciar-entrega.cmd`.
4. El frontend compilado está en `src/main/resources/static/portal/`. Si se modifica, consultar el README original, ejecutar `npm ci` con Node compatible con Angular 22, `publicar-angular.ps1` y recompilar Maven.
5. Añadir la presentación PPTX entregada al repositorio o Release junto con la guía PDF.

La reconstrucción Maven completa no se ha repetido en esta revisión. Se verificó el JAR suministrado, la API, Swagger, la navegación del portal y el módulo analítico nuevo. Las pruebas históricas del proyecto original no se presentan como ejecuciones nuevas.

## Solución de problemas

- Java 8: configurar JAVA_HOME a OpenJDK 21+ y abrir una nueva terminal.
- Puerto 18083 ocupado: detener la otra demo o cambiar el puerto y `--base-url`.
- Falta el JAR después de clonar: ejecutar `mvn package` o descargarlo de la Release que publique el autor.
- Error SHA-256: restaurar juntos los JSON y el manifiesto, o refrescar desde la API. No editar el manifiesto para esconder cambios.
- Cambian los números: usar la semilla y el snapshot entregados, sin refrescarlos.
- Oracle/Keycloak: son rutas opcionales con requisitos propios. La demo comprobada usa H2 y sesión local.

## Referencias técnicas

- https://scikit-learn.org/stable/modules/generated/sklearn.metrics.silhouette_score.html
- https://scikit-learn.org/stable/modules/generated/sklearn.cluster.KMeans.html
- Referencias de estructura suministradas: Juliaca Clima, PsicoMedix y TiendaSmart. Sus métricas no se atribuyen a FIA.
