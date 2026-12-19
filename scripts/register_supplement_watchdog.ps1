$ErrorActionPreference='Stop'
$dir=Join-Path $env:USERPROFILE 'Downloads\DriveScene_Phase10_Footage\Phase10_Automation'
$script=Get-Content (Join-Path $dir 'phase10_watchdog.ps1') -Raw
$script=$script.Replace('Phase10_Research_Run_v1','Phase10_Research_Supplement_v1').Replace('DriveScene-Phase10-Research-Watchdog','DriveScene-Phase10-Supplement-Watchdog').Replace('drivescene-phase10-run','drivescene-phase10-supplement').Replace('phase10_run.py','phase10_run_supplement.py')
$script | Set-Content (Join-Path $dir 'phase10_supplement_watchdog.ps1')
$register=Get-Content (Join-Path $dir 'register_watchdog.ps1') -Raw
$register=$register.Replace('phase10_watchdog.ps1','phase10_supplement_watchdog.ps1').Replace('DriveScene-Phase10-Research-Watchdog','DriveScene-Phase10-Supplement-Watchdog')
& ([ScriptBlock]::Create($register))
