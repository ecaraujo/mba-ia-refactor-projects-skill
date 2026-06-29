[CmdletBinding()]
param(
    [switch]$ReseedTaskManager,
    [switch]$SkipInstall,
    [switch]$Stop,
    [int]$StartupTimeoutSeconds = 30
)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

$repoRoot = Split-Path -Parent $PSScriptRoot
$runtimeDirectory = Join-Path $repoRoot '.runtime'
$stateFile = Join-Path $runtimeDirectory 'applications.json'

$applications = @(
    @{
        Name = 'code-smells-project'
        Port = 5000
        Url = 'http://127.0.0.1:5000/health'
        ProjectPath = Join-Path $repoRoot 'code-smells-project'
    },
    @{
        Name = 'ecommerce-api-legacy'
        Port = 3000
        Url = 'http://127.0.0.1:3000/api/admin/financial-report'
        ProjectPath = Join-Path $repoRoot 'ecommerce-api-legacy'
    },
    @{
        Name = 'task-manager-api'
        Port = 5001
        Url = 'http://127.0.0.1:5001/health'
        ProjectPath = Join-Path $repoRoot 'task-manager-api'
    }
)

function Write-Step {
    param([string]$Message)
    Write-Host "`n==> $Message" -ForegroundColor Cyan
}

function Test-PortInUse {
    param([int]$Port)

    $listeners = [System.Net.NetworkInformation.IPGlobalProperties]::GetIPGlobalProperties().GetActiveTcpListeners()
    return $null -ne ($listeners | Where-Object { $_.Port -eq $Port } | Select-Object -First 1)
}

function Invoke-LoggedCommand {
    param(
        [string]$Executable,
        [string[]]$ArgumentList,
        [string]$WorkingDirectory
    )

    $commandId = [guid]::NewGuid().ToString('N')
    $stdoutPath = Join-Path $runtimeDirectory "command-$commandId.out.log"
    $stderrPath = Join-Path $runtimeDirectory "command-$commandId.err.log"

    $escapedArguments = $ArgumentList | ForEach-Object {
        $argument = [string]$_
        if ($argument -match '[\s"]') {
            '"' + ($argument -replace '"', '\"') + '"'
        }
        else {
            $argument
        }
    }
    $argumentString = $escapedArguments -join ' '

    try {
        $startProcessParameters = @{
            FilePath = $Executable
            ArgumentList = $argumentString
            RedirectStandardOutput = $stdoutPath
            RedirectStandardError = $stderrPath
            WindowStyle = 'Hidden'
            Wait = $true
            PassThru = $true
        }

        if (-not [string]::IsNullOrWhiteSpace($WorkingDirectory)) {
            $startProcessParameters.WorkingDirectory = $WorkingDirectory
        }

        $process = Start-Process @startProcessParameters

        if (Test-Path -LiteralPath $stdoutPath) {
            Get-Content -LiteralPath $stdoutPath | ForEach-Object { Write-Host $_ }
        }

        if (Test-Path -LiteralPath $stderrPath) {
            Get-Content -LiteralPath $stderrPath | ForEach-Object { Write-Host $_ -ForegroundColor Yellow }
        }

        return $process.ExitCode
    }
    finally {
        Remove-Item -LiteralPath $stdoutPath, $stderrPath -Force -ErrorAction SilentlyContinue
    }
}

function Stop-ManagedApplications {
    if (-not (Test-Path -LiteralPath $stateFile)) {
        Write-Host 'Nenhum estado de execução foi encontrado.' -ForegroundColor Yellow
        return
    }

    $state = Get-Content -Raw -LiteralPath $stateFile | ConvertFrom-Json
    $processes = @($state.Processes)
    [array]::Reverse($processes)

    foreach ($managedProcess in $processes) {
        $process = Get-Process -Id $managedProcess.Pid -ErrorAction SilentlyContinue
        if ($null -eq $process) {
            Write-Host "$($managedProcess.Name): já estava encerrado."
            continue
        }

        $sameProcess = $true
        try {
            $sameProcess = $process.StartTime.ToUniversalTime().ToString('o') -eq $managedProcess.StartTimeUtc
        }
        catch {
            $sameProcess = $false
        }

        if ($sameProcess) {
            Stop-Process -Id $process.Id
            Write-Host "$($managedProcess.Name): encerrado (PID $($process.Id))."
        }
        else {
            Write-Warning "$($managedProcess.Name): PID reutilizado; processo não foi encerrado."
        }
    }

    Clear-StateFile
}

function Clear-StateFile {
    if (-not (Test-Path -LiteralPath $stateFile)) {
        return
    }

    try {
        Remove-Item -LiteralPath $stateFile -Force
    }
    catch {
        Set-Content -LiteralPath $stateFile -Value '{"Processes":[]}' -Encoding UTF8
    }
}

function Test-ManagedStateHasRunningProcesses {
    if (-not (Test-Path -LiteralPath $stateFile)) {
        return $false
    }

    $state = Get-Content -Raw -LiteralPath $stateFile | ConvertFrom-Json
    foreach ($managedProcess in @($state.Processes)) {
        $process = Get-Process -Id $managedProcess.Pid -ErrorAction SilentlyContinue
        if ($null -eq $process) {
            continue
        }

        try {
            if ($process.StartTime.ToUniversalTime().ToString('o') -eq $managedProcess.StartTimeUtc) {
                return $true
            }
        }
        catch {
            continue
        }
    }

    return $false
}

function Ensure-PythonEnvironment {
    param(
        [string]$ProjectPath,
        [string]$PythonCommand
    )

    $venvPath = Join-Path $ProjectPath '.venv'
    $venvPython = Join-Path $venvPath 'Scripts\python.exe'
    $venvActivate = Join-Path $venvPath 'Scripts\Activate.ps1'
    $requirementsPath = Join-Path $ProjectPath 'requirements.txt'
    $markerPath = Join-Path $venvPath '.requirements.sha256'

    if ((Test-Path -LiteralPath $venvPath) -and
        (-not (Test-Path -LiteralPath $venvPython) -or -not (Test-Path -LiteralPath $venvActivate))) {
        Write-Host "Removendo ambiente virtual incompleto em $venvPath..."
        $resolvedVenv = (Resolve-Path -LiteralPath $venvPath).Path
        $resolvedProject = (Resolve-Path -LiteralPath $ProjectPath).Path
        if (-not $resolvedVenv.StartsWith("$resolvedProject\", [System.StringComparison]::OrdinalIgnoreCase)) {
            throw "Caminho de ambiente virtual inválido: $resolvedVenv"
        }
        Remove-Item -LiteralPath $resolvedVenv -Recurse -Force
    }

    if (-not (Test-Path -LiteralPath $venvPython)) {
        Write-Host "Criando ambiente virtual em $venvPath..."
        $exitCode = Invoke-LoggedCommand -Executable $PythonCommand -ArgumentList @('-m', 'venv', $venvPath)
        if ($exitCode -ne 0) {
            throw "Falha ao criar o ambiente virtual de $ProjectPath."
        }
        if (-not (Test-Path -LiteralPath $venvActivate)) {
            throw "O ambiente virtual foi criado sem Scripts\Activate.ps1: $venvPath"
        }
    }

    if (-not $SkipInstall) {
        $requirementsHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $requirementsPath).Hash
        $installedHash = if (Test-Path -LiteralPath $markerPath) {
            (Get-Content -Raw -LiteralPath $markerPath).Trim()
        }
        else {
            ''
        }

        if ($requirementsHash -ne $installedHash) {
            Write-Host "Instalando dependências de $ProjectPath..."
            $exitCode = Invoke-LoggedCommand -Executable $venvPython -ArgumentList @('-m', 'pip', 'install', '-r', $requirementsPath)
            if ($exitCode -ne 0) {
                throw "Falha ao instalar as dependências de $ProjectPath."
            }
            Set-Content -LiteralPath $markerPath -Value $requirementsHash -Encoding ASCII
        }
        else {
            Write-Host "Dependências Python já estão sincronizadas em $ProjectPath."
        }
    }

    return $venvPython
}

function Ensure-NodeEnvironment {
    param(
        [string]$ProjectPath,
        [string]$NpmCommand
    )

    if ($SkipInstall) {
        return
    }

    $nodeModulesPath = Join-Path $ProjectPath 'node_modules'
    if (-not (Test-Path -LiteralPath $nodeModulesPath)) {
        Write-Host "Instalando dependências de $ProjectPath com npm ci..."
        $exitCode = Invoke-LoggedCommand -Executable $NpmCommand -ArgumentList @('ci') -WorkingDirectory $ProjectPath
        if ($exitCode -ne 0) {
            throw "Falha ao instalar as dependências de $ProjectPath."
        }
    }
    else {
        Write-Host "Dependências Node.js já existem em $ProjectPath."
    }
}

function Start-ManagedProcess {
    param(
        [string]$Name,
        [string]$Executable,
        [string[]]$ArgumentList,
        [string]$WorkingDirectory
    )

    $stdoutPath = Join-Path $runtimeDirectory "$Name.out.log"
    $stderrPath = Join-Path $runtimeDirectory "$Name.err.log"
    Remove-Item -LiteralPath $stdoutPath, $stderrPath -Force -ErrorAction SilentlyContinue

    $process = Start-Process `
        -FilePath $Executable `
        -ArgumentList $ArgumentList `
        -WorkingDirectory $WorkingDirectory `
        -RedirectStandardOutput $stdoutPath `
        -RedirectStandardError $stderrPath `
        -WindowStyle Hidden `
        -PassThru

    return [pscustomobject]@{
        Name = $Name
        Pid = $process.Id
        StartTimeUtc = $process.StartTime.ToUniversalTime().ToString('o')
        Process = $process
        Stdout = $stdoutPath
        Stderr = $stderrPath
    }
}

function Wait-Application {
    param(
        [string]$Name,
        [string]$Url,
        [System.Diagnostics.Process]$Process,
        [string]$Stdout,
        [string]$Stderr,
        [hashtable]$Headers = @{}
    )

    $deadline = (Get-Date).AddSeconds($StartupTimeoutSeconds)
    while ((Get-Date) -lt $deadline) {
        if ($Process.HasExited) {
            $errorOutput = if (Test-Path -LiteralPath $Stderr) {
                Get-Content -Raw -LiteralPath $Stderr
            }
            else {
                ''
            }
            throw "$Name encerrou durante o boot. Erro: $errorOutput"
        }

        try {
            $response = Invoke-WebRequest -Uri $Url -Method Get -Headers $Headers -TimeoutSec 3 -UseBasicParsing
            if ($response.StatusCode -ge 200 -and $response.StatusCode -lt 500) {
                Write-Host "${Name}: pronto em $Url (HTTP $($response.StatusCode))." -ForegroundColor Green
                return
            }
        }
        catch {
            Start-Sleep -Milliseconds 750
        }
    }

    $stdoutOutput = if (Test-Path -LiteralPath $Stdout) {
        Get-Content -Raw -LiteralPath $Stdout
    }
    else {
        ''
    }
    $stderrOutput = if (Test-Path -LiteralPath $Stderr) {
        Get-Content -Raw -LiteralPath $Stderr
    }
    else {
        ''
    }
    throw "$Name não respondeu em $Url após $StartupTimeoutSeconds segundos.`nSTDOUT:`n$stdoutOutput`nSTDERR:`n$stderrOutput"
}

if ($Stop) {
    Stop-ManagedApplications
    exit 0
}

if ([string]::IsNullOrWhiteSpace($env:ADMIN_TOKEN)) {
    $env:ADMIN_TOKEN = [guid]::NewGuid().ToString('N')
}

New-Item -ItemType Directory -Force -Path $runtimeDirectory | Out-Null

if (Test-ManagedStateHasRunningProcesses) {
    throw "Já existe uma execução registrada. Use '.\scripts\start-applications.ps1 -Stop' antes de iniciar novamente."
}

$pythonCommand = (Get-Command python -ErrorAction Stop).Source
$nodeCommand = (Get-Command node -ErrorAction Stop).Source
$npmCommand = (Get-Command npm.cmd -ErrorAction Stop).Source

foreach ($application in $applications) {
    if (Test-PortInUse -Port $application.Port) {
        throw "A porta $($application.Port), necessária para $($application.Name), já está em uso."
    }
}

$startedProcesses = [System.Collections.Generic.List[object]]::new()

try {
    Write-Step '1/5 — Preparando dependências Python'
    $codeSmellsPython = Ensure-PythonEnvironment `
        -ProjectPath (Join-Path $repoRoot 'code-smells-project') `
        -PythonCommand $pythonCommand
    $taskManagerPython = Ensure-PythonEnvironment `
        -ProjectPath (Join-Path $repoRoot 'task-manager-api') `
        -PythonCommand $pythonCommand

    Write-Step '2/5 — Preparando dependências Node.js'
    Ensure-NodeEnvironment `
        -ProjectPath (Join-Path $repoRoot 'ecommerce-api-legacy') `
        -NpmCommand $npmCommand

    Write-Step '3/5 — Inicializando o banco do Task Manager'
    $taskManagerPath = Join-Path $repoRoot 'task-manager-api'
    $taskDatabasePath = Join-Path $runtimeDirectory 'task_manager_refactored.db'
    if ($ReseedTaskManager) {
        $resolvedRuntimeDirectory = (Resolve-Path -LiteralPath $runtimeDirectory).Path
        $databaseParent = (Resolve-Path -LiteralPath (Split-Path -Parent $taskDatabasePath)).Path
        if (-not $databaseParent.Equals($resolvedRuntimeDirectory, [System.StringComparison]::OrdinalIgnoreCase)) {
            throw "Caminho de banco inválido para reseed: $taskDatabasePath"
        }
        Remove-Item -LiteralPath $taskDatabasePath, "$taskDatabasePath-journal" -Force -ErrorAction SilentlyContinue
    }
    if ($ReseedTaskManager -or -not (Test-Path -LiteralPath $taskDatabasePath)) {
        Write-Host 'Executando seed do Task Manager...'
        $exitCode = Invoke-LoggedCommand -Executable $taskManagerPython -ArgumentList @('seed.py') -WorkingDirectory $taskManagerPath
        if ($exitCode -ne 0) {
            throw 'Falha ao executar o seed do Task Manager.'
        }
    }
    else {
        Write-Host 'Banco do Task Manager já existe; seed destrutivo ignorado.'
    }

    Write-Step '4/5 — Iniciando e validando as APIs'

    $codeSmells = Start-ManagedProcess `
        -Name 'code-smells-project' `
        -Executable $codeSmellsPython `
        -ArgumentList @('-m', 'flask', '--app', 'app', 'run', '--host', '127.0.0.1', '--port', '5000', '--no-debugger', '--no-reload') `
        -WorkingDirectory (Join-Path $repoRoot 'code-smells-project')
    $startedProcesses.Add($codeSmells)
    Wait-Application -Name $codeSmells.Name -Url 'http://127.0.0.1:5000/health' -Process $codeSmells.Process -Stdout $codeSmells.Stdout -Stderr $codeSmells.Stderr

    $ecommerce = Start-ManagedProcess `
        -Name 'ecommerce-api-legacy' `
        -Executable $nodeCommand `
        -ArgumentList @('src/app.js') `
        -WorkingDirectory (Join-Path $repoRoot 'ecommerce-api-legacy')
    $startedProcesses.Add($ecommerce)
    Wait-Application -Name $ecommerce.Name -Url 'http://127.0.0.1:3000/api/admin/financial-report' -Process $ecommerce.Process -Stdout $ecommerce.Stdout -Stderr $ecommerce.Stderr -Headers @{ 'X-Admin-Token' = $env:ADMIN_TOKEN }

    $taskManager = Start-ManagedProcess `
        -Name 'task-manager-api' `
        -Executable $taskManagerPython `
        -ArgumentList @('-m', 'flask', '--app', 'app', 'run', '--host', '127.0.0.1', '--port', '5001', '--no-debugger', '--no-reload') `
        -WorkingDirectory $taskManagerPath
    $startedProcesses.Add($taskManager)
    Wait-Application -Name $taskManager.Name -Url 'http://127.0.0.1:5001/health' -Process $taskManager.Process -Stdout $taskManager.Stdout -Stderr $taskManager.Stderr

    $state = [pscustomobject]@{
        StartedAtUtc = (Get-Date).ToUniversalTime().ToString('o')
        Processes = @(
            $startedProcesses | ForEach-Object {
                [pscustomobject]@{
                    Name = $_.Name
                    Pid = $_.Pid
                    StartTimeUtc = $_.StartTimeUtc
                    Stdout = $_.Stdout
                    Stderr = $_.Stderr
                }
            }
        )
    }
    $state | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $stateFile -Encoding UTF8

    Write-Step '5/5 — Aplicações prontas'
    Write-Host 'code-smells-project:   http://127.0.0.1:5000' -ForegroundColor Green
    Write-Host 'ecommerce-api-legacy: http://127.0.0.1:3000' -ForegroundColor Green
    Write-Host 'task-manager-api:     http://127.0.0.1:5001' -ForegroundColor Green
    Write-Host "`nLogs: $runtimeDirectory"
    Write-Host "Parar: .\scripts\start-applications.ps1 -Stop"
}
catch {
    Write-Host "Falha ao iniciar as aplicações: $($_.Exception.Message)" -ForegroundColor Red
    foreach ($managedProcess in $startedProcesses) {
        if (-not $managedProcess.Process.HasExited) {
            Stop-Process -Id $managedProcess.Pid -ErrorAction SilentlyContinue
        }
    }
    if (Test-Path -LiteralPath $stateFile) {
        Clear-StateFile
    }
    exit 1
}
