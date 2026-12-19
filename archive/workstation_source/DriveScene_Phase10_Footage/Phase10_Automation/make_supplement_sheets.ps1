$dir=Join-Path $env:USERPROFILE 'Downloads\DriveScene_Phase10_Footage\Phase10_Automation'
$s=Get-Content (Join-Path $dir 'phase10_review_sheets.py') -Raw
$s=$s.Replace('Phase10_Research_Run_v1','Phase10_Research_Supplement_v1').Replace('assert len(rows)==120','assert len(rows)==30').Replace('range(4):','range(1):').Replace('range(12):','range(3):')
$s | Set-Content -Encoding UTF8 (Join-Path $dir 'phase10_supplement_review_sheets.py')
& wsl.exe -d Ubuntu-22.04 -- /home/michael/DriveScene/.venv-phase2/bin/python /mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage/Phase10_Automation/phase10_supplement_review_sheets.py raw
& wsl.exe -d Ubuntu-22.04 -- /home/michael/DriveScene/.venv-phase2/bin/python /mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage/Phase10_Automation/phase10_supplement_review_sheets.py paired
