$ErrorActionPreference = 'Stop'
$dest = Join-Path (Split-Path $PSScriptRoot -Parent) '2027-01-02T14_13_35.mp4'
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
if ($digest -ne 'C3-96-98-7B-1B-93-B9-4F-DB-1C-B4-F4-33-48-22-F8-AC-CD-E8-E1-E2-7E-90-89-EF-C6-61-0C-87-95-BA-5D') { throw 'Checksum mismatch. Check Git LFS downloads.' }
[IO.File]::Move("$dest.tmp",$dest)
Write-Host "Verified $dest"
