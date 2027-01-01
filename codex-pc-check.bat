@echo off
setlocal EnableExtensions
chcp 65001 >nul
title Codex Windows 7 Compatibility Report
echo ========================================
echo Codex Windows Compatibility Check
echo Read-only diagnostic. No system changes.
echo ========================================
set "OUT=%USERPROFILE%\Desktop\codex-pc-report.txt"
echo Codex PC report > "%OUT%"
echo Date: %DATE% %TIME% >> "%OUT%"
echo. >> "%OUT%"
echo === Windows === >> "%OUT%"
ver >> "%OUT%" 2>&1
wmic os get Caption,OSArchitecture,Version /value >> "%OUT%" 2>&1
echo. >> "%OUT%"
echo === CPU === >> "%OUT%"
wmic cpu get Name,NumberOfCores /value >> "%OUT%" 2>&1
echo. >> "%OUT%"
echo === Memory (bytes) === >> "%OUT%"
wmic computersystem get TotalPhysicalMemory /value >> "%OUT%" 2>&1
echo. >> "%OUT%"
echo === Disk === >> "%OUT%"
wmic logicaldisk get DeviceID,Size,FreeSpace /value >> "%OUT%" 2>&1
echo. >> "%OUT%"
echo === Browser and TLS test === >> "%OUT%"
where chrome >> "%OUT%" 2>&1
where firefox >> "%OUT%" 2>&1
powershell -NoProfile -Command "try { [Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; $r=[Net.WebRequest]::Create('https://chatgpt.com'); $r.Timeout=10000; $x=$r.GetResponse(); 'chatgpt.com HTTPS reachable: '+[int]$x.StatusCode; $x.Close() } catch { 'chatgpt.com HTTPS error: '+$_.Exception.Message }" >> "%OUT%" 2>&1
echo. >> "%OUT%"
echo === Installed browser information === >> "%OUT%"
reg query "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall" /s /f "Chrome" 2>nul | findstr /i "DisplayName DisplayVersion" >> "%OUT%"
reg query "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall" /s /f "Firefox" 2>nul | findstr /i "DisplayName DisplayVersion" >> "%OUT%"
echo. >> "%OUT%"
echo Report saved to: %OUT%
echo This report may contain computer name or installed software. Review before sharing.
pause
