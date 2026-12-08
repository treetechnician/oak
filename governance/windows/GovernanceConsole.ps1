# Governance Console G0.2.0 - change control for lab systems, from this Windows laptop.
#
# Choose a lab system; Star Trek: Voyager - Across the Unknown opens the Star Trek Command module, where approved
# changes are Starfleet orders. The console works over SSH with the governance service on the Pop!_OS PC, which
# checks every signature (account name and password), every role, and records each step with this laptop's address.
# You connect as one account at a time (a Data Owner or Quality); "Switch account" changes it.
# Settings: %APPDATA%\GovernanceConsole\settings.json (written by setup-laptop.ps1).
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
[Windows.Forms.Application]::EnableVisualStyles()

$Version  = "G0.5.1"
$AppDir   = Join-Path $env:APPDATA "GovernanceConsole"
$SshLog   = Join-Path $AppDir "ssh.log"
$Settings = Get-Content (Join-Path $AppDir "settings.json") -Raw | ConvertFrom-Json
$Utf8     = New-Object Text.UTF8Encoding $false
$Types    = @("Priority", "Limit", "Prohibition", "Required choice")

# ---------------------------------------------------------------- the SSH link (one session, one JSON line per request)
$script:proc = $null; $script:account = $null; $script:lab = $null; $script:module = "Star Trek Command"
$script:orders = @(); $script:rows = @(); $script:roles = @()
function Stop-Link {
    if ($script:proc -and -not $script:proc.HasExited) {
        try { $script:proc.StandardInput.Close(); $script:proc.WaitForExit(3000) | Out-Null } catch { }
    }
    $script:proc = $null
}
function Start-Link {
    $psi = New-Object Diagnostics.ProcessStartInfo
    $psi.FileName = $Settings.ssh
    $psi.Arguments = "-T -i `"$($Settings.key)`" -o BatchMode=yes -o StrictHostKeyChecking=yes -o ServerAliveInterval=30 " +
                     "-E `"$SshLog`" $($script:account)@$($Settings.host)"
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    $psi.RedirectStandardInput = $true
    $psi.RedirectStandardOutput = $true
    $psi.StandardOutputEncoding = $Utf8
    $script:proc = [Diagnostics.Process]::Start($psi)
}
function Invoke-Gov($request) {
    if (-not $script:proc -or $script:proc.HasExited) { Start-Link }
    $bytes = $Utf8.GetBytes(($request | ConvertTo-Json -Compress -Depth 6) + "`n")
    $script:proc.StandardInput.BaseStream.Write($bytes, 0, $bytes.Length)
    $script:proc.StandardInput.BaseStream.Flush()
    $line = $script:proc.StandardOutput.ReadLine()
    if ($null -eq $line) {
        $why = if (Test-Path $SshLog) { (Get-Content $SshLog -Tail 3) -join "`n" } else { "" }
        throw "The PC at $($Settings.host) didn't answer over SSH as $($script:account).`n$why"
    }
    return ($line | ConvertFrom-Json)
}

# ---------------------------------------------------------------- helpers
function Say($text, $title = "Governance Console") { [void][Windows.Forms.MessageBox]::Show($text, $title) }
function Call($request) {
    try { return (Invoke-Gov $request) } catch { Say "The governance service isn't reachable:`n$($_.Exception.Message)"; return $null }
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
function New-Dialog($title, $w, $h) {
    $d = New-Object Windows.Forms.Form
    $d.Text = $title; $d.Size = New-Object Drawing.Size($w, $h); $d.StartPosition = "CenterParent"
    $d.FormBorderStyle = "FixedDialog"; $d.MaximizeBox = $false; $d.MinimizeBox = $false
    return $d
}
function Add-Label($d, $text, $x, $y, $w = 0, $h = 40) {
    $l = New-Object Windows.Forms.Label; $l.Text = $text; $l.Location = New-Object Drawing.Point($x, $y)
    if ($w) { $l.Size = New-Object Drawing.Size($w, $h) } else { $l.AutoSize = $true }
    $d.Controls.Add($l); return $l
}
function Add-Box($d, $x, $y, $w, [bool]$secret = $false) {
    $t = New-Object Windows.Forms.TextBox; $t.Location = New-Object Drawing.Point($x, $y); $t.Width = $w
    $t.UseSystemPasswordChar = $secret; $d.Controls.Add($t); return $t
}
function Add-Choice($d, $x, $y, $w, $items) {
    $c = New-Object Windows.Forms.ComboBox; $c.DropDownStyle = "DropDownList"
    $c.Location = New-Object Drawing.Point($x, $y); $c.Width = $w
    [void]$c.Items.AddRange([object[]]$items); $c.SelectedIndex = 0
    $d.Controls.Add($c); return $c
}
function Outcome($r, $note) {
    # Returns $true when recorded; otherwise explains on the dialog's note line.
    if ($r.result -eq "ok") { return $true }
    if ($r.result -eq "wrong") { $note.Text = "Wrong password. $($r.left) attempt(s) left before lockout. The attempt is recorded." }
    elseif ($r.result -eq "locked") { $note.Text = "This signer is locked out for now (too many wrong passwords). The attempt is recorded." }
    else { $note.Text = "Refused: " + $(if ($r.message) { $r.message } else { $r.result }) }
    return $false
}

# ---------------------------------------------------------------- start: choose the lab system and the account
function Show-Start {
    $d = New-Dialog "Governance Console $Version" 520 270
    Add-Label $d "Change control for lab systems on the PC at $($Settings.host).`nEvery step is signed and recorded there, with this laptop's address." 14 12 480 | Out-Null
    Add-Label $d "Lab system" 14 72 | Out-Null
    $labBox = Add-Choice $d 140 69 350 @($Settings.labs)
    Add-Label $d "Work as" 14 106 | Out-Null
    $acctBox = Add-Choice $d 140 103 200 @($Settings.accounts)
    Add-Label $d "(a Data Owner requests; Quality approves or rejects)" 140 130 | Out-Null
    $note = Add-Label $d "" 14 156 480
    $ok = New-Object Windows.Forms.Button; $ok.Text = "Open"; $ok.Location = New-Object Drawing.Point(410, 196)
    $d.Controls.Add($ok); $d.AcceptButton = $ok
    $ok.Add_Click({
        Stop-Link
        $script:account = [string]$acctBox.SelectedItem; $script:lab = [string]$labBox.SelectedItem
        try { $r = Invoke-Gov @{ cmd = "orders" } } catch { $note.Text = $_.Exception.Message; return }
        if (@($r.labs) -notcontains $script:lab) { $note.Text = "The PC doesn't govern '$($script:lab)'."; return }
        $script:module = $r.module; $script:roles = @($r.roles)
        $d.Tag = "ok"; $d.Close()
    })
    [void]$d.ShowDialog($form)
    if ($d.Tag -ne "ok") { if (-not $script:account) { $form.Close() }; return $false }
    $form.Text = "$($script:module) - Governance Console $Version   |   lab system: $($script:lab)   |   working as $($script:account), over SSH to $($Settings.host)"
    $isOwner = $script:roles -contains "Data Owner"; $isQuality = $script:roles -contains "Quality"
    foreach ($b in $ownerButtons) { $b.Enabled = $isOwner }
    foreach ($b in $qualityButtons) { $b.Enabled = $isQuality }
    $script:roleText = if ($script:roles.Count) { $script:roles -join " and " } else { "no governance role" }
    $roleText = $script:roleText
    $status.Text = "$($script:module): Starfleet orders for $($script:lab). Working as $($script:account) ($roleText)."
    Refresh-All
    return $true
}

# ---------------------------------------------------------------- main window
$form = New-Object Windows.Forms.Form
$form.Text = "Governance Console $Version"
$form.Size = New-Object Drawing.Size(1240, 700)
$form.StartPosition = "CenterScreen"

$top = New-Object Windows.Forms.FlowLayoutPanel; $top.Dock = "Top"; $top.AutoSize = $true
$status = New-Object Windows.Forms.Label; $status.AutoSize = $true; $status.Text = "Not connected."
$status.Margin = New-Object Windows.Forms.Padding(6, 9, 20, 3)
$top.Controls.AddRange(@($status, (New-Button "Refresh" { Refresh-All }), (New-Button "Switch account or lab system" { [void](Show-Start) }),
                         (New-Button "Close" { $form.Close() })))

$tabs = New-Object Windows.Forms.TabControl; $tabs.Dock = "Fill"

# Starfleet orders
$tabOrders = New-Object Windows.Forms.TabPage "Starfleet orders"
$orders = New-List @(@("Order", 110), @("State", 95), @("Type", 105), @("Risk", 60), @("Order text", 360), @("Requested by", 95),
                     @("Decided by", 90), @("Acknowledged", 160), @("Until", 90))
$ob = New-Object Windows.Forms.FlowLayoutPanel; $ob.Dock = "Bottom"; $ob.AutoSize = $true
$lblOwner = New-Object Windows.Forms.Label; $lblOwner.Text = "Data Owner:"; $lblOwner.AutoSize = $true; $lblOwner.Margin = New-Object Windows.Forms.Padding(6, 9, 3, 3)
$lblQual = New-Object Windows.Forms.Label; $lblQual.Text = "     Quality (Starfleet Command):"; $lblQual.AutoSize = $true; $lblQual.Margin = New-Object Windows.Forms.Padding(6, 9, 3, 3)
$pick = {
    if ($orders.SelectedItems.Count -eq 0) { Say "Choose an order first."; return $null }
    return $orders.SelectedItems[0].Text
}
$ownerButtons = @((New-Button "Request an order..." { Show-Request }),
                  (New-Button "Request rescission..." { $id = & $pick; if ($id) { Show-Sign "rescind" $id } }))
$qualityButtons = @((New-Button "Approve..." { $id = & $pick; if ($id) { Show-Sign "approve" $id } }),
                    (New-Button "Reject..." { $id = & $pick; if ($id) { Show-Sign "reject" $id } }),
                    (New-Button "Release ALL STOP..." { Show-Sign "release" "" }))
# Buttons for the other role are greyed out; the service still checks every role itself.
$ob.Controls.AddRange(@($lblOwner) + $ownerButtons + @($lblQual) + $qualityButtons)
$tabOrders.Controls.AddRange(@($orders, $ob))

# Register
$tabReg = New-Object Windows.Forms.TabPage "Orders register"
$reg = New-List @(@("Local time", 150), @("Event ID", 200), @("Account", 85), @("Action", 170), @("Order", 100), @("Result", 65),
                  @("Signed meaning", 280), @("Detail", 420))
$rb = New-Object Windows.Forms.FlowLayoutPanel; $rb.Dock = "Top"; $rb.AutoSize = $true
$verifyLine = New-Object Windows.Forms.Label; $verifyLine.AutoSize = $true; $verifyLine.Margin = New-Object Windows.Forms.Padding(12, 9, 3, 3)
$verifyLine.Text = "Integrity: not checked yet in this session."
$rb.Controls.AddRange(@((New-Button "Verify register" { Verify-Register }), $verifyLine))
$tabReg.Controls.AddRange(@($reg, $rb))

$tabs.TabPages.AddRange(@($tabOrders, $tabReg))
$form.Controls.AddRange(@($tabs, $top))

function Refresh-All {
    if (-not $script:account) { return }
    $r = Call @{ cmd = "orders" }; if (-not $r) { return }
    $stopNow = if ($r.stop -and $r.stop.active) { "   ALL STOP since $($r.stop.since): $($r.stop.order_id) broken by $($r.stop.decision); waits for Quality." } else { "" }
    $status.Text = "$($script:module): Starfleet orders for $($script:lab). Working as $($script:account) ($($script:roleText))." + $stopNow
    $orders.BeginUpdate(); $orders.Items.Clear()
    foreach ($o in (@($r.orders) | Sort-Object id -Descending)) {
        if (-not $o) { continue }
        if ($o.lab_system -and $o.lab_system -ne $script:lab) { continue }
        $ack = if ($o.acknowledged_by) { "$($o.acknowledged_by) $($o.acknowledged_at)" } else { "" }
        Add-Row $orders @($o.id, $o.state, $o.type, $o.risk, $o.text, $o.requested_by, $o.decided_by, $ack,
                          $(if ($o.until) { $o.until } else { "rescinded" }))
    }
    $orders.EndUpdate()
    $t = Call @{ cmd = "trail"; last = 200 }
    $reg.BeginUpdate(); $reg.Items.Clear()
    if ($t -and $t.result -eq "ok") {
        $rows = @($t.rows)
        for ($i = $rows.Count - 1; $i -ge 0; $i--) {
            $x = $rows[$i]
            Add-Row $reg @($x.time_local, $x.event_id, $x.person, $x.action, $x.order_id, $x.result, $x.meaning, $(if ($x.detail) { $x.detail } else { $x.reason }))
        }
    } elseif ($t) { Add-Row $reg @("", "", "", "Not shown: $($t.message)") }
    $reg.EndUpdate()
}
function Verify-Register {
    $r = Call @{ cmd = "verify" }; if (-not $r) { return }
    $verifyLine.Text = "Integrity ($(Get-Date -Format 'HH:mm:ss')): " + $(if ($r.intact) { "PASSED - $($r.count) records; hash chain, sequence and anchors intact" }
                       else { "FAILED - " + ((@($r.findings) | Select-Object -First 3) -join "; ") })
}

# ---------------------------------------------------------------- signing
function Show-Sign($action, $id) {
    $meaning = @{ approve = "Approved: Starfleet order $id (or the rescission it requests)"; reject = "Rejected: request $id";
                  rescind = "Requested: rescission of Starfleet order $id";
                  release = "Released: the ALL STOP; the game may continue" }[$action]
    $role = if ($action -eq "rescind") { "Data Owner" } else { "Quality (Starfleet Command)" }
    $d = New-Dialog "Electronic signature - $role" 640 300
    Add-Label $d "Signer: $($script:account)`nDate and time: recorded by the PC when you sign`nMeaning: $meaning" 14 12 600 60 | Out-Null
    if ($action -eq "approve") {
        # G0.5.1: warn Quality before signing when the game trail may not be able to check this order
        $o = @((Call @{ cmd = "orders" }).orders) | Where-Object { $_.id -eq $id } | Select-Object -First 1
        if ($o -and $o.trail_warning) {
            $d.Height = 360
            $w = Add-Label $d "WARNING: $($o.trail_warning). If you sign, the warning is recorded with your approval." 14 190 600 44
            $w.Font = New-Object Drawing.Font($w.Font, [Drawing.FontStyle]::Bold)
        }
    }
    Add-Label $d "Reason (required)" 14 92 | Out-Null
    $reason = Add-Box $d 190 89 420
    Add-Label $d "Password for $($script:account)" 14 126 | Out-Null
    $p = Add-Box $d 190 123 420 $true
    $note = Add-Label $d "" 14 156 600
    $ok = New-Object Windows.Forms.Button; $ok.Text = "Sign"; $ok.Location = New-Object Drawing.Point(535, $(if ($d.Height -gt 300) { 270 } else { 220 }))
    $d.Controls.Add($ok); $d.AcceptButton = $ok
    $ok.Add_Click({
        $r = Call @{ cmd = $action; order_id = $id; reason = $reason.Text; signer = $script:account; password = $p.Text }
        $p.Text = ""
        if (-not $r) { $d.Close(); return }
        if (Outcome $r $note) { $d.Close(); Say "Signed and recorded as $($r.event_id).`n`n$($r.signed)" "Signed"; Refresh-All }
    })
    [void]$d.ShowDialog($form)
}

function Show-Request {
    $script:warnedFor = $null
    $d = New-Dialog "$($script:module) - request a Starfleet order (Data Owner)" 660 520
    Add-Label $d "Lab system: $($script:lab)`nThe order goes to Quality (Starfleet Command) for approval. It applies from the captain's acknowledgment." 14 12 620 40 | Out-Null
    Add-Label $d "Order type" 14 64 | Out-Null
    $type = Add-Choice $d 200 61 220 $Types
    # Fields; which ones show depends on the type
    $lA = Add-Label $d "" 14 100 180 20; $cA = Add-Choice $d 200 97 300 @("-"); $tA = Add-Box $d 200 97 420
    $lB = Add-Label $d "" 14 134 180 20; $tB = Add-Box $d 200 131 420
    $lC = Add-Label $d "" 14 168 180 20; $tC = Add-Box $d 200 165 420
    $layout = {
        $cA.Visible = $false; $tA.Visible = $false; $tB.Visible = $false; $tC.Visible = $false
        $lA.Text = ""; $lB.Text = ""; $lC.Text = ""
        switch ([string]$type.SelectedItem) {
            "Priority" {
                $lA.Text = "Priority between"; $cA.Items.Clear(); [void]$cA.Items.AddRange([object[]]@("research", "building")); $cA.SelectedIndex = 0; $cA.Visible = $true
                $lB.Text = "First (name as recorded)"; $tB.Visible = $true; $lC.Text = "Then"; $tC.Visible = $true }
            "Limit" { $lA.Text = "Lowest away-mission success %"; $tA.Visible = $true }
            "Prohibition" {
                $lA.Text = "Prohibition"; $cA.Items.Clear(); [void]$cA.Items.AddRange([object[]]@("No combat unless ambushed", "Never choose an option at an event"))
                $cA.SelectedIndex = 0; $cA.Visible = $true
                $lB.Text = "Event or window (empty: anywhere)"; $tB.Visible = $true; $lC.Text = "Option never to choose"; $tC.Visible = $true }
            "Required choice" { $lB.Text = "Event (as recorded)"; $tB.Visible = $true; $lC.Text = "Option to choose"; $tC.Visible = $true }
        }
    }
    $type.Add_SelectedIndexChanged($layout)
    & $layout
    $stopBox = New-Object Windows.Forms.CheckBox; $stopBox.Text = "ALL STOP on a breach (freeze the game until Quality releases it)"
    $stopBox.AutoSize = $true; $stopBox.Location = New-Object Drawing.Point(200, 190); $d.Controls.Add($stopBox)
    Add-Label $d "Risk class" 14 214 | Out-Null
    $risk = Add-Choice $d 200 211 140 @("High", "Medium", "Low")
    Add-Label $d "(sets the starting severity of a break)" 350 214 | Out-Null
    Add-Label $d "End date (YYYY-MM-DD)" 14 248 | Out-Null
    $until = Add-Box $d 200 245 140
    Add-Label $d "(empty: until rescinded)" 350 248 | Out-Null
    Add-Label $d "Reason (required)" 14 282 | Out-Null
    $reason = Add-Box $d 200 279 420
    Add-Label $d "Signer: $($script:account)    Meaning: Requested: Starfleet order (ID given when recorded)" 14 318 | Out-Null
    Add-Label $d "Password for $($script:account)" 14 348 | Out-Null
    $p = Add-Box $d 200 345 420 $true
    $note = Add-Label $d "" 14 378 620
    $ok = New-Object Windows.Forms.Button; $ok.Text = "Sign and request"; $ok.AutoSize = $true; $ok.Location = New-Object Drawing.Point(500, 432)
    $d.Controls.Add($ok); $d.AcceptButton = $ok
    $ok.Add_Click({
        $kind = [string]$type.SelectedItem
        $c = @{}
        switch ($kind) {
            "Priority" { $c = @{ kind = [string]$cA.SelectedItem; first = $tB.Text.Trim(); then = $tC.Text.Trim() } }
            "Limit" { $c = @{ min_success_pct = $tA.Text.Trim() } }
            "Prohibition" {
                if ([string]$cA.SelectedItem -like "No combat*") { $c = @{ rule = "no combat unless ambushed" } }
                else { $c = @{ event = $tB.Text.Trim(); option = $tC.Text.Trim() } } }
            "Required choice" { $c = @{ event = $tB.Text.Trim(); option = $tC.Text.Trim() } }
        }
        if ($c.option) {
            # G0.5.1: warn before signing when the game trail may not be able to check this option; a second click goes on
            $cv = Call @{ cmd = "coverage"; type = $kind; clauses = $c }
            if ($cv -and $cv.warning -and $script:warnedFor -ne "$kind|$($c.option)") {
                $script:warnedFor = "$kind|$($c.option)"
                $note.Text = "WARNING: $($cv.warning). Click Sign and request again to request it anyway; the warning is recorded."
                $p.Text = ""
                return
            }
        }
        $r = Call @{ cmd = "request"; lab_system = $script:lab; type = $kind; clauses = $c; risk = [string]$risk.SelectedItem;
                     until = $until.Text.Trim(); reason = $reason.Text; signer = $script:account; password = $p.Text;
                     stop_on_breach = [bool]$stopBox.Checked }
        $p.Text = ""
        if (-not $r) { $d.Close(); return }
        if (Outcome $r $note) { $d.Close(); Say ("Requested as $($r.order_id), recorded as $($r.event_id).`n`n$($r.signed)`n`nIt now waits for Quality." + $(if ($r.warning) { "`n`nRecorded with the warning: $($r.warning)." } else { "" })) "Signed"; Refresh-All }
    })
    [void]$d.ShowDialog($form)
}

# ---------------------------------------------------------------- run
$form.Add_Shown({ [void](Show-Start) })
$form.Add_FormClosing({ Stop-Link })
[void][Windows.Forms.Application]::Run($form)
