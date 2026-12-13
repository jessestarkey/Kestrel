# Logs off any break-glass session older than the AMP's limit. ID-4.6.3, under AMP
# Section 11. A scheduled task runs this as SYSTEM every few minutes.
param(
    [int]$Hours = 4,
    [string[]]$Accounts = @('kbg-directory', 'kbg-paw', 'Administrator')
)

$limit = (Get-Date).AddHours(-$Hours)
$lines = quser 2>$null | Select-Object -Skip 1
foreach ($line in $lines) {
    $fields = ($line.Trim() -replace '^>', '') -split '\s{2,}'
    $user = $fields[0]
    if ($Accounts -notcontains $user) { continue }
    # A disconnected session has no session name, so its ID sits one field earlier.
    if ($fields.Count -ge 6) { $id = $fields[2] } else { $id = $fields[1] }
    $logon = [datetime]::Parse($fields[-1])
    if ($logon -lt $limit) {
        logoff $id
        Write-EventLog -LogName Application -Source 'KESTREL Break-Glass' -EventId 4601 -EntryType Warning `
            -Message "Logged off break-glass account $user, signed on at $logon, after the $Hours hour limit."
    }
}
