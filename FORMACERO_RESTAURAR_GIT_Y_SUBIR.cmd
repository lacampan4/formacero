@echo off
setlocal EnableExtensions
title FORMACERO - Restaurar Git y subir cambios

echo ============================================
echo   FORMACERO - RESTAURAR GIT Y SUBIR CAMBIOS
echo ============================================
echo.

REM Verificar que este CMD se ejecute en la raiz real de FORMACERO.
if not exist "backend\" (
    echo ERROR: No encuentro la carpeta backend.
    echo.
    echo Abre la carpeta principal del proyecto FORMACERO
    echo que contiene backend, frontend y panorama.
    echo Copia este CMD alli y ejecutalo nuevamente.
    pause
    exit /b 1
)

if not exist "frontend\" (
    echo ERROR: No encuentro la carpeta frontend.
    pause
    exit /b 1
)

if not exist "panorama\" (
    echo ERROR: No encuentro la carpeta panorama.
    pause
    exit /b 1
)

where git >nul 2>&1
if errorlevel 1 (
    echo ERROR: Git no esta instalado o no esta agregado al PATH.
    pause
    exit /b 1
)

set "REPO=https://github.com/lacampan4/formacero.git"

echo [1/6] Carpeta validada:
echo %CD%
echo.
echo [2/6] Restaurando la carpeta local .git...

if not exist ".git\" (
    git init
    if errorlevel 1 goto error
)

git branch -M main
if errorlevel 1 goto error

git remote get-url origin >nul 2>&1
if errorlevel 1 (
    git remote add origin "%REPO%"
) else (
    git remote set-url origin "%REPO%"
)
if errorlevel 1 goto error

echo.
echo [3/6] Descargando el historial del repositorio...
git fetch origin
if errorlevel 1 goto error

echo.
echo [4/6] Conectando la carpeta local con la rama main...
git reset --mixed origin/main
if errorlevel 1 goto error

echo.
echo [5/6] Preparando SOLO las carpetas del proyecto...
echo Se incluiran: backend, frontend, panorama y .github
echo No se agregaran instaladores, documentos, videos ni ZIP externos.
echo.

git add -A -- backend frontend panorama .github
if errorlevel 1 goto error

git status --short
echo.
echo Revisa la lista anterior.
echo Si aparece algun archivo que no pertenezca a FORMACERO,
echo cierra esta ventana con Ctrl+C y no continues.
echo.
choice /C SN /N /M "Deseas crear el commit y subir estos cambios? [S/N]: "
if errorlevel 2 (
    echo.
    echo Operacion cancelada. No se subio nada.
    pause
    exit /b 0
)

git diff --cached --quiet
if not errorlevel 1 (
    echo.
    echo No hay cambios nuevos en backend, frontend, panorama o .github.
    echo La conexion .git ya quedo restaurada.
    pause
    exit /b 0
)

git config user.name >nul 2>&1
if errorlevel 1 (
    set /p "GITNAME=Escribe tu nombre para el commit: "
    git config user.name "%GITNAME%"
)

git config user.email >nul 2>&1
if errorlevel 1 (
    set /p "GITEMAIL=Escribe tu correo de GitHub: "
    git config user.email "%GITEMAIL%"
)

git commit -m "Actualizar proyecto FORMACERO"
if errorlevel 1 goto error

echo.
echo [6/6] Subiendo cambios a GitHub...
git push -u origin main
if errorlevel 1 goto error

echo.
echo ============================================
echo   PROCESO TERMINADO CORRECTAMENTE
echo ============================================
echo Repositorio: https://github.com/lacampan4/formacero
echo La carpeta .git permanece en este equipo.
echo.
pause
exit /b 0

:error
echo.
echo ============================================
echo   ERROR: NO SE COMPLETO EL PROCESO
echo ============================================
echo No borres la carpeta del proyecto ni vuelvas a
echo ejecutar comandos de limpieza. Copia el error
echo que aparece arriba y enviaselo al asistente.
echo.
pause
exit /b 1
