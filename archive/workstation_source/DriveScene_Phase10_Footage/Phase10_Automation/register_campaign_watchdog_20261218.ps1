$ErrorActionPreference='Stop'
$path=Join-Path $env:USERPROFILE 'Downloads\DriveScene_Phase10_Footage\Phase10_Automation\phase10_campaign_watchdog_20261218.ps1'
$action=New-ScheduledTaskAction -Execute 'powershell.exe' -Argument ('-NoProfile -NonInteractive -ExecutionPolicy RemoteSigned -File "'+$path+'"')
$trigger=New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 5) -RepetitionDuration (New-TimeSpan -Hours 8)
$settings=New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 3)
Register-ScheduledTask -TaskName 'DriveScene-Phase10-Campaign-20261218-Watchdog' -Action $action -Trigger $trigger -Settings $settings -Description 'Bounded eight-hour recovery of private DriveScene Phase10 campaign; disables at terminal or deadline.' -User $env:USERNAME -RunLevel Limited -Force | Out-Null
Get-ScheduledTask -TaskName 'DriveScene-Phase10-Campaign-20261218-Watchdog' | Select-Object TaskName,State
Start-ScheduledTask -TaskName 'DriveScene-Phase10-Campaign-20261218-Watchdog'
