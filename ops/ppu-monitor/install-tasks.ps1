param([ValidateSet('All','Collector','Web')][string]$Component='All')
$ErrorActionPreference = 'Stop'
$root = 'C:\ProgramData\GAASD-PPU-Monitor'
$exe = Join-Path $root 'runtime\python.exe'
$config = @"
Host ppu-jump
    HostName 172.30.61.195
    Port 22224
Host ppu-node
    HostName 172.25.17.33
    ProxyJump ppu-jump
Host ppu-jump ppu-node
    User root
    BatchMode yes
    ForwardAgent no
    IdentitiesOnly yes
    IdentityFile C:/Users/Administrator/.ssh/id_rsa
    UserKnownHostsFile C:/Users/Administrator/.ssh/known_hosts
    StrictHostKeyChecking yes
    ConnectTimeout 6
    ServerAliveInterval 5
    ServerAliveCountMax 1
"@
[IO.File]::WriteAllText((Join-Path $root 'private\ssh_config'),$config,[Text.Encoding]::ASCII)
$trigger = New-ScheduledTaskTrigger -AtStartup
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 99 -RestartInterval (New-TimeSpan -Minutes 1) -StartWhenAvailable -MultipleInstances IgnoreNew
foreach ($task in @(
    @{Name='GAASD-PPU-Collector';Role='Collector';Script='collect.py'},
    @{Name='GAASD-PPU-Web';Role='Web';Script='web.py'}
)) {
    if ($Component -ne 'All' -and $task.Role -ne $Component) {continue}
    if ($task.Role -eq 'Collector') {
        $principal = New-ScheduledTaskPrincipal -UserId "$env:COMPUTERNAME\Administrator" -LogonType S4U -RunLevel Highest
    } else {
        $principal = New-ScheduledTaskPrincipal -UserId 'NT AUTHORITY\LOCAL SERVICE' -LogonType ServiceAccount
    }
    $action = New-ScheduledTaskAction -Execute $exe -Argument ('-E -s -B "' + $root + '\app\' + $task.Script + '"') -WorkingDirectory (Join-Path $root 'app')
    Register-ScheduledTask -TaskName $task.Name -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force | Out-Null
    Start-ScheduledTask -TaskName $task.Name
}
