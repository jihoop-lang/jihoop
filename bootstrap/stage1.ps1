#Requires -Version 5.1
# Build from the bundled Windows x64 seed, without an SDK or a shell glob.
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 2.0

$root = [IO.Directory]::GetParent($PSScriptRoot).FullName
$seed = [IO.Path]::Combine($PSScriptRoot, 'jihoop-x86_64-windows.exe')
$manifest = [IO.Path]::Combine($PSScriptRoot, 'SHA256SUMS')
$outDir = [IO.Path]::Combine($root, 'out')
$destination = [IO.Path]::Combine($outDir, 'jihoop.exe')

# Match one bare filename, accepting either sha256sum text or binary mode.
$entries = @(Get-Content -LiteralPath $manifest | Where-Object {
    $_ -cmatch '^[0-9a-fA-F]{64} [ *]jihoop-x86_64-windows\.exe$'
})
if ($entries.Count -ne 1) {
    throw 'Expected one checksum for jihoop-x86_64-windows.exe in bootstrap/SHA256SUMS.'
}
$actual = (Get-FileHash -LiteralPath $seed -Algorithm SHA256).Hash
if ($actual -ne $entries[0].Substring(0, 64)) {
    throw 'SHA-256 mismatch for bootstrap/jihoop-x86_64-windows.exe.'
}

Push-Location -LiteralPath $root
try {
    [void][IO.Directory]::CreateDirectory($outDir)
    $work = [IO.Path]::Combine($outDir, '.stage1-' + [IO.Path]::GetRandomFileName())
    $first = [IO.Path]::Combine($work, 'first.exe')
    $candidate = [IO.Path]::Combine($work, 'jihoop.exe')
    # Claim a new directory beside the destination for a same-volume rename.
    $null = New-Item -ItemType Directory -Path $work
    try {
        & $seed build selfhost -o $first
        if ($LASTEXITCODE -ne 0) {
            throw "Windows seed compilation failed with exit code $LASTEXITCODE."
        }
        & $first build selfhost -o $candidate
        if ($LASTEXITCODE -ne 0) {
            throw "Windows bootstrap failed with exit code $LASTEXITCODE."
        }
        $version = @(& $candidate --version)
        if ($LASTEXITCODE -ne 0 -or $version.Count -ne 1 -or
            $version[0] -cnotmatch '^jihoop [0-9]+\.[0-9]+\.[0-9]+([-+].+)?$') {
            throw 'The newly built Jihoop executable failed its version check.'
        }

        # Publish only after the complete executable has run successfully.
        if ([IO.File]::Exists($destination)) {
            $flags = [IO.File]::GetAttributes($destination)
            if ($flags -band ([IO.FileAttributes]::ReadOnly -bor [IO.FileAttributes]::ReparsePoint)) {
                throw 'Refusing to replace a read-only file or link at out/jihoop.exe.'
            }
            [IO.File]::Replace($candidate, $destination, [NullString]::Value)
        } else {
            [IO.File]::Move($candidate, $destination)
        }
        Write-Output $version[0]
        Write-Output 'Built out/jihoop.exe from the native Windows seed.'
    } finally {
        [IO.File]::Delete($candidate)
        [IO.File]::Delete($first)
        [IO.Directory]::Delete($work)
    }
} finally {
    Pop-Location
}
