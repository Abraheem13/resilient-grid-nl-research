# One entry point for the production PC under native Windows (fallback when WSL2 is not available; plan Compute:
# "Native Windows CPython 3.13 is the fallback"). Same commands as scripts/workstation.sh. Windows PowerShell 5.1,
# ASCII only, no administrator rights, no git, bash or tmux. Details: docs/WINDOWS_SETUP.md.
#
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\workstation.ps1 setup     environment + the two frozen inputs
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\workstation.ps1 check     frozen inputs and golden hashes (~5 min)
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\workstation.ps1 timing    7-day timing checkpoint, draw 2000 only (1-2 h)
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\workstation.ps1 run       production runs, hidden, go on when the window closes
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\workstation.ps1 status    runs done and left, estimated hours; no outcomes
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\workstation.ps1 stop      stop a running 'run' (it continues on the next 'run')
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\workstation.ps1 analyse   the frozen analysis
#
# -ExecutionPolicy Bypass applies to this one PowerShell process only; the PC's policy is not changed. Everything this
# script writes outside the repository lies in %USERPROFILE%\cvvbench (or $env:CVV_HOME). It changes no system setting,
# no registry key and no PATH. Options: $env:WORKERS = <n> (run); $env:CVV_TIMING_ARGS = "--days 1 --repeats 1".
param([Parameter(Position = 0)][string]$Command = "")

$ErrorActionPreference = "Stop"
Set-StrictMode -Version 2.0

$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
$HomeDir = if ($env:CVV_HOME) { $env:CVV_HOME } else { Join-Path $env:USERPROFILE "cvvbench" }
$UvVersion = "0.11.32"
$UvZipSha = "acfde570451cfdb8689fa159a138ee805ba4e241c466432750302c86254b0984"   # uv-x86_64-pc-windows-msvc.zip, 0.11.32
$UvUrl = "https://github.com/astral-sh/uv/releases/download/$UvVersion/uv-x86_64-pc-windows-msvc.zip"
$UvDir = Join-Path $HomeDir "uv"
$Uv = Join-Path $UvDir "uv.exe"
$Data = Join-Path $HomeDir "data"
$Timing = Join-Path $HomeDir "timing"
$Results = Join-Path $HomeDir "results"
$Inputs = @(
    @{ Name = "VC612.npy"; Sha = "dc5fb111b50364fc25c777462c2e213911d21121a791fb79029dc6029211cde4" },
    @{ Name = "VMV_mvr_x2.npy"; Sha = "b808ea2dcaf7840243a92c78443b6a7fba62101bbf2ca8c0520a19f8a095f7b3" }
)

# Environment of this process and its children only (never the user's or the machine's settings).
$env:OPENBLAS_CORETYPE = "Haswell"; $env:OPENBLAS_NUM_THREADS = "1"; $env:OMP_NUM_THREADS = "1"
$env:MKL_NUM_THREADS = "1"; $env:NUMBA_NUM_THREADS = "1"
$env:PYTHONUTF8 = "1"; $env:PYTHONIOENCODING = "utf-8"; $env:PYTHONUNBUFFERED = "1"
$env:CVVBENCH_DATA = $Data; $env:CVVBENCH_NO_FALLBACK = "1"
$env:UV_PYTHON_INSTALL_DIR = Join-Path $HomeDir "python"
$env:UV_CACHE_DIR = Join-Path $HomeDir "uv-cache"
$env:UV_PYTHON_PREFERENCE = "only-managed"
$env:UV_NO_MODIFY_PATH = "1"

function Say([string]$m) { Write-Host ""; Write-Host "== $m" }
function Stop-With([string]$m) { Write-Host ""; Write-Host "STOP: $m" -ForegroundColor Red; exit 1 }

function Invoke-Uv {
    # Runs uv with the given arguments in this window; returns its exit code (never throws on stderr output).
    param([string[]]$UvArgs, [string]$Log = "")
    $old = $ErrorActionPreference; $ErrorActionPreference = "Continue"
    try {
        if ($Log) {
            & $Uv @UvArgs 2>&1 | ForEach-Object {
                $line = "$_"; Write-Host $line
                [IO.File]::AppendAllText($Log, $line + "`n")
            }
        } else {
            & $Uv @UvArgs 2>&1 | ForEach-Object { Write-Host "$_" }
        }
        return $LASTEXITCODE
    } finally { $ErrorActionPreference = $old }
}
function Py([string[]]$PyArgs, [string]$Log = "") { return (Invoke-Uv -UvArgs (@("run", "--frozen", "python") + $PyArgs) -Log $Log) }

function Downloads {
    $d = Join-Path $env:USERPROFILE "Downloads"
    if (Test-Path $d) { return @($d) } else { return @() }
}

function Sha256([string]$p) { return (Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLower() }

function Need-Setup {
    if (-not (Test-Path $Uv) -or -not (Test-Path (Join-Path $Root ".venv")) -or -not (Test-Path (Join-Path $Data "VMV_mvr_x2.npy"))) {
        Stop-With "run first: powershell -NoProfile -ExecutionPolicy Bypass -File scripts\workstation.ps1 setup"
    }
}

function Find-Input([string]$Name, [string]$Sha) {
    $stem = [IO.Path]::GetFileNameWithoutExtension($Name)
    $dirs = @($Data, $env:USERPROFILE, $Root, (Join-Path $Root "AGENT_REPORTS\phase3\pilot_code\a5p3_v2")) + (Downloads)
    foreach ($d in $dirs) {
        if (-not (Test-Path -LiteralPath $d)) { continue }
        foreach ($f in @(Get-ChildItem -LiteralPath $d -Filter "$stem*.npy" -File -ErrorAction SilentlyContinue)) {
            if ((Sha256 $f.FullName) -eq $Sha) { return $f.FullName }
        }
    }
    return $null
}

function Check-LineEnds {
    # The code-tree and prereg hashes cover the bytes: a CRLF copy (an editor, or git with autocrlf) would make every
    # run refused after the freeze. The GitHub zip keeps the repository's LF line ends.
    $bad = @()
    foreach ($d in @("src", "configs", "scripts", "prereg", "tests")) {
        $p = Join-Path $Root $d
        if (-not (Test-Path $p)) { continue }
        # Filter by extension here: Windows PowerShell 5.1 ignores -Include together with -LiteralPath.
        $text = @(".py", ".yaml", ".yml", ".json", ".md", ".txt", ".toml", ".sh", ".ps1")
        foreach ($f in @(Get-ChildItem -LiteralPath $p -Recurse -File | Where-Object { $text -contains $_.Extension })) {
            $b = [IO.File]::ReadAllBytes($f.FullName)
            if ([Array]::IndexOf($b, [byte]13) -ge 0) { $bad += $f.FullName.Substring($Root.Length + 1) }
        }
    }
    foreach ($f in @("pyproject.toml", "uv.lock")) {
        $q = Join-Path $Root $f
        if ((Test-Path $q) -and [Array]::IndexOf([IO.File]::ReadAllBytes($q), [byte]13) -ge 0) { $bad += $f }
    }
    if ($bad.Count -gt 0) {
        Stop-With ("files with Windows line ends (CR): " + (($bad | Select-Object -First 5) -join ", ") + "; take a fresh copy of the zip (docs\WINDOWS_SETUP.md section 1)")
    }
}

function Install-Uv {
    $have = ""
    if (Test-Path $Uv) { $have = ((& $Uv --version) -split " ")[1] }
    if ($have -eq $UvVersion) { return }
    Say "uv $UvVersion (portable, $UvDir)"
    New-Item -ItemType Directory -Force -Path $HomeDir | Out-Null
    $zip = Join-Path $HomeDir "uv-$UvVersion-x86_64-pc-windows-msvc.zip"
    if (-not (Test-Path $zip) -or (Sha256 $zip) -ne $UvZipSha) {
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12     # this process only
        $old = $ProgressPreference; $ProgressPreference = "SilentlyContinue"
        try { Invoke-WebRequest -UseBasicParsing -Uri $UvUrl -OutFile $zip } finally { $ProgressPreference = $old }
    }
    if ((Sha256 $zip) -ne $UvZipSha) {
        Remove-Item -Force $zip
        Stop-With "the uv download does not have the declared SHA-256; check the network (proxy) and run setup again"
    }
    if (Test-Path $UvDir) { Remove-Item -Recurse -Force $UvDir }
    Expand-Archive -LiteralPath $zip -DestinationPath $UvDir
    $have = ((& $Uv --version) -split " ")[1]
    if ($have -ne $UvVersion) { Stop-With "uv reports version $have, expected $UvVersion" }
}

function Cmd-Setup {
    if ($env:OS -ne "Windows_NT") { Stop-With "this is the native Windows script; on Linux / WSL2 use scripts/workstation.sh" }
    if ($Root -match "OneDrive") { Stop-With "the repository lies under OneDrive ($Root); unpack it to $env:USERPROFILE\resilient-grid-nl-research" }
    if ($Root.Length -gt 80) { Stop-With "the repository path is long ($($Root.Length) characters); unpack it to $env:USERPROFILE\resilient-grid-nl-research" }
    if ($HomeDir.Length -gt 100) { Stop-With "$HomeDir is long ($($HomeDir.Length) characters); run folders need paths under 260 characters. Set `$env:CVV_HOME to a shorter folder" }
    Check-LineEnds
    Install-Uv
    Say "Python 3.13 and the pinned packages (in $HomeDir and .venv; no registry entry, no PATH change)"
    if ((Invoke-Uv -UvArgs @("python", "install", "3.13", "--no-registry", "--no-bin")) -ne 0) { Stop-With "uv python install failed" }
    if ((Invoke-Uv -UvArgs @("sync", "--frozen", "--python", "3.13")) -ne 0) { Stop-With "uv sync failed" }
    Say "frozen input files"
    New-Item -ItemType Directory -Force -Path $Data | Out-Null
    $tmp = Join-Path $HomeDir ("tmp-" + [Guid]::NewGuid().ToString("N"))
    New-Item -ItemType Directory -Force -Path $tmp | Out-Null
    try {
        foreach ($i in $Inputs) {
            $src = Find-Input $i.Name $i.Sha
            if ($src) {
                $dst = Join-Path $tmp $i.Name; Copy-Item -LiteralPath $src -Destination $dst
                if ((Py @("scripts\build_inputs.py", "--install", $dst)) -ne 0) { Stop-With "$($i.Name): install failed" }
            } elseif (Test-Path (Join-Path $Root ("configs\feeders\" + [IO.Path]::GetFileNameWithoutExtension($i.Name) + ".low24.bin"))) {
                Say "$($i.Name): calculated on this computer (about 1 min)"
                if ((Py @("scripts\build_inputs.py", "--restore", $i.Name)) -ne 0) {
                    Stop-With "$($i.Name) could not be restored. Save the file in your Downloads folder and run setup again."
                }
            } else {
                Stop-With "$($i.Name) not found with the declared SHA-256. Save it in your Downloads folder and run setup again."
            }
        }
    } finally { Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue }
    Say "setup complete. Next: powershell -NoProfile -ExecutionPolicy Bypass -File scripts\workstation.ps1 check"
}

function Cmd-Check {
    Need-Setup
    Check-LineEnds
    Say "frozen inputs"
    if ((Py @("scripts\build_inputs.py", "--out", (Join-Path $HomeDir "check"))) -ne 0) { Stop-With "the inputs do not match; send this output" }
    Say "golden hashes and core tests"
    $t = @("tests\test_golden.py", "tests\test_env.py", "tests\test_data.py", "tests\test_ac_solver.py", "tests\test_projection.py",
           "tests\test_runner.py", "tests\test_equal_start.py", "tests\test_osc_runner.py", "tests\test_probe.py",
           "tests\test_golden_tolerance.py")
    if ((Invoke-Uv -UvArgs (@("run", "--frozen", "pytest", "-q", "-p", "no:cacheprovider", "-m", "not slow") + $t)) -ne 0) {
        Stop-With "a test failed; start no run and send this output"
    }
    Say "CHECK PASSED. Next: powershell -NoProfile -ExecutionPolicy Bypass -File scripts\workstation.ps1 timing"
}

function Physical-Cores { return [int]((Get-CimInstance Win32_Processor | Measure-Object -Property NumberOfCores -Sum).Sum) }

function Host-Info {
    $cpu = Get-CimInstance Win32_Processor
    $os = Get-CimInstance Win32_OperatingSystem
    $disk = Get-PSDrive -Name ((Split-Path -Qualifier $HomeDir).TrimEnd(":"))
    $old = $ErrorActionPreference; $ErrorActionPreference = "Continue"
    try { $code = (& $Uv run --frozen python -c "import cvvbench; from cvvbench.runner import manifest; print(manifest.code_tree_sha())" 2>$null) }
    finally { $ErrorActionPreference = $old }
    "platform  native Windows (no git): code tree sha256 $code"
    foreach ($c in @($cpu)) { "cpu       $($c.Name)  cores $($c.NumberOfCores)  logical $($c.NumberOfLogicalProcessors)" }
    "physical cores seen: $(Physical-Cores)"
    "os        $($os.Caption) $($os.Version)"
    "memory    total {0:N1} GB, free {1:N1} GB" -f ($os.TotalVisibleMemorySize / 1MB), ($os.FreePhysicalMemory / 1MB)
    "disk      free {0:N0} GB on {1}" -f ($disk.Free / 1GB), $disk.Name
}

function Write-Lines([string[]]$Lines, [string]$Path) {
    foreach ($l in $Lines) { Write-Host $l; [IO.File]::AppendAllText($Path, $l + "`n") }
}

function Send-Back([string]$Zip) {
    foreach ($d in (Downloads)) {
        try { Copy-Item -LiteralPath $Zip -Destination $d -Force; return (Join-Path $d (Split-Path -Leaf $Zip)) } catch { }
    }
    return $Zip
}

function Cmd-Timing {
    Need-Setup
    if (Test-Path (Join-Path $Timing "checkpoint.json")) { Stop-With "$Timing already holds a finished timing; move it away to repeat" }
    New-Item -ItemType Directory -Force -Path $Timing | Out-Null
    $hostTxt = Join-Path $Timing "host.txt"; $log = Join-Path $Timing "timing.log"
    Write-Lines (Host-Info) $hostTxt
    Say "timing; please use the computer for nothing else until it ends (keep it awake and logged in)"
    $a = @("scripts\run_timing.py", "--out", $Timing, "--repeats", "3", "--days", "7", "--include-learning",
           "--hp-json", "configs\timing_hp.json", "--cores", "$(Physical-Cores)")
    if ($env:CVV_TIMING_ARGS) { $a += ($env:CVV_TIMING_ARGS -split "\s+" | Where-Object { $_ }) }
    if ((Py $a $log) -ne 0) { Stop-With "the timing stopped; send $log" }
    $zip = Join-Path $HomeDir "cvvbench-timing.zip"
    if (Test-Path $zip) { Remove-Item -Force $zip }
    $files = @("host.txt", "timing.log", "timing.json", "projection_decision.json", "checkpoint.json") | ForEach-Object { Join-Path $Timing $_ }
    Compress-Archive -LiteralPath $files -DestinationPath $zip
    Say "TIMING COMPLETE. Send this file back: $(Send-Back $zip)"
}

function Launcher-Pid {
    $lock = Join-Path $Results "launch\LOCK"
    if (-not (Test-Path $lock)) { return $null }
    $p = 0
    if (-not [int]::TryParse(((Get-Content -LiteralPath $lock -Raw) -split "\s+")[0], [ref]$p)) { return $null }
    if (Get-Process -Id $p -ErrorAction SilentlyContinue) { return $p }
    return $null
}

function Cmd-Run {
    Need-Setup
    if (-not (Test-Path (Join-Path $Root "prereg\SHA256SUMS"))) { Stop-With "the plan is not frozen yet; production runs are not allowed" }
    $w = $env:WORKERS
    if (-not $w) {
        $ck = Join-Path $Timing "checkpoint.json"
        if (-not (Test-Path $ck)) { Stop-With "no timing result; set `$env:WORKERS = <n> or run the timing first" }
        $w = [string]((Get-Content -LiteralPath $ck -Raw | ConvertFrom-Json).workers.workers)
    }
    $running = Launcher-Pid
    if ($running) { Stop-With "already running (pid $running); see: ... workstation.ps1 status" }
    # Ruling 2026-12-26 (c): the golden episodes with vm_flag and v_int against the Linux post-freeze reference, on
    # this PC, before production runs start (about 1 min). A failure stops here.
    Say "post-freeze golden check (vm_flag, v_int, cost, metrics against Linux)"
    if ((Py @("scripts\make_golden.py", "--post-freeze-check", "--out", (Join-Path $HomeDir "postfreeze_check.json"))) -ne 0) {
        Stop-With "the post-freeze golden check failed; start no run and send $(Join-Path $HomeDir 'postfreeze_check.json')"
    }
    New-Item -ItemType Directory -Force -Path $Results | Out-Null
    $stamp = Get-Date -Format "yyyyMMdd-HHmm"
    $out = Join-Path $HomeDir "run-$stamp.log"; $err = Join-Path $HomeDir "run-$stamp.err.log"
    # A separate hidden process: it goes on when this window is closed (not when the user logs off or the PC sleeps;
    # a stopped run continues where it stopped on the next 'run').
    $p = Start-Process -FilePath $Uv -ArgumentList @("run", "--frozen", "python", "scripts\launch.py", "`"$Results`"", "--workers", $w) `
        -WorkingDirectory $Root -WindowStyle Hidden -RedirectStandardOutput $out -RedirectStandardError $err -PassThru
    Start-Sleep -Seconds 20
    if ($p.HasExited) {
        Get-Content -LiteralPath $out, $err -ErrorAction SilentlyContinue | Select-Object -Last 30 | ForEach-Object { Write-Host $_ }
        Stop-With "the launcher stopped at once (exit code $($p.ExitCode)); see $out and $err"
    }
    Say "started with $w workers in the background (it goes on when this window is closed)."
    Write-Host "Log: $out"
    Write-Host "Progress: powershell -NoProfile -ExecutionPolicy Bypass -File scripts\workstation.ps1 status"
}

function Cmd-Stop {
    $p = Launcher-Pid
    if (-not $p) { Say "no launcher is running"; return }
    & taskkill.exe /PID $p /T /F | Out-Host                    # the launcher and its worker processes (own processes only)
    Say "stopped. The next 'run' continues where it stopped (finished runs are never repeated)."
}

function Cmd-Status {
    Need-Setup
    if (-not (Test-Path (Join-Path $Root "prereg\run_matrix.yaml"))) { Stop-With "the plan is not frozen yet; there are no production runs" }
    $p = Launcher-Pid
    if ($p) { Write-Host "launcher running (pid $p)" } else { Write-Host "no launcher running" }
    [void](Py @("scripts\launch.py", $Results, "--status"))
}

function Cmd-Analyse {
    Need-Setup
    if ((Test-Path $Results) -and (Test-Path (Join-Path $Timing "timing.json"))) {     # analyse.py reads <results>\timing\timing.json
        New-Item -ItemType Directory -Force -Path (Join-Path $Results "timing") | Out-Null
        Copy-Item -LiteralPath (Join-Path $Timing "timing.json") -Destination (Join-Path $Results "timing") -Force
    }
    $name = "analysis-" + (Get-Date -Format "yyyyMMdd-HHmm")
    if ((Py @("scripts\analyse.py", $Results, "--out", (Join-Path $HomeDir $name))) -ne 0) { Stop-With "the analysis stopped; send the output above" }
    $zip = Join-Path $HomeDir "$name.zip"
    Compress-Archive -Path (Join-Path $HomeDir $name) -DestinationPath $zip
    Say "ANALYSIS COMPLETE. Send this file back: $(Send-Back $zip)"
}

switch ($Command) {
    "setup"   { Cmd-Setup }
    "check"   { Cmd-Check }
    "timing"  { Cmd-Timing }
    "run"     { Cmd-Run }
    "stop"    { Cmd-Stop }
    "status"  { Cmd-Status }
    "analyse" { Cmd-Analyse }
    default   { Get-Content -LiteralPath $PSCommandPath -TotalCount 15 | Select-Object -Skip 1 | ForEach-Object { Write-Host $_ }; exit 2 }
}
