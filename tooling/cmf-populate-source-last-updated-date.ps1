<#
.SYNOPSIS
Populates source.last-updated-date on CMF-compliant YAML artifacts when missing or null.

.DESCRIPTION
Scans a CMF YAML file or directory of YAML files. Non CMF-compliant files are
ignored. For compliant artifacts, source.last-updated-date is set only when
missing, empty, or null. Value is derived from file last-write time in GMT-5
(YYYY-MM-DD).

.PARAMETER InputPath
YAML file or directory to process.

.PARAMETER Recurse
Recursively scan directories for YAML files.

.PARAMETER DryRun
Preview changes without writing files.

.PARAMETER LogPath
Optional log file path.

.EXAMPLE
.\tooling\cmf-populate-source-last-updated-date.ps1 -InputPath .\examples -Recurse
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [Alias('Input')]
    [ValidateNotNullOrEmpty()]
    [string]$InputPath,

    [switch]$Recurse,

    [switch]$DryRun,

    [string]$LogPath
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

. (Join-Path -Path (Split-Path -Parent $PSCommandPath) -ChildPath 'cmf-tooling-common.ps1')
$logContext = Initialize-LogContext -LogPath $LogPath -DryRun:$DryRun -ScriptName 'cmf-populate-source-last-updated-date.ps1'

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

    $sourceLines = [System.Collections.Generic.List[string]]::new()
    foreach ($line in $parsed.SegmentByKey['source']) {
        $sourceLines.Add($line)
    }

    $lastUpdatedDate = Format-DateGmtMinus5 -UtcDateTime $file.LastWriteTimeUtc
    $changed = Set-SourceChildFieldIfMissingOrNull `
        -SourceLines $sourceLines `
        -FieldName 'last-updated-date' `
        -Value $lastUpdatedDate `
        -InsertAfterPreference @('created-date', 'created-by')

    if (-not $changed) {
        Write-RunLog -LogContext $logContext -Message ("NOOP: {0}" -f $file.FullName)
        continue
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
