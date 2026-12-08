# Governance Console G0.2.0 - set up this Windows laptop to work with captain's orders on the Pop!_OS PC.
#
# Step 1 (before the PC):  powershell -ExecutionPolicy Bypass -File setup-laptop.ps1
#     Makes this laptop's SSH key and puts its public half on the Desktop (governance-laptop-key.pub) to copy to the PC.
# Step 2 (after the PC):   powershell -ExecutionPolicy Bypass -File setup-laptop.ps1 -PcAddress 192.168.0.20
#     Checks the PC's identity against the fingerprint the PC printed, saves the settings and makes a Desktop shortcut.
param([string]$PcAddress = "", [string]$Accounts = "towner,tquality")
$ErrorActionPreference = "Stop"

$ssh    = Join-Path $env:WINDIR "System32\OpenSSH\ssh.exe"
$keygen = Join-Path $env:WINDIR "System32\OpenSSH\ssh-keygen.exe"
if (-not (Test-Path $ssh)) {
    Write-Host "The Windows SSH client isn't installed. Settings > System > Optional features > Add a feature > 'OpenSSH Client', then run this again." -ForegroundColor Yellow
    exit 1
}
$appDir = Join-Path $env:APPDATA "GovernanceConsole"
$sshDir = Join-Path $env:USERPROFILE ".ssh"
$key    = Join-Path $sshDir "governance_ed25519"
New-Item -ItemType Directory -Force -Path $appDir, $sshDir | Out-Null

if (-not (Test-Path $key)) {
    Write-Host "==> Making this laptop's key for the Governance Console"
    & $keygen -q -t ed25519 -f $key -N '""' -C "governance console laptop $env:COMPUTERNAME"
    if ($LASTEXITCODE -ne 0) { throw "ssh-keygen failed" }
}
# Only this Windows account may read the private key (ssh refuses keys others can read)
& icacls $key /inheritance:r /grant:r "$($env:USERNAME):(R)" | Out-Null
$pubOnDesktop = Join-Path ([Environment]::GetFolderPath("Desktop")) "governance-laptop-key.pub"
Copy-Item "$key.pub" $pubOnDesktop -Force
Write-Host "Public key: $pubOnDesktop"
Write-Host "  (Safe to copy by USB stick or email: it's the public half. The private half never leaves this laptop.)"

if (-not $PcAddress) {
    Write-Host ""
    Write-Host "Next: on the PC, run  sudo bash remote-setup.sh --key governance-laptop-key.pub"
    Write-Host "Then run this again with -PcAddress and the address the PC printed."
    exit 0
}

$list = @($Accounts -split "," | ForEach-Object { $_.Trim() } | Where-Object { $_ })
Write-Host ""
Write-Host "==> Checking the PC's identity (and that this laptop's key is accepted for $($list[0]))"
# Connect once with ssh itself, recording the PC's host key in a temporary file only. The key can only start
# gov-relay, which ends at once because nothing is sent (-n).
$tmp = [IO.Path]::GetTempFileName()
$ErrorActionPreference = "Continue"
$out = & $ssh -n -T -i $key -o BatchMode=yes -o StrictHostKeyChecking=accept-new -o "UserKnownHostsFile=$tmp" `
       -o ConnectTimeout=10 "$($list[0])@$PcAddress" 2>&1 | ForEach-Object { "$_" }
$code = $LASTEXITCODE
$ErrorActionPreference = "Stop"
if ((Get-Item $tmp).Length -eq 0) { throw "No answer from $PcAddress on port 22. Is the PC on, and on the same network?`n$($out -join "`n")" }
if ($code -ne 0) {
    Write-Host "The PC answered but didn't accept this laptop's key:" -ForegroundColor Yellow
    $out | ForEach-Object { Write-Host "  $_" }
    Write-Host "Check that remote-setup.sh was run on the PC with this laptop's governance-laptop-key.pub."
}
Write-Host "The PC at $PcAddress says its fingerprint is:"
& $keygen -lf $tmp
$answer = Read-Host "Is that the same fingerprint the PC printed at the end of remote-setup.sh? (yes/no)"
if ($answer -ne "yes") { Remove-Item $tmp; Write-Host "Stopped. Don't connect until they match." -ForegroundColor Yellow; exit 1 }
$known = Join-Path $sshDir "known_hosts"
Get-Content $tmp | Add-Content -Encoding ascii $known
Remove-Item $tmp

$settings = [ordered]@{ host = $PcAddress; accounts = $list; key = $key; ssh = $ssh;
                        labs = @("Star Trek: Voyager - Across the Unknown") } | ConvertTo-Json
[IO.File]::WriteAllText((Join-Path $appDir "settings.json"), $settings, (New-Object Text.UTF8Encoding $false))
Copy-Item (Join-Path $PSScriptRoot "GovernanceConsole.ps1") $appDir -Force

$lnk = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path ([Environment]::GetFolderPath("Desktop")) "Governance Console.lnk"))
$lnk.TargetPath = "powershell.exe"
$lnk.Arguments = "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$(Join-Path $appDir 'GovernanceConsole.ps1')`""
$lnk.Description = "Change control for lab systems on the Pop!_OS PC, over SSH"
$lnk.Save()
Write-Host ""
Write-Host "PASS - ready. Open 'Governance Console' on the Desktop." -ForegroundColor Green
