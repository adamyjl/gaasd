[CmdletBinding()]
param([switch]$VerifyPPU)

# Run on the SSH client. The TCP probe executes on the Windows relay.
$ErrorActionPreference = 'Stop'
$relay = 'Administrator@47.110.142.63'
$bastion = 'root@172.30.61.195:22224'
$target = 'root@172.25.17.33'
$probe = @'
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$client = [Net.Sockets.TcpClient]::new()
try {
    $connect = $client.ConnectAsync('172.30.61.195', 22224)
    if (-not $connect.Wait(5000)) { throw 'TCP connection timed out' }
    $stream = $client.GetStream()
    $stream.ReadTimeout = 5000
    $reader = [IO.StreamReader]::new($stream)
    $banner = $reader.ReadLine()
    if ($banner -notmatch '^SSH-2\.0-') { throw 'No SSH v2 banner received' }
    Write-Output "Windows relay -> VPN bastion OK ($banner)"
} catch {
    [Console]::Error.WriteLine("Windows relay -> VPN bastion failed: " + $_.Exception.Message)
    exit 1
} finally {
    $client.Dispose()
}
'@
$encoded = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($probe))
& ssh -a -T -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=8 $relay "powershell.exe -NoProfile -NonInteractive -EncodedCommand $encoded"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

if ($VerifyPPU) {
    # Both private hops use normal SSH host verification and authentication.
    $node = & ssh -a -T -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=90 -J "$relay,$bastion" $target hostname
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    if (($node -join '').Trim() -ne 'qcjd-ppu-02') { throw "Unexpected PPU host: $node" }
    Write-Output "PPU SSH login OK ($node)"
}
