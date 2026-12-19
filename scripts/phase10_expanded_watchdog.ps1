$ErrorActionPreference='Stop'
$base=Join-Path $env:USERPROFILE 'Downloads\DriveScene_Phase10_Footage\Phase10_Expanded_Evidence'
$task='DriveScene-Phase10-Expanded-Watchdog'
$log=Join-Path $base 'windows_watchdog.log'
function LogLine($m){ Add-Content -Path $log -Value ("{0:u} {1}" -f (Get-Date),$m) }
try {
 $state=Get-Content (Join-Path $base 'status.json') -Raw | ConvertFrom-Json
 if($state.status -in @('IDLE_QUEUE_EXHAUSTED','BLOCKED_REQUIRES_DIAGNOSIS','COMPLETE')){
  LogLine "Terminal/idle checkpoint: $($state.status). Disable until next explicit queue."; Disable-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue | Out-Null; exit 0
 }
 $active=((& wsl.exe -d Ubuntu-22.04 -- systemctl --user is-active drivescene-phase10-expanded.service 2>&1) -join '').Trim() -eq 'active'
 $hb=Get-Content (Join-Path $base 'heartbeat.json') -Raw | ConvertFrom-Json
 $age=[DateTimeOffset]::UtcNow.ToUnixTimeSeconds()-[double]$hb.unix
 if($active -and $age -lt 900){LogLine "Healthy $($hb.job), $age seconds."; exit 0}
 $wd=Join-Path $base 'windows_watchdog_status.json'; $attempts=0
 if(Test-Path $wd){$prev=Get-Content $wd -Raw | ConvertFrom-Json; if($prev.job -eq $state.job){$attempts=$prev.restarts}}
 if($attempts -ge 3){LogLine 'Bounded restart limit reached; scheduled research agent must inspect logs.'; Disable-ScheduledTask -TaskName $task | Out-Null; exit 2}
 LogLine "Stale/dead runner $($state.job); restarting from checkpoint."
 & wsl.exe -d Ubuntu-22.04 -- systemctl --user stop drivescene-phase10-expanded.service 2>&1 | Out-Null
 & wsl.exe -d Ubuntu-22.04 -- systemctl --user reset-failed drivescene-phase10-expanded.service 2>&1 | Out-Null
 & wsl.exe -d Ubuntu-22.04 -- systemd-run --user --unit=drivescene-phase10-expanded --property=Restart=on-abnormal --property=RestartSec=20s /home/michael/DriveScene/.venv-phase2/bin/python -u /home/michael/DriveScene-phase10/src/v2/phase10_expanded_supervisor.py 2>&1 | ForEach-Object {LogLine $_}
 @{job=$state.job;restarts=($attempts+1);last_restart=(Get-Date).ToString('o')} | ConvertTo-Json | Set-Content $wd
} catch {LogLine "Watchdog exception: $_"; exit 1}
