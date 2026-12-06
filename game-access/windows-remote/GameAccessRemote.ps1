# Game Access Control 0.4.0 - administrator and data owner tool for Windows (remote).
#
# Administers game access on the Pop!_OS PC from this laptop, over SSH, with the same sign-in, electronic
# signatures, separation of duties and lockout as the tool on the PC. The PC's access service records every
# sign-in and signed change, with the note that it was made remotely over SSH from this laptop's address.
# Settings: %APPDATA%\GameAccessRemote\settings.json (written by setup-laptop.ps1).
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
[Windows.Forms.Application]::EnableVisualStyles()

$Version = "0.4.0"
$AppDir  = Join-Path $env:APPDATA "GameAccessRemote"
$SshLog  = Join-Path $AppDir "ssh.log"
$Settings = Get-Content (Join-Path $AppDir "settings.json") -Raw | ConvertFrom-Json
$Utf8 = New-Object Text.UTF8Encoding $false

$Actions  = [ordered]@{ grant = "Grant access"; suspend = "Suspend access"; restore = "Restore access"; revoke = "Revoke access";
                        unlock = "Clear lockout"; reject = "Reject request"; release = "Release save slot" }
$Meanings = @{ grant = "Approved: grant access to the game"; suspend = "Approved: suspend access to the game";
               restore = "Approved: restore access to the game"; revoke = "Approved: revoke access to the game";
               reject = "Rejected: access request"; unlock = "Approved: clear lockout";
               release = "Approved by the data owner: release campaign save slot for erase or overwrite" }
$ShowNames = @("Everything", "Game starts (allowed, refused, cancelled)", "Requests and decisions", "Signed changes",
               "Refused, failed, locked and warnings", "Administrator sign-ins", "Remote (over SSH)")

function Test-Show($name, $r) {
    switch ($name) {
        "Game starts (allowed, refused, cancelled)" { return ($r.action -like "game start*") }
        "Requests and decisions" { return ([bool]$r.request_id -or $r.action -like "*request*") }
        "Signed changes" { return [bool]$r.signer }
        "Refused, failed, locked and warnings" { return (@("failed", "denied", "locked", "warning") -contains $r.result) }
        "Administrator sign-ins" { return ($r.action -like "*admin sign*") }
        "Remote (over SSH)" { return ($r.detail -like "*over SSH*") }
        default { return $true }
    }
}

# ---------------------------------------------------------------- the SSH link (one session, one JSON line per request)
$script:proc = $null
function Start-Link {
    $psi = New-Object Diagnostics.ProcessStartInfo
    $psi.FileName = $Settings.ssh
    $psi.Arguments = "-T -i `"$($Settings.key)`" -o BatchMode=yes -o StrictHostKeyChecking=yes -o ServerAliveInterval=30 " +
                     "-E `"$SshLog`" $($Settings.admin)@$($Settings.host)"
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    $psi.RedirectStandardInput = $true
    $psi.RedirectStandardOutput = $true
    $psi.StandardOutputEncoding = $Utf8
    $script:proc = [Diagnostics.Process]::Start($psi)
}
function Invoke-Gac($request) {
    if (-not $script:proc -or $script:proc.HasExited) { Start-Link }
    $bytes = $Utf8.GetBytes(($request | ConvertTo-Json -Compress -Depth 5) + "`n")
    $script:proc.StandardInput.BaseStream.Write($bytes, 0, $bytes.Length)
    $script:proc.StandardInput.BaseStream.Flush()
    $line = $script:proc.StandardOutput.ReadLine()
    if ($null -eq $line) {
        $why = if (Test-Path $SshLog) { (Get-Content $SshLog -Tail 3) -join "`n" } else { "" }
        throw "The PC at $($Settings.host) didn't answer over SSH.`n$why"
    }
    return ($line | ConvertFrom-Json)
}

# ---------------------------------------------------------------- state and helpers
$script:token = $null; $script:admin = $null; $script:rows = @(); $script:shown = @()
function Say($text, $title = "Game Access Control") { [void][Windows.Forms.MessageBox]::Show($text, $title) }
function Call($request) {
    $request["token"] = $script:token
    try { $r = Invoke-Gac $request } catch { Say "The access service isn't reachable:`n$($_.Exception.Message)"; return $null }
    if ($r.result -eq "expired") { Say $r.message; $script:token = $null; Show-Login; return $null }
    return $r
}
function New-List($columns) {
    $lv = New-Object Windows.Forms.ListView
    $lv.View = "Details"; $lv.FullRowSelect = $true; $lv.MultiSelect = $false; $lv.GridLines = $true; $lv.HideSelection = $false
    $lv.Dock = "Fill"
    foreach ($c in $columns) { [void]$lv.Columns.Add($c[0], $c[1]) }
    return $lv
}
function Add-Row($lv, $values, $tag = $null) {
    $item = New-Object Windows.Forms.ListViewItem([string]$values[0])
    for ($i = 1; $i -lt $values.Count; $i++) { [void]$item.SubItems.Add([string]$values[$i]) }
    $item.Tag = $tag
    [void]$lv.Items.Add($item)
}
function New-Button($text, $handler) {
    $b = New-Object Windows.Forms.Button
    $b.Text = $text; $b.AutoSize = $true; $b.Margin = New-Object Windows.Forms.Padding(3)
    $b.Add_Click($handler)
    return $b
}
function New-Bar { $p = New-Object Windows.Forms.FlowLayoutPanel; $p.Dock = "Bottom"; $p.AutoSize = $true; return $p }

# ---------------------------------------------------------------- main window
$form = New-Object Windows.Forms.Form
$form.Text = "Game Access Control $Version - administrator and data owner (remote: $($Settings.host))"
$form.Size = New-Object Drawing.Size(1180, 700)
$form.StartPosition = "CenterScreen"

$top = New-Object Windows.Forms.FlowLayoutPanel; $top.Dock = "Top"; $top.AutoSize = $true
$status = New-Object Windows.Forms.Label; $status.AutoSize = $true; $status.Text = "Not signed in."
$status.Margin = New-Object Windows.Forms.Padding(6, 9, 20, 3)
$top.Controls.AddRange(@($status, (New-Button "Refresh" { Refresh-All }), (New-Button "Sign out and close" { $form.Close() })))

$tabs = New-Object Windows.Forms.TabControl; $tabs.Dock = "Fill"

# Users
$tabUsers = New-Object Windows.Forms.TabPage "Users"
$users = New-List @(@("Account", 140), @("Full name", 200), @("Access", 110), @("Admin", 60), @("Data owner", 90), @("Failed passwords", 120), @("Locked until", 110))
$ub = New-Bar
foreach ($a in @("grant", "suspend", "restore", "revoke", "unlock")) {
    $b = New-Button ($Actions[$a] + "...") {
        if ($users.SelectedItems.Count -eq 0) { Say "Choose an account first."; return }
        Show-Sign $this.Tag $users.SelectedItems[0].Text ""
    }
    $b.Tag = $a; $ub.Controls.Add($b)
}
$tabUsers.Controls.AddRange(@($users, $ub))

# Requests
$tabReqs = New-Object Windows.Forms.TabPage "Requests"
$reqs = New-List @(@("Request", 150), @("Account", 100), @("Requested", 140), @("Type", 130), @("Reason", 330), @("State", 80), @("Decided by", 100))
$slotsLine = New-Object Windows.Forms.Label; $slotsLine.AutoSize = $true; $slotsLine.Text = "Campaign save slots: -"
$rb = New-Bar
$decide = {
    if ($reqs.SelectedItems.Count -eq 0) { Say "Choose a request first."; return }
    $it = $reqs.SelectedItems[0]
    $user = $it.SubItems[1].Text; $kind = $it.SubItems[3].Text; $state = $it.SubItems[5].Text
    if ($state -ne "pending") { Say "That request has already been decided."; return }
    $action = $this.Tag
    if ($action -eq "approve") { $action = if ($kind -like "erase slot*") { "release" } else { "grant" } }
    Show-Sign $action $user $it.Text
}
$ba = New-Button "Approve..." $decide; $ba.Tag = "approve"
$br = New-Button "Reject..." $decide;  $br.Tag = "reject"
$rb.Controls.AddRange(@($ba, $br, $slotsLine))
$tabReqs.Controls.AddRange(@($reqs, $rb))

# Access trail
$tabTrail = New-Object Windows.Forms.TabPage "Access trail"
$bar = New-Object Windows.Forms.FlowLayoutPanel; $bar.Dock = "Top"; $bar.AutoSize = $true
$lblShow = New-Object Windows.Forms.Label; $lblShow.Text = "Show"; $lblShow.AutoSize = $true; $lblShow.Margin = New-Object Windows.Forms.Padding(3, 8, 3, 3)
$show = New-Object Windows.Forms.ComboBox; $show.DropDownStyle = "DropDownList"; $show.Width = 280
[void]$show.Items.AddRange($ShowNames); $show.SelectedIndex = 0
$show.Add_SelectedIndexChanged({ Fill-Trail })
$lblCont = New-Object Windows.Forms.Label; $lblCont.Text = "Contains"; $lblCont.AutoSize = $true; $lblCont.Margin = New-Object Windows.Forms.Padding(12, 8, 3, 3)
$contains = New-Object Windows.Forms.TextBox; $contains.Width = 160
$contains.Add_TextChanged({ Fill-Trail })
$bar.Controls.AddRange(@($lblShow, $show, $lblCont, $contains,
    (New-Button "Verify trail" { Verify-Trail }), (New-Button "Export CSV..." { Export-Trail }), (New-Button "Save review report..." { Save-Report })))
$trail = New-List @(@("Local time", 150), @("Event ID", 200), @("Account", 90), @("Action", 220), @("Object", 120), @("Result", 70), @("Signed by", 90), @("Detail", 420))
$verifyLine = New-Object Windows.Forms.Label; $verifyLine.Dock = "Bottom"; $verifyLine.Height = 22
$verifyLine.Text = "Integrity: not checked yet in this session."
$tabTrail.Controls.AddRange(@($trail, $verifyLine, $bar))

$tabs.TabPages.AddRange(@($tabUsers, $tabReqs, $tabTrail))
$form.Controls.AddRange(@($tabs, $top))

# ---------------------------------------------------------------- data
function Refresh-All {
    if (-not $script:token) { return }
    $ov = Call @{ cmd = "admin_overview" }; if (-not $ov) { return }
    $tr = Call @{ cmd = "admin_trail" };    if (-not $tr) { return }
    $users.Items.Clear()
    foreach ($u in $ov.users) {
        Add-Row $users @($u.user, $u.name, $u.status, $(if ($u.admin) { "yes" } else { "" }), $(if ($u.owner) { "yes" } else { "" }), $(if ($u.failures) { $u.failures } else { "" }), $u.locked_until)
    }
    $reqs.Items.Clear()
    $ids = @($ov.requests.PSObject.Properties | ForEach-Object { $_.Name } | Sort-Object -Descending)
    foreach ($rid in $ids) {
        $r = $ov.requests.$rid
        $kind = if ($r.type -eq "erase slot") { "erase slot $($r.slot)" } elseif ($r.type) { $r.type } else { "access" }
        Add-Row $reqs @($rid, $r.user, $r.time, $kind, $r.reason, $r.state, $r.by)
    }
    $slots = @($ov.slots | ForEach-Object { "$($_.slot) $($_.state) ($($_.files) files)" })
    $slotsLine.Text = "Campaign save slots: " + $(if ($slots.Count) { $slots -join "; " } else { "not configured" })
    $script:rows = @($tr.rows)
    Fill-Trail
}
function Fill-Trail {
    $name = [string]$show.SelectedItem; $text = $contains.Text.ToLower()
    $script:shown = @($script:rows | Where-Object {
        (Test-Show $name $_) -and (-not $text -or ((($_.PSObject.Properties | ForEach-Object { [string]$_.Value }) -join " ").ToLower().Contains($text)))
    })
    $trail.BeginUpdate(); $trail.Items.Clear()
    for ($i = $script:shown.Count - 1; $i -ge 0; $i--) {
        $r = $script:shown[$i]
        Add-Row $trail @($r.time_local, $r.event_id, $r.person, $r.action, $r.object, $r.result, $r.signer, $(if ($r.detail) { $r.detail } else { $r.reason }))
    }
    $trail.EndUpdate()
}

# ---------------------------------------------------------------- dialogs
function New-Dialog($title, $w, $h) {
    $d = New-Object Windows.Forms.Form
    $d.Text = $title; $d.Size = New-Object Drawing.Size($w, $h); $d.StartPosition = "CenterParent"
    $d.FormBorderStyle = "FixedDialog"; $d.MaximizeBox = $false; $d.MinimizeBox = $false
    return $d
}
function Add-Label($d, $text, $x, $y, $w = 0) {
    $l = New-Object Windows.Forms.Label; $l.Text = $text; $l.Location = New-Object Drawing.Point($x, $y)
    if ($w) { $l.Size = New-Object Drawing.Size($w, 40) } else { $l.AutoSize = $true }
    $d.Controls.Add($l); return $l
}
function Add-Box($d, $x, $y, $w, [bool]$secret = $false) {
    $t = New-Object Windows.Forms.TextBox; $t.Location = New-Object Drawing.Point($x, $y); $t.Width = $w
    $t.UseSystemPasswordChar = $secret; $d.Controls.Add($t); return $t
}

function Show-Login {
    $d = New-Dialog "Administrator sign-in" 430 250
    Add-Label $d "Sign in as an administrator or a data owner on the PC ($($Settings.host)).`nSign-ins are recorded in the access trail, with this laptop's address." 14 12 | Out-Null
    Add-Label $d "Account" 14 66 | Out-Null
    $u = Add-Box $d 170 63 230; $u.Text = $Settings.admin
    Add-Label $d "Password" 14 98 | Out-Null
    $p = Add-Box $d 170 95 230 $true
    $note = Add-Label $d "" 14 128 390
    $ok = New-Object Windows.Forms.Button; $ok.Text = "Sign in"; $ok.Location = New-Object Drawing.Point(320, 172)
    $d.Controls.Add($ok); $d.AcceptButton = $ok
    $ok.Add_Click({
        try { $r = Invoke-Gac @{ cmd = "admin_login"; admin = $u.Text.Trim(); password = $p.Text } }
        catch { $note.Text = $_.Exception.Message; return }
        finally { $p.Text = "" }
        if ($r.result -eq "ok") {
            $script:token = $r.token; $script:admin = $u.Text.Trim()
            $status.Text = "Signed in as $($script:admin) ($($r.name)), $($r.role), remotely over SSH to $($Settings.host)."
            $d.Tag = "ok"; $d.Close()
        } elseif ($r.result -eq "wrong") { $note.Text = "Wrong password. $($r.left) attempt(s) left before the account is locked." }
        elseif ($r.result -eq "locked") { $note.Text = "This account is locked until $($r.until)." }
        else { $note.Text = $(if ($r.message) { $r.message } else { "Sign-in refused." }) }
    })
    $d.Add_Shown({ $p.Focus() })
    [void]$d.ShowDialog($form)
    if ($d.Tag -ne "ok") { $form.Close(); return }
    Refresh-All
}

function Show-Sign($action, $target, $rid) {
    $d = New-Dialog "Electronic signature" 600 290
    $what = "$($Meanings[$action]) for account '$target'" + $(if ($rid) { " (request $rid)" } else { "" })
    $lbl = Add-Label $d "$what`n`nSigner: $($script:admin)`nDate and time: recorded when you sign`nMeaning: $($Meanings[$action])" 14 12
    Add-Label $d "Reason (required)" 14 112 | Out-Null
    $reason = Add-Box $d 170 109 400
    Add-Label $d "Password for $($script:admin)" 14 144 | Out-Null
    $p = Add-Box $d 170 141 400 $true
    $note = Add-Label $d "" 14 172 560
    $ok = New-Object Windows.Forms.Button; $ok.Text = "Sign"; $ok.Location = New-Object Drawing.Point(495, 214)
    $d.Controls.Add($ok); $d.AcceptButton = $ok
    $ok.Add_Click({
        $r = Call @{ cmd = "admin_change"; action = $action; target = $target; request_id = $rid; reason = $reason.Text;
                     signer = $script:admin; password = $p.Text }
        $p.Text = ""
        if (-not $r) { $d.Close(); return }
        if ($r.result -eq "ok") { $d.Close(); Say "Recorded as $($r.event_id).`nAccess status now: $($r.status)." "Signed and recorded"; Refresh-All }
        elseif ($r.result -eq "wrong") { $note.Text = "Wrong password. $($r.left) attempt(s) left before the account is locked." }
        elseif ($r.result -eq "locked") { $d.Close(); Say "Your administrator account is locked after too many wrong passwords." "Locked"; $form.Close() }
        else { $note.Text = $(if ($r.message) { $r.message } else { "Not accepted." }) }
    })
    [void]$d.ShowDialog($form)
}

# ---------------------------------------------------------------- trail tools
function Verify-Trail {
    $r = Call @{ cmd = "admin_verify" }; if (-not $r) { return }
    $line = if ($r.ok) { "PASSED - $($r.count) events; hash chain, sequence and anchors intact" }
            else { "FAILED - $(@($r.findings).Count) finding(s): " + ((@($r.findings) | Select-Object -First 3) -join "; ") }
    $verifyLine.Text = "Integrity ($(Get-Date -Format 'HH:mm:ss')): $line"
    Refresh-All
}
function Ask-SavePath($name, $filter) {
    $dlg = New-Object Windows.Forms.SaveFileDialog; $dlg.FileName = $name; $dlg.Filter = $filter
    if ($dlg.ShowDialog($form) -eq "OK") { return $dlg.FileName } else { return $null }
}
function Export-Trail {
    if (-not $script:shown.Count) { return }
    $path = Ask-SavePath ("access-trail_" + (Get-Date -Format "yyyy-MM-dd_HHmm") + ".csv") "CSV (*.csv)|*.csv"
    if (-not $path) { return }
    $head = @("# Game Access Control $Version access trail export (remote, from $env:COMPUTERNAME)",
              "# Exported $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') by administrator $($script:admin)",
              "# Show: $($show.SelectedItem); contains '$($contains.Text)'", "# $($verifyLine.Text)")
    $csv = $script:shown | ConvertTo-Csv -NoTypeInformation
    [IO.File]::WriteAllText($path, (($head + $csv) -join "`r`n") + "`r`n", $Utf8)
    $status.Text = "Exported $($script:shown.Count) events to $path"
}
function Wrap([string]$text, [int]$width, [string]$first, [string]$rest) {
    $out = @(); $line = $first
    foreach ($w in ($text -split " ")) {
        if ($line.Trim() -and ($line.Length + 1 + $w.Length) -gt $width) { $out += $line; $line = $rest + $w }
        elseif ($line.Trim()) { $line += " " + $w } else { $line += $w }
    }
    $out += $line; return $out
}
function Save-Report {
    if (-not $script:shown.Count) { return }
    $path = Ask-SavePath ("access-review_" + (Get-Date -Format "yyyy-MM-dd_HHmm") + ".txt") "Text (*.txt)|*.txt"
    if (-not $path) { return }
    $title = "Game Access Control - access trail review report"
    $s = $script:shown
    $out = @($title, ("=" * $title.Length),
             "Generated:  $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') on $env:COMPUTERNAME with GameAccessRemote $Version (remote)",
             "Filter:     show $($show.SelectedItem); contains '$($contains.Text)'",
             "Events:     $($s.Count) ($($s[0].event_id) to $($s[$s.Count - 1].event_id))",
             "Integrity:  $(if ($verifyLine.Text -like 'Integrity (*') { $verifyLine.Text -replace '^Integrity \((.*?)\): ', 'checked at $1: ' } else { 'not checked in this session' })", "")
    foreach ($r in $s) {
        $out += "$($r.time_local)  $($r.event_id)"
        $who = if ($r.full_name) { "$($r.person) ($($r.full_name))" } else { $r.person }
        $out += Wrap "${who}: $($r.action) - $($r.object) - $($r.result)" 90 "    " "    "
        $extra = @()
        if ($r.request_id) { $extra += "request $($r.request_id)" }
        if ($r.reason) { $extra += "reason: $($r.reason)" }
        if ($r.signer) { $extra += "SIGNED by $($r.signer) ($($r.signer_name)) at $($r.time_local); meaning: $($r.meaning)" }
        if ($r.detail) { $extra += $r.detail }
        foreach ($e in $extra) { $out += Wrap $e 90 "    " "      " }
    }
    $out += @("", "Review", "------", "Reviewed by: ______________________________   Date: ______________", "",
              "Signature:   ______________________________", "",
              "Printed from the access trail. The trail itself is the record;", "this report is a copy for review.", "")
    [IO.File]::WriteAllText($path, ($out -join "`r`n"), $Utf8)
    $status.Text = "Review report saved to $path (prints on US Letter)"
}

# ---------------------------------------------------------------- run
$form.Add_Shown({ Show-Login })
$form.Add_FormClosing({
    if ($script:token) { try { [void](Invoke-Gac @{ cmd = "admin_logout"; token = $script:token }) } catch { } }
    if ($script:proc -and -not $script:proc.HasExited) { try { $script:proc.StandardInput.Close(); $script:proc.WaitForExit(3000) | Out-Null } catch { } }
})
[void][Windows.Forms.Application]::Run($form)
