@echo off
echo Testing BC Assessment API
echo ========================

echo.
echo Starting API server on port 8001...
start "BC Assessment API" cmd /k "D:/Upwork/Jerome/bc-lookup-api/venv/Scripts/python.exe -m uvicorn main:app --host 127.0.0.1 --port 8001"

echo Waiting for server to start...
timeout /t 5 /nobreak >nul

echo.
echo Testing API endpoints...
echo.

echo 1. Testing root endpoint:
powershell -Command "try { $response = Invoke-RestMethod -Uri 'http://127.0.0.1:8001/' -Method GET; Write-Host 'SUCCESS:' -ForegroundColor Green; $response | ConvertTo-Json } catch { Write-Host 'ERROR:' $_  -ForegroundColor Red }"

echo.
echo 2. Testing health endpoint:
powershell -Command "try { $response = Invoke-RestMethod -Uri 'http://127.0.0.1:8001/health' -Method GET; Write-Host 'SUCCESS:' -ForegroundColor Green; $response | ConvertTo-Json } catch { Write-Host 'ERROR:' $_  -ForegroundColor Red }"

echo.
echo 3. Testing assessment lookup (valid address):
powershell -Command "try { $response = Invoke-RestMethod -Uri 'http://127.0.0.1:8001/assessment?address=1366 Kings Avenue, West Vancouver' -Method GET; Write-Host 'SUCCESS:' -ForegroundColor Green; $response | ConvertTo-Json } catch { Write-Host 'ERROR:' $_  -ForegroundColor Red }"

echo.
echo 4. Testing assessment lookup (invalid address):
powershell -Command "try { $response = Invoke-RestMethod -Uri 'http://127.0.0.1:8001/assessment?address=9999 Nonexistent Street' -Method GET; Write-Host 'SUCCESS:' -ForegroundColor Green; $response | ConvertTo-Json } catch { Write-Host 'ERROR:' $_  -ForegroundColor Red }"

echo.
echo ========================
echo Testing complete!
echo.
echo The API server is still running in a separate window.
echo Visit http://127.0.0.1:8001/docs for interactive documentation.
echo Close the server window when done.
pause