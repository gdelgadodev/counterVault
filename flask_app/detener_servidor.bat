@echo off
rem Cierra el servidor de Flask que este usando el puerto 5000
rem (por ejemplo, uno que quedo abierto de iniciar.bat).
for /f "tokens=5" %%p in ('netstat -ano ^| findstr ":5000 " ^| findstr "LISTENING"') do (
    echo Cerrando el proceso %%p que usa el puerto 5000...
    taskkill /PID %%p /F
)
echo Listo.
timeout /t 3 >nul
