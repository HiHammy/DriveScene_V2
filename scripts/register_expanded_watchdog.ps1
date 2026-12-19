$ErrorActionPreference='Stop'
$path=Join-Path $env:USERPROFILE 'Downloads\DriveScene_Phase10_Footage\Phase10_Automation\phase10_expanded_watchdog.ps1'
$action=New-ScheduledTaskAction -Execute 'powershell.exe' -Argument ('-NoProfile -NonInteractive -ExecutionPolicy RemoteSigned -File "'+$path+'"')
$trigger=New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 5) -RepetitionDuration (New-TimeSpan -Hours 24)
$settings=New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 3)
Register-ScheduledTask -TaskName 'DriveScene-Phase10-Expanded-Watchdog' -Action $action -Trigger $trigger -Settings $settings -Description 'Bounded private Phase10 expanded WSL checkpoint recovery; disables when idle or blocked; 24-hour window re-register for next batch.' -User $env:USERNAME -RunLevel Limited -Force | Out-Null
Get-ScheduledTask -TaskName 'DriveScene-Phase10-Expanded-Watchdog' | Select-Object TaskName,State
Start-ScheduledTask -TaskName 'DriveScene-Phase10-Expanded-Watchdog'
