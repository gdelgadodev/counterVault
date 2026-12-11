@echo off
rem Prepara CounterVault con Flask en Windows + XAMPP:
rem   1) carga la base countervault_flask (sql\countervault_flask.sql)
rem   2) instala Flask y mysql-connector-python
rem   3) prueba la conexion
rem Antes: iniciar MySQL desde el panel de XAMPP.
cd /d "%~dp0"
set MYSQL=C:\xampp\mysql\bin\mysql.exe
if exist "D:\counter\mysql\bin\mysql.exe" set MYSQL=D:\counter\mysql\bin\mysql.exe
if not exist "%MYSQL%" (
    echo No se encontro %MYSQL%
    echo Si XAMPP esta en otra carpeta, cambiar la linea "set MYSQL=" de este archivo.
    pause
    exit /b 1
)

set PY=python
python --version >nul 2>&1 || set PY=py

echo.
echo === 1) Cargando la base countervault_flask ===
"%MYSQL%" -u root --default-character-set=utf8mb4 < sql\countervault_flask.sql
if errorlevel 1 (
    echo.
    echo No se pudo cargar la base. Esta iniciado MySQL en el panel de XAMPP?
    pause
    exit /b 1
)
echo Base cargada.

echo.
echo === 2) Instalando Flask y mysql-connector-python ===
%PY% -m pip install -r requirements.txt

echo.
echo === 3) Probando la conexion ===
%PY% probar_conexion.py

echo.
echo Listo. Para abrir la app: doble clic en iniciar.bat
pause
