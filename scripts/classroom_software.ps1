param(
    [ValidateSet("check", "verify", "launch")]
    [string]$Action = "check",

    [ValidateSet("mindplus", "lasermaker", "bambu-studio", "openscad")]
    [string]$Product,

    [string]$InstallerPath,
    [string]$ConfirmInstall
)

$ErrorActionPreference = "Stop"

$ProductInfo = @{
    "mindplus" = @{
        DisplayPattern = "Mind\+|MindPlus"
        SignerPattern = '(?:^|,\s*)CN="?Zhiwei Robotics Corp\."?(?=,|$)'
        BaselineVersion = "1.8.1"
        RecommendedVersion = "V1.8.1 RC3.0"
        ConfirmPhrase = "确认安装 Mind+"
        RunningProcessNames = @("Mind+", "MindPlus")
        KnownSha256 = @()
        Executables = @(
            "$env:LOCALAPPDATA\Programs\Mind+\Mind+.exe",
            "$env:ProgramFiles\Mind+\Mind+.exe"
        )
    }
    "lasermaker" = @{
        DisplayPattern = "LaserMaker"
        SignerPattern = '(?:^|,\s*)CN="?东莞市雷宇激光设备有限公司"?(?=,|$)'
        BaselineVersion = "2.1.7"
        ConfirmPhrase = "确认安装 LaserMaker"
        RunningProcessNames = @("LaserMaker")
        KnownSha256 = @(
            "317864C03E2055B5D1224D8C132D811B47FACAFC625A5B3D7CB5BA3E03D847F4"
        )
        Executables = @(
            "$env:ProgramFiles\LaserMaker\Bin\LaserMaker.exe",
            "$env:ProgramFiles\LaserMaker\LaserMaker.exe",
            "${env:ProgramFiles(x86)}\LaserMaker\Bin\LaserMaker.exe"
        )
    }
    "bambu-studio" = @{
        DisplayPattern = "Bambu Studio|BambuStudio"
        SignerPattern = '(?:^|,\s*)CN="?Shanghai Lunkuo Technology Co\., Ltd"?(?=,|$)'
        BaselineVersion = "2.7.1.62"
        ConfirmPhrase = "确认安装 Bambu Studio"
        RunningProcessNames = @("bambu-studio")
        KnownSha256 = @(
            "699FDA3727E8451B763FA00F37E3F8F5970D6D60F6E49E5F9A9A03170375E406"
        )
        Executables = @(
            "$env:ProgramFiles\Bambu Studio\bambu-studio.exe",
            "$env:LOCALAPPDATA\Programs\Bambu Studio\bambu-studio.exe"
        )
    }
    "openscad" = @{
        DisplayPattern = "OpenSCAD"
        SignerPattern = $null
        BaselineVersion = "2021.01"
        ConfirmPhrase = "确认安装 OpenSCAD"
        RunningProcessNames = @("openscad")
        AllowUnsignedWithKnownHash = $true
        KnownSha256 = @(
            "FBE1E590E1AF2AF863F5D92BD263EB4644D0EE29352E3AB566366E87A8F6ED12"
        )
        Executables = @(
            "$env:ProgramFiles\OpenSCAD\openscad.exe",
            "${env:ProgramFiles(x86)}\OpenSCAD\openscad.exe",
            "$env:LOCALAPPDATA\Programs\OpenSCAD\openscad.exe"
        )
    }
}

function Write-Result {
    param([object]$Value, [int]$ExitCode = 0)
    $Value | ConvertTo-Json -Depth 8
    exit $ExitCode
}

function Get-SignatureInfo {
    param([string]$Path)
    $signature = Get-AuthenticodeSignature -LiteralPath $Path
    [PSCustomObject]@{
        status = $signature.Status.ToString()
        subject = if ($signature.SignerCertificate) { $signature.SignerCertificate.Subject } else { $null }
        thumbprint = if ($signature.SignerCertificate) { $signature.SignerCertificate.Thumbprint } else { $null }
    }
}

function Find-Executable {
    param([string]$ProductName, [object[]]$RegistryEntries)

    $info = $ProductInfo[$ProductName]
    foreach ($entry in $RegistryEntries) {
        if ($entry.InstallLocation) {
            $names = if ($ProductName -eq "mindplus") { @("Mind+.exe", "MindPlus.exe") } `
                     elseif ($ProductName -eq "lasermaker") { @("LaserMaker.exe", "Bin\LaserMaker.exe") } `
                     elseif ($ProductName -eq "bambu-studio") { @("bambu-studio.exe") } `
                     else { @("openscad.exe") }
            foreach ($name in $names) {
                $candidate = Join-Path $entry.InstallLocation $name
                if (Test-Path -LiteralPath $candidate -PathType Leaf) { return $candidate }
            }
        }
    }
    foreach ($candidate in $info.Executables) {
        if ($candidate -and (Test-Path -LiteralPath $candidate -PathType Leaf)) { return $candidate }
    }
    return $null
}

function Get-RunningProduct {
    param([string]$ProductName)

    foreach ($processName in $ProductInfo[$ProductName].RunningProcessNames) {
        foreach ($process in @(Get-Process -Name $processName -ErrorAction SilentlyContinue)) {
            try { $path = $process.Path } catch { $path = $null }
            if ($path -and (Test-Path -LiteralPath $path -PathType Leaf)) {
                return [PSCustomObject]@{
                    path = $path
                    window_title = $process.MainWindowTitle
                }
            }
        }
    }
    return $null
}

function Get-LaserMakerVersion {
    param([string]$ExecutablePath)

    $exeDirectory = Split-Path -Parent $ExecutablePath
    $roots = @($exeDirectory, (Split-Path -Parent $exeDirectory)) | Select-Object -Unique
    foreach ($root in $roots) {
        $versionFile = Join-Path $root "Resources\Data\vercfg.ini"
        if (-not (Test-Path -LiteralPath $versionFile -PathType Leaf)) { continue }
        $versionLine = Get-Content -LiteralPath $versionFile -ErrorAction SilentlyContinue |
            Where-Object { $_ -match '^VER_INFO\s*=\s*(.+)$' } |
            Select-Object -First 1
        if ($versionLine -match '^VER_INFO\s*=\s*(.+)$') {
            return $Matches[1].Trim().TrimStart('V', 'v')
        }
    }
    return $null
}

function Convert-ToVersionValue {
    param([string]$Text)

    if (-not $Text) { return $null }
    $numbers = @([regex]::Matches($Text, '\d+') | ForEach-Object {
        $parsed = 0
        if ([int]::TryParse($_.Value, [ref]$parsed)) { $parsed }
    })
    if ($numbers.Count -eq 0) { return $null }
    $parts = @($numbers | Select-Object -First 4)
    while ($parts.Count -lt 4) { $parts += 0 }
    try { return [version]($parts -join '.') } catch { return $null }
}

function Select-HighestVersionText {
    param([object[]]$Candidates)

    $ranked = @()
    foreach ($candidate in @($Candidates)) {
        if (-not $candidate) { continue }
        $value = Convert-ToVersionValue -Text ([string]$candidate)
        if ($null -ne $value) {
            $ranked += [PSCustomObject]@{
                text = [string]$candidate
                value = $value
            }
        }
    }
    if ($ranked.Count -eq 0) { return $null }
    return ($ranked | Sort-Object -Property value -Descending | Select-Object -First 1).text
}

function Get-SystemReadiness {
    $systemDriveName = $env:SystemDrive.TrimEnd(':')
    $systemDrive = Get-PSDrive -Name $systemDriveName -ErrorAction SilentlyContinue
    $freeGb = if ($systemDrive) { [math]::Round($systemDrive.Free / 1GB, 2) } else { $null }
    $osVersion = [Environment]::OSVersion.Version
    $isSupportedWindows = $osVersion.Major -ge 10
    $is64Bit = [Environment]::Is64BitOperatingSystem
    $hasSpace = $null -ne $freeGb -and $freeGb -ge 10

    [PSCustomObject]@{
        windows_version = $osVersion.ToString()
        windows_10_or_11 = $isSupportedWindows
        operating_system_64bit = $is64Bit
        system_drive = "$systemDriveName`:"
        free_space_gb = $freeGb
        minimum_free_space_gb = 10
        meets_requirements = ($isSupportedWindows -and $is64Bit -and $hasSpace)
    }
}

function Get-InstalledProducts {
    $uninstallRoots = @(
        "HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*",
        "HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*",
        "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*"
    )
    $entries = @()
    foreach ($root in $uninstallRoots) {
        $entries += Get-ItemProperty -Path $root -ErrorAction SilentlyContinue
    }

    $results = @()
    foreach ($name in @("mindplus", "lasermaker", "bambu-studio", "openscad")) {
        $pattern = $ProductInfo[$name].DisplayPattern
        $matches = @($entries | Where-Object { $_.DisplayName -and $_.DisplayName -match $pattern })
        $runningProduct = Get-RunningProduct -ProductName $name
        $exe = if ($runningProduct) { $runningProduct.path } else {
            Find-Executable -ProductName $name -RegistryEntries $matches
        }
        $version = $null
        $company = $null
        $signature = $null
        if ($exe) {
            $versionInfo = (Get-Item -LiteralPath $exe).VersionInfo
            $version = if ($versionInfo.ProductVersion) { $versionInfo.ProductVersion } else { $versionInfo.FileVersion }
            if ($name -eq "lasermaker") {
                $laserMakerVersion = Get-LaserMakerVersion -ExecutablePath $exe
                if ($laserMakerVersion) { $version = $laserMakerVersion }
            }
            $company = $versionInfo.CompanyName
            $signature = Get-SignatureInfo -Path $exe
            if (-not $version -and $matches.Count -gt 0) { $version = $matches[0].DisplayVersion }
            if (-not $company -and $matches.Count -gt 0) { $company = $matches[0].Publisher }
        } elseif ($matches.Count -gt 0) {
            $version = $matches[0].DisplayVersion
            $company = $matches[0].Publisher
        }
        # Some Windows installers leave an older executable file version or a
        # second stale uninstall entry. Prefer the highest valid version found
        # across the executable and all matching install records.
        $registryVersions = @($matches | ForEach-Object { $_.DisplayVersion })
        $version = Select-HighestVersionText -Candidates (@($version) + $registryVersions)
        $baselineVersion = $ProductInfo[$name].BaselineVersion
        $recommendedVersion = $ProductInfo[$name].RecommendedVersion
        $installedVersionValue = Convert-ToVersionValue -Text $version
        $baselineVersionValue = Convert-ToVersionValue -Text $baselineVersion
        $baselineMet = $null -ne $installedVersionValue -and
            $null -ne $baselineVersionValue -and
            $installedVersionValue -ge $baselineVersionValue
        $results += [PSCustomObject]@{
            product = $name
            installed = ($matches.Count -gt 0 -or $null -ne $exe)
            display_name = if ($matches.Count -gt 0) { $matches[0].DisplayName } else { $null }
            version = $version
            baseline_version = $baselineVersion
            recommended_version = $recommendedVersion
            baseline_met = $baselineMet
            classroom_status = if ($matches.Count -eq 0 -and $null -eq $exe) { "not-installed" } `
                elseif ($null -eq $installedVersionValue) { "unknown-version" } `
                elseif ($baselineMet) { "baseline-met" } `
                else { "upgrade-required" }
            publisher = $company
            executable = $exe
            running = ($null -ne $runningProduct)
            window_title = if ($runningProduct) { $runningProduct.window_title } else { $null }
            signature = $signature
        }
    }
    return $results
}

function Test-Installer {
    param([string]$ProductName, [string]$Path)

    if (-not $ProductName) { throw "Product is required for verify or launch." }
    if (-not $Path) { throw "InstallerPath is required for verify or launch." }
    $resolved = (Resolve-Path -LiteralPath $Path).Path
    $extension = [System.IO.Path]::GetExtension($resolved).ToLowerInvariant()
    if ($extension -notin @(".exe", ".msi")) {
        throw "Only an extracted EXE or MSI installer can be verified. Extract ZIP files first."
    }

    $signature = Get-SignatureInfo -Path $resolved
    $sha256 = (Get-FileHash -LiteralPath $resolved -Algorithm SHA256).Hash
    $expectedSigner = $ProductInfo[$ProductName].SignerPattern
    $knownHashes = @($ProductInfo[$ProductName].KnownSha256)
    $hashRequired = $knownHashes.Count -gt 0
    $hashTrusted = -not $hashRequired -or $knownHashes -contains $sha256
    $allowUnsignedWithKnownHash = [bool]$ProductInfo[$ProductName].AllowUnsignedWithKnownHash
    $signatureTrusted = if ($allowUnsignedWithKnownHash) {
        $signature.status -eq "NotSigned" -and $hashTrusted
    } else {
        $signature.status -eq "Valid" -and $signature.subject -match $expectedSigner
    }
    $trusted = $signatureTrusted -and $hashTrusted
    [PSCustomObject]@{
        product = $ProductName
        path = $resolved
        size_bytes = (Get-Item -LiteralPath $resolved).Length
        sha256 = $sha256
        hash_required = $hashRequired
        hash_trusted = $hashTrusted
        known_sha256 = $knownHashes
        signature_trusted = $signatureTrusted
        unsigned_allowed_only_with_known_hash = $allowUnsignedWithKnownHash
        signature = $signature
        expected_signer_pattern = $expectedSigner
        trusted = $trusted
    }
}

try {
    if ($Action -eq "check") {
        Write-Result ([PSCustomObject]@{
            action = "check"
            success = $true
            system = Get-SystemReadiness
            products = @(Get-InstalledProducts)
            note = "Detection is read-only. Start each app for final verification."
        })
    }

    $verification = Test-Installer -ProductName $Product -Path $InstallerPath
    if ($Action -eq "verify") {
        Write-Result ([PSCustomObject]@{
            action = "verify"
            success = $verification.trusted
            verification = $verification
        }) $(if ($verification.trusted) { 0 } else { 2 })
    }

    if (-not $verification.trusted) {
        throw "Installer signature, exact publisher, or required SHA-256 is not trusted."
    }
    $expectedConfirmation = $ProductInfo[$Product].ConfirmPhrase
    if ($ConfirmInstall -cne $expectedConfirmation) {
        throw "Confirmation mismatch. ConfirmInstall must exactly equal '$expectedConfirmation'."
    }

    $extension = [System.IO.Path]::GetExtension($verification.path).ToLowerInvariant()
    if ($extension -eq ".msi") {
        $process = Start-Process -FilePath "msiexec.exe" `
            -ArgumentList @("/i", ('"' + $verification.path + '"')) -PassThru
    } else {
        $process = Start-Process -FilePath $verification.path -PassThru
    }
    Write-Result ([PSCustomObject]@{
        action = "launch"
        success = $true
        installer_launched = $true
        process_id = $process.Id
        verification = $verification
        install_completed = $false
        note = "The visible installer was launched. Completion must be checked after the installer exits."
    })
} catch {
    Write-Result ([PSCustomObject]@{
        action = $Action
        success = $false
        installer_launched = $false
        error = $_.Exception.Message
    }) 1
}
