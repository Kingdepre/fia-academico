@echo off
setlocal
cd /d "%~dp0"
if not exist data mkdir data
if not exist data\fia-v3-backup.sql copy /Y demo-publica\fia-v3-backup.sql data\fia-v3-backup.sql >nul
if not exist data\demo-load.sql echo RUNSCRIPT FROM './data/fia-v3-backup.sql';>data\demo-load.sql
set "JAVA_CMD=java"
if defined JAVA_HOME set "JAVA_CMD=%JAVA_HOME%\bin\java.exe"
echo FIA Academico - demo local en http://127.0.0.1:18083/portal/
echo Requiere Java 21 o posterior. Si Java no es compatible, configure JAVA_HOME.
"%JAVA_CMD%" -jar target\fia-academico-1.0.0.jar --spring.profiles.active=demo --server.port=18083 --server.address=127.0.0.1
pause
