$ErrorActionPreference = 'Stop'
$root = Join-Path $env:USERPROFILE 'Downloads\DriveScene_Phase10_Footage\Phase10_Research_Supplement_v1'
$wd = Join-Path $root 'windows_watchdog_status.json'
$task = 'DriveScene-Phase10-Supplement-Watchdog'
$log = Join-Path $root 'windows_watchdog.log'
function LogLine($m) { Add-Content -Path $log -Value ("{0:u} {1}" -f (Get-Date),$m) }
if (!(Test-Path $root)) { exit 1 }
try {
  $state = Get-Content (Join-Path $root 'supervisor_status.json') -Raw | ConvertFrom-Json
  if ($state.status -in @('AUTOMATED_STAGES_COMPLETE_MANUAL_REVIEW_PENDING','BLOCKED_REQUIRES_DIAGNOSIS','COMPLETE')) {
    LogLine "Terminal checkpoint: $($state.status); disabling repeat task."
    Disable-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue | Out-Null
    exit 0
  }
  $attempts = 0
  if (Test-Path $wd) { $attempts = (Get-Content $wd -Raw | ConvertFrom-Json).outer_restarts }
  $raw = & wsl.exe -d Ubuntu-22.04 -- systemctl --user is-active drivescene-phase10-supplement.service 2>&1
  $active = ($raw -join "").Trim() -eq "active"
  $hb = Get-Content (Join-Path $root 'heartbeat.json') -Raw | ConvertFrom-Json
  $age = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds() - [double]$hb.unix
  if ($active -and $age -lt 900) { LogLine "Healthy: $($hb.stage), heartbeat $age seconds."; exit 0 }
  if ($attempts -ge 3) {
    LogLine "Outer watchdog restart limit reached; stopping escalation."
    Disable-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue | Out-Null
    exit 2
  }
  LogLine "Recovery: active=$active heartbeat_age=$age stage=$($hb.stage). Checkpointed restart."
  & wsl.exe -d Ubuntu-22.04 -- systemctl --user stop drivescene-phase10-supplement.service 2>&1 | Out-Null
  & wsl.exe -d Ubuntu-22.04 -- systemctl --user reset-failed drivescene-phase10-supplement.service 2>&1 | Out-Null
  & wsl.exe -d Ubuntu-22.04 -- systemd-run --user --unit=drivescene-phase10-supplement --property=Restart=on-abnormal --property=RestartSec=20s /home/michael/DriveScene/.venv-phase2/bin/python -u /home/michael/DriveScene-phase10/src/v2/phase10_run_supplement.py supervisor 2>&1 | ForEach-Object { LogLine $_ }
  @{outer_restarts=($attempts+1);last_restart=(Get-Date).ToString('o')} | ConvertTo-Json | Set-Content -Path $wd
} catch { LogLine "Watchdog exception: $_"; exit 1 }

