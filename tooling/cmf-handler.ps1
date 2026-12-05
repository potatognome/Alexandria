<#
.SYNOPSIS
Applies a CMF content handler to one CMF YAML artifact or a directory of artifacts.

.DESCRIPTION
This framework performs deterministic structural transformation only.
It preserves existing CMF fields and delegates content augmentation to a selected
handler implementation in the handlers/ folder.

.PARAMETER Handler
Registered handler name. Current production option: markdown

.PARAMETER InputPath
Path to a CMF YAML file or directory containing CMF YAML files.

.PARAMETER Recurse
When InputPath is a directory, process files recursively.

.PARAMETER DryRun
Preview file updates without writing.

.PARAMETER LogPath
Optional log file path.

.EXAMPLE
.\tooling\cmf-handler.ps1 -Handler markdown -InputPath vision.yaml

.EXAMPLE
.\tooling\cmf-handler.ps1 -Handler markdown -InputPath docs\

.EXAMPLE
.\tooling\cmf-handler.ps1 -Handler markdown -InputPath . -Recurse
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$Handler,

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
$logContext = Initialize-LogContext -LogPath $LogPath -DryRun:$DryRun -ScriptName 'cmf-handler.ps1'

function Get-RegisteredHandlers {
    param([Parameter(Mandatory = $true)][string]$RootPath)

    return [ordered]@{
        markdown    = (Join-Path -Path $RootPath -ChildPath 'handlers\markdown-handler.ps1')
        instruction = (Join-Path -Path $RootPath -ChildPath 'handlers\instruction-handler.ps1')
        kad         = (Join-Path -Path $RootPath -ChildPath 'handlers\kad-handler.ps1')
        research    = (Join-Path -Path $RootPath -ChildPath 'handlers\research-handler.ps1')
    }
}

$scriptRoot = Split-Path -Parent $PSCommandPath
$registry = Get-RegisteredHandlers -RootPath $scriptRoot
$handlerKey = $Handler.ToLowerInvariant()

if (-not $registry.Contains($handlerKey)) {
    Write-Error ("Unknown handler '{0}'. Available handlers: {1}" -f $Handler, (($registry.Keys | Sort-Object) -join ', '))
    exit 2
}

$handlerScript = $registry[$handlerKey]
if (-not (Test-Path -LiteralPath $handlerScript -PathType Leaf)) {
    Write-Error "Handler script not found: $handlerScript"
    exit 2
}

try {
    $resolvedInput = Resolve-Path -LiteralPath $InputPath
}
catch {
    Write-Error "Input path not found: $InputPath"
    exit 2
}

$inputItem = Get-Item -LiteralPath $resolvedInput.Path
$targets = [System.Collections.Generic.List[System.IO.FileInfo]]::new()

if ($inputItem.PSIsContainer) {
    $options = @{
        LiteralPath = $inputItem.FullName
        File = $true
        ErrorAction = 'Stop'
    }
    if ($Recurse) {
        $options.Recurse = $true
    }

    Get-ChildItem @options |
        Where-Object {
            $_.Extension.Equals('.yaml', [System.StringComparison]::OrdinalIgnoreCase) -or
            $_.Extension.Equals('.yml', [System.StringComparison]::OrdinalIgnoreCase)
        } |
        Sort-Object -Property FullName |
        ForEach-Object { $targets.Add($_) }
}
else {
    if (-not (
        $inputItem.Extension.Equals('.yaml', [System.StringComparison]::OrdinalIgnoreCase) -or
        $inputItem.Extension.Equals('.yml', [System.StringComparison]::OrdinalIgnoreCase)
    )) {
        Write-Error "Input file must have .yaml or .yml extension: $($inputItem.FullName)"
        exit 2
    }

    $targets.Add([System.IO.FileInfo]::new($inputItem.FullName))
}

if ($targets.Count -eq 0) {
    Write-Warning "No YAML files found to process."
    Write-RunLog -LogContext $logContext -Message 'No YAML files found to process.'
    Save-RunLog -LogContext $logContext
    exit 0
}

$utf8NoBom = [System.Text.UTF8Encoding]::new($false)
$failed = 0

foreach ($file in $targets) {
    try {
        $original = [System.IO.File]::ReadAllText($file.FullName)
        $updated = & $handlerScript -ArtifactText $original

        if ($null -eq $updated -or -not ($updated -is [string])) {
            throw "Handler '$handlerKey' did not return a string result for $($file.FullName)."
        }

        if (-not $DryRun) {
            [System.IO.File]::WriteAllText($file.FullName, $updated, $utf8NoBom)
            Write-RunLog -LogContext $logContext -Message ("WRITE: {0}" -f $file.FullName)
        }
        else {
            Write-RunLog -LogContext $logContext -Message ("DRYRUN WRITE: {0}" -f $file.FullName)
        }
        Write-Output $file.FullName
    }
    catch {
        $failed++
        Write-RunLog -LogContext $logContext -Message ("ERROR: {0} ({1})" -f $file.FullName, $_.Exception.Message)
        Write-Error "Failed to process $($file.FullName): $($_.Exception.Message)"
    }
}

Write-RunLog -LogContext $logContext -Message ("SUMMARY failures={0} dryrun={1}" -f $failed, [bool]$DryRun)
Save-RunLog -LogContext $logContext

if ($failed -gt 0) {
    exit 1
}
