$ErrorActionPreference='Stop'
$base=Join-Path $env:USERPROFILE 'Downloads\DriveScene_Phase10_Footage\Phase10_Campaign_20261218_1045'
$task='DriveScene-Phase10-Campaign-20261218-Watchdog'
$unit='drivescene-phase10-campaign-20261218'
$runner='/home/michael/DriveScene-phase10/src/v2/phase10_campaign_supervisor.py'
$python='/home/michael/DriveScene/.venv-phase2/bin/python'
$run='/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage/Phase10_Campaign_20261218_1045'
$log=Join-Path $base 'windows_watchdog.log'
function LogLine($m){ Add-Content -Path $log -Value ("{0:u} {1}" -f (Get-Date),$m) }
try {
 $state=Get-Content (Join-Path $base 'status.json') -Raw | ConvertFrom-Json
 $protocol=Get-Content (Join-Path $base 'protocol.json') -Raw | ConvertFrom-Json
 $now=[DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
 if($state.status -in @('COMPLETE','CHECKPOINTED_WITH_BLOCKERS') -or $now -ge [double]$protocol.deadline_unix -or (Test-Path (Join-Path $base 'STOP'))){
  if($state.status -notin @('COMPLETE','CHECKPOINTED_WITH_BLOCKERS')){LogLine 'Deadline or STOP marker; supervisor handles orderly stop; do not restart.'}
  else {LogLine "Terminal checkpoint: $($state.status)"}
  Disable-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue | Out-Null
  exit 0
 }
 $active=((& wsl.exe -d Ubuntu-22.04 -- systemctl --user is-active "$unit.service" 2>&1) -join '').Trim() -eq 'active'
 $age=999999
 if(Test-Path (Join-Path $base 'heartbeat.json')){$hb=Get-Content (Join-Path $base 'heartbeat.json') -Raw | ConvertFrom-Json;$age=$now-[double]$hb.unix}
 if($active -and $age -lt 600){LogLine "Healthy heartbeat: $age seconds";exit 0}
 $wd=Join-Path $base 'windows_watchdog_status.json';$attempts=0
 if(Test-Path $wd){$attempts=(Get-Content $wd -Raw | ConvertFrom-Json).restarts}
 if($attempts -ge 3){LogLine 'Recovery limit reached; leave logs and checkpoints for diagnosis';Disable-ScheduledTask -TaskName $task | Out-Null;exit 2}
 @{restarts=($attempts+1);last_restart=(Get-Date).ToString('o')} | ConvertTo-Json | Set-Content $wd
 LogLine "Supervisor stale/dead, attempt $($attempts+1) of 3."
 & wsl.exe -d Ubuntu-22.04 -- systemctl --user stop "$unit.service" 2>&1 | ForEach-Object {LogLine $_}
 & wsl.exe -d Ubuntu-22.04 -- systemctl --user reset-failed "$unit.service" 2>&1 | ForEach-Object {LogLine $_}
 & wsl.exe -d Ubuntu-22.04 -- systemd-run --user "--unit=$unit" --property=Restart=no --property=KillMode=control-group $python -u $runner $run 2>&1 | ForEach-Object {LogLine $_}
} catch {LogLine "Watchdog exception: $_";exit 1}
