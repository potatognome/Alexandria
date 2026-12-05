<#
.SYNOPSIS
Populates and validates source.path on CMF-compliant YAML artifacts.

.DESCRIPTION
Scans a CMF YAML file or directory of YAML files. Non CMF-compliant files are
ignored. For compliant artifacts, source.path is populated when missing, empty,
or null using the file path relative to the project root (git root). If an
existing value appears invalid or does not match the expected relative path,
the script warns and prompts before replacing it.

.PARAMETER InputPath
YAML file or directory to process.

.PARAMETER Recurse
Recursively scan directories for YAML files.

.PARAMETER Force
Automatically replace invalid or mismatched source.path values without prompting.

.PARAMETER DryRun
Preview changes without writing files.

.PARAMETER LogPath
Optional log file path.

.EXAMPLE
.\tooling\cmf-populate-source-path.ps1 -InputPath .\examples -Recurse

.EXAMPLE
.\tooling\cmf-populate-source-path.ps1 -InputPath .\examples -Recurse -Force
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [Alias('Input')]
    [ValidateNotNullOrEmpty()]
    [string]$InputPath,

    [switch]$Recurse,

    [switch]$Force,

    [switch]$DryRun,

    [string]$LogPath
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

. (Join-Path -Path (Split-Path -Parent $PSCommandPath) -ChildPath 'cmf-tooling-common.ps1')
$logContext = Initialize-LogContext -LogPath $LogPath -DryRun:$DryRun -ScriptName 'cmf-populate-source-path.ps1'

function Is-InvalidSourcePathValue {
    param([Parameter(Mandatory = $true)][string]$Value)

    if ($Value.Trim().Length -eq 0 -or $Value -eq 'null' -or $Value -eq '~') {
        return $true
    }

    if ($Value -match '^[A-Za-z]:\\') {
        return $true
    }

    if ($Value.Contains('\')) {
        return $true
    }

    return $false
}

$targets = @(Get-CmfYamlTargets -InputPath $InputPath -Recurse:$Recurse)
if ($targets.Count -eq 0) {
    Write-Warning 'No YAML files found to process.'
    Write-RunLog -LogContext $logContext -Message 'No YAML files found to process.'
    Save-RunLog -LogContext $logContext
    exit 0
}

$utf8NoBom = [System.Text.UTF8Encoding]::new($false)
$updated = 0
$skipped = 0

foreach ($file in $targets) {
    $text = [System.IO.File]::ReadAllText($file.FullName)
    $parsed = Get-CmfSegments -Text $text
    if (-not $parsed.IsCompliant) {
        $skipped++
        Write-Warning "Skipping non CMF-compliant file: $($file.FullName) ($($parsed.Reason))"
        Write-RunLog -LogContext $logContext -Message ("SKIP non-compliant: {0} ({1})" -f $file.FullName, $parsed.Reason)
        continue
    }

    $root = Get-ProjectRoot -FullPath $file.FullName
    if ($null -eq $root) {
        $skipped++
        Write-Warning "Skipping file without discoverable project root (.git): $($file.FullName)"
        Write-RunLog -LogContext $logContext -Message ("SKIP no-project-root: {0}" -f $file.FullName)
        continue
    }

    $expectedPath = Get-RelativeUnixPath -RootPath $root -FullPath $file.FullName
    $sourceLines = [System.Collections.Generic.List[string]]::new()
    foreach ($line in $parsed.SegmentByKey['source']) {
        $sourceLines.Add($line)
    }

    $state = Get-SourceChildFieldState -SourceLines $sourceLines -FieldName 'path'
    $doUpdate = $false

    if (-not $state.Exists -or (Is-InvalidSourcePathValue -Value ([string]$state.Value))) {
        $doUpdate = $true
    }
    elseif ($state.Value -ne $expectedPath) {
        Write-Warning "source.path mismatch in $($file.FullName)`n  current: $($state.Value)`n  expected: $expectedPath"
        Write-RunLog -LogContext $logContext -Message ("MISMATCH path: {0} current={1} expected={2}" -f $file.FullName, $state.Value, $expectedPath)
        if ($Force -or $DryRun) {
            $doUpdate = $true
        }
        else {
            $reply = Read-Host "Replace source.path with expected value? [y/N]"
            if ($reply -match '^(y|yes)$') {
                $doUpdate = $true
            }
        }
    }

    if (-not $doUpdate) {
        Write-RunLog -LogContext $logContext -Message ("NOOP: {0}" -f $file.FullName)
        continue
    }

    if ($state.Exists) {
        [void](Set-SourceChildField -SourceLines $sourceLines -FieldName 'path' -Value $expectedPath -InsertAfterPreference @('last-updated-date', 'created-date', 'created-by'))
    }
    else {
        [void](Set-SourceChildFieldIfMissingOrNull -SourceLines $sourceLines -FieldName 'path' -Value $expectedPath -InsertAfterPreference @('last-updated-date', 'created-date', 'created-by'))
    }

    $parsed.SegmentByKey['source'] = $sourceLines
    $output = Join-CmfSegments -SegmentByKey $parsed.SegmentByKey
    if (-not $DryRun) {
        [System.IO.File]::WriteAllText($file.FullName, $output, $utf8NoBom)
        Write-RunLog -LogContext $logContext -Message ("UPDATE: {0}" -f $file.FullName)
    }
    else {
        Write-RunLog -LogContext $logContext -Message ("DRYRUN UPDATE: {0}" -f $file.FullName)
    }
    $updated++
    Write-Output $file.FullName
}

Write-Verbose ("Updated: {0}; Skipped non-compliant: {1}" -f $updated, $skipped)
Write-RunLog -LogContext $logContext -Message ("SUMMARY updated={0} skipped_non_compliant={1} dryrun={2}" -f $updated, $skipped, [bool]$DryRun)
Save-RunLog -LogContext $logContext
