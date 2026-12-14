param([switch]$UseRunningBackend)

$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $PSScriptRoot
$web = Join-Path $project 'web'
$logDir = Join-Path $project 'target\startup'
$backend = $null
$frontend = $null
$exitCode = 0

function Test-Listening([int]$Port) {
    $client = [System.Net.Sockets.TcpClient]::new()
    try { $client.Connect('127.0.0.1', $Port); return $true }
    catch { return $false }
    finally { $client.Dispose() }
}

function Wait-Ready($Process, [string]$Url, [scriptblock]$Check, [string]$Name, [int]$Seconds) {
    $deadline = [DateTime]::UtcNow.AddSeconds($Seconds)
    do {
        if ($null -ne $Process) {
            $Process.Refresh()
            if ($Process.HasExited) { throw "$Name exited ($($Process.ExitCode)). See logs in $logDir." }
        }
        try {
            $response = Invoke-WebRequest -UseBasicParsing -Uri $Url -TimeoutSec 2
            if (& $Check $response) { return }
        } catch {}
        Start-Sleep -Milliseconds 500
    } while ([DateTime]::UtcNow -lt $deadline)
    throw "$Name did not become ready at $Url. See logs in $logDir."
}

function Test-CampusMartResponse($Response) {
    $body = $Response.Content | ConvertFrom-Json
    return ($body.code -eq 401 -and $null -ne $body.msg) -or
        ($body.code -eq 0 -and $body.data -eq 'hello world')
}

function Stop-StartedTree($Process) {
    if ($null -eq $Process) { return }
    $Process.Refresh()
    if (!$Process.HasExited) {
        & taskkill.exe /PID $Process.Id /T /F 2>$null | Out-Null
    }
    $Process.Dispose()
}

try {
    if (Test-Listening 5199) { throw 'Port 5199 is already in use.' }
    $backendListening = Test-Listening 8080
    if ($backendListening -and !$UseRunningBackend) { throw 'Port 8080 is in use. Stop it, or run start.bat -UseRunningBackend if it is CampusMart.' }
    if ($UseRunningBackend -and !$backendListening) { throw 'No backend is listening on port 8080.' }
    $mvn = (Get-Command mvn.cmd -ErrorAction SilentlyContinue).Source
    if (!$mvn -and (Test-Path 'D:\maven\apache-maven-3.9.4\bin\mvn.cmd')) {
        $mvn = 'D:\maven\apache-maven-3.9.4\bin\mvn.cmd'
    }
    if (!$mvn -and !$UseRunningBackend) { throw 'Maven was not found. Add mvn.cmd to PATH.' }
    $node = (Get-Command node.exe -ErrorAction SilentlyContinue).Source
    if (!$node) { throw 'Node.js was not found. Add node.exe to PATH.' }
    $vite = Join-Path $web 'node_modules\vite\bin\vite.js'
    if (!(Test-Path -LiteralPath $vite)) { throw 'Frontend dependencies are missing. Run npm ci in web, then start again.' }
    New-Item -ItemType Directory -Path $logDir -Force | Out-Null

    if ($UseRunningBackend) {
        Write-Host 'Checking the backend already running on port 8080...'
        Wait-Ready $null 'http://127.0.0.1:8080/hello' ${function:Test-CampusMartResponse} 'Existing backend' 5
    } else {
        Write-Host 'Starting backend; waiting for the HTTP API on port 8080...'
        $backend = Start-Process -FilePath $env:ComSpec -ArgumentList ('/d /s /c ""{0}" spring-boot:run -Dspring-boot.run.arguments=--campusmart.dev-frontend.enabled=false"' -f $mvn) `
            -WorkingDirectory $project -WindowStyle Hidden -PassThru `
            -RedirectStandardOutput (Join-Path $logDir 'backend.log') `
            -RedirectStandardError (Join-Path $logDir 'backend-error.log')
        Wait-Ready $backend 'http://127.0.0.1:8080/hello' ${function:Test-CampusMartResponse} 'Backend' 120
    }

    Write-Host 'Backend ready. Starting frontend on port 5199...'
    $frontend = Start-Process -FilePath $node `
        -ArgumentList ('"{0}" --host 127.0.0.1 --port 5199 --strictPort' -f $vite) `
        -WorkingDirectory $web -WindowStyle Hidden -PassThru `
        -RedirectStandardOutput (Join-Path $logDir 'frontend.log') `
        -RedirectStandardError (Join-Path $logDir 'frontend-error.log')
    Wait-Ready $frontend 'http://127.0.0.1:5199/hello' ${function:Test-CampusMartResponse} 'Frontend proxy' 30
    Write-Host 'Ready: http://127.0.0.1:5199/login' -ForegroundColor Green
    Write-Host "Keep this window open. Press Ctrl+C to stop services started by this launcher. Logs: $logDir"

    while (($null -eq $backend -or !$backend.HasExited) -and !$frontend.HasExited) { Start-Sleep -Seconds 1 }
    throw 'One service exited. Check the logs for details.'
} catch {
    Write-Host $_.Exception.Message -ForegroundColor Red
    $exitCode = 1
} finally {
    Stop-StartedTree $frontend
    Stop-StartedTree $backend
}
exit $exitCode
