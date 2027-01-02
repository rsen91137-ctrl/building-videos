$ErrorActionPreference = 'Stop'
$dest = Join-Path (Split-Path $PSScriptRoot -Parent) '2027-01-02T17_23_09.mp4'
if (Test-Path -LiteralPath $dest) { throw "File already exists: $dest" }
$output = [IO.File]::Open("$dest.tmp",'CreateNew','Write')
try {
    foreach ($i in 1..11) {
        $part = [IO.File]::OpenRead((Join-Path $PSScriptRoot ('part-{0:D3}' -f $i)))
        try { $part.CopyTo($output) } finally { $part.Dispose() }
    }
} finally { $output.Dispose() }
$sha = [Security.Cryptography.SHA256]::Create()
$check = [IO.File]::OpenRead("$dest.tmp")
try { $digest = [BitConverter]::ToString($sha.ComputeHash($check)) } finally { $sha.Dispose(); $check.Dispose() }
if ($digest -ne 'DE-47-0F-AA-7A-9D-50-FE-7E-FD-BB-52-C7-64-6D-A3-BD-0A-ED-E4-C1-4E-25-D0-FE-43-CC-06-79-D8-67-AD') { throw 'Checksum mismatch. Check Git LFS downloads.' }
[IO.File]::Move("$dest.tmp",$dest)
Write-Host "Verified $dest"
