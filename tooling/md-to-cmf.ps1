<#
.SYNOPSIS
Wraps Markdown files in deterministic CMF YAML envelopes.

.DESCRIPTION
This utility is content-neutral. It does not inspect, classify, summarize, or
modify Markdown content. A file or directory of Markdown files is copied into
the content.markdown field of a CMF envelope with default/null metadata.

.PARAMETER Path
The Markdown file or directory to process.

.PARAMETER Recurse
Process Markdown files recursively when Path is a directory.

.PARAMETER DryRun
Preview output files without writing.

.PARAMETER LogPath
Optional log file path.

.EXAMPLES
.\tooling\md-to-cmf.ps1 docs\vision.md

.\tooling\md-to-cmf.ps1 docs\

.\tooling\md-to-cmf.ps1 . -Recurse
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [string]$Path,

    [switch]$Recurse,

    [switch]$DryRun,

    [string]$LogPath
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

. (Join-Path -Path (Split-Path -Parent $PSCommandPath) -ChildPath 'cmf-tooling-common.ps1')
$logContext = Initialize-LogContext -LogPath $LogPath -DryRun:$DryRun -ScriptName 'md-to-cmf.ps1'

function ConvertTo-YamlScalar {
    param([Parameter(Mandatory = $true)][AllowEmptyString()][string]$Value)

    $reserved = @('null', 'true', 'false', '~')
    $leadingIndicator = '-?:,[]{}#&*!|>\''"%@`'

    $canBePlain = (
        $Value.Length -gt 0 -and
        -not $reserved.Contains($Value.ToLowerInvariant()) -and
        -not $Value.Contains("`r") -and
        -not $Value.Contains("`n") -and
        -not $leadingIndicator.Contains($Value[0]) -and
        -not $Value.Contains(': ') -and
        -not $Value.Contains(' #')
    )

    if ($canBePlain) {
        return $Value
    }

    $escaped = $Value.Replace('\', '\\').Replace('"', '\"')
    $escaped = $escaped.Replace("`r", '\r').Replace("`n", '\n').Replace("`t", '\t')
    return '"' + $escaped + '"'
}

function Get-RelativeDisplayPath {
    param([Parameter(Mandatory = $true)][string]$FullName)

    $base = $PWD.ProviderPath.TrimEnd('\')
    $candidate = $FullName.TrimEnd('\')

    if ($candidate.StartsWith($base + '\', [System.StringComparison]::OrdinalIgnoreCase)) {
        $relative = $candidate.Substring($base.Length + 1)
    }
    elseif ($candidate.Equals($base, [System.StringComparison]::OrdinalIgnoreCase)) {
        $relative = [System.IO.Path]::GetFileName($candidate)
    }
    else {
        $relative = $candidate
    }

    return $relative.Replace('\', '/')
}

function Get-MarkdownBlockLines {
    param([Parameter(Mandatory = $true)][AllowEmptyString()][string]$Text)

    $normalized = $Text.Replace("`r`n", "`n").Replace("`r", "`n")
    $result = [System.Collections.Generic.List[string]]::new()

    if ($normalized.Length -eq 0) {
        $result.Add('  markdown: |-')
        return $result
    }

    if ($normalized.EndsWith("`n")) {
        $result.Add('  markdown: |+')

        $trailingCount = 0
        for ($index = $normalized.Length - 1; $index -ge 0 -and $normalized[$index] -eq "`n"; $index--) {
            $trailingCount++
        }

        $withoutTrailing = $normalized.Substring(0, $normalized.Length - $trailingCount)
        if ($withoutTrailing.Length -gt 0) {
            foreach ($line in $withoutTrailing.Split("`n")) {
                if ($line.Length -gt 0) {
                    $result.Add('    ' + $line)
                }
                else {
                    $result.Add('')
                }
            }
        }
        elseif ($trailingCount -eq 1) {
            $result.Add('')
        }

        for ($index = 1; $index -lt $trailingCount; $index++) {
            $result.Add('')
        }
    }
    else {
        $result.Add('  markdown: |-')
        foreach ($line in $normalized.Split("`n")) {
            if ($line.Length -gt 0) {
                $result.Add('    ' + $line)
            }
            else {
                $result.Add('')
            }
        }
    }

    return $result
}

try {
    $resolved = Resolve-Path -LiteralPath $Path
}
catch {
    Write-Error "Input path not found: $Path"
    exit 2
}

$inputItem = Get-Item -LiteralPath $resolved.Path
$markdownFiles = [System.Collections.Generic.List[System.IO.FileInfo]]::new()

if ($inputItem.PSIsContainer) {
    $options = @{
        LiteralPath = $inputItem.FullName
        File = $true
        Filter = '*.md'
        ErrorAction = 'Stop'
    }
    if ($Recurse) {
        $options.Recurse = $true
    }

    Get-ChildItem @options |
        Sort-Object -Property FullName |
        ForEach-Object { $markdownFiles.Add($_) }
}
else {
    if (-not $inputItem.Extension.Equals('.md', [System.StringComparison]::OrdinalIgnoreCase)) {
        Write-Error "Input file must use the .md extension: $($inputItem.FullName)"
        exit 2
    }
    $markdownFiles.Add([System.IO.FileInfo]::new($inputItem.FullName))
}

if ($markdownFiles.Count -eq 0) {
    Write-Warning "No Markdown (.md) files were found."
    Write-RunLog -LogContext $logContext -Message 'No Markdown files found to process.'
    Save-RunLog -LogContext $logContext
    exit 0
}

$executionDate = (Get-Date).ToString('yyyy-MM-dd')
$utf8NoBom = [System.Text.UTF8Encoding]::new($false)
$failureCount = 0

foreach ($sourceFile in $markdownFiles) {
    try {
        $sourceText = [System.IO.File]::ReadAllText($sourceFile.FullName)
        $id = [System.IO.Path]::GetFileNameWithoutExtension($sourceFile.Name)
        $udi = 'unknown.meta.document.' + $id
        $sourcePath = Get-RelativeDisplayPath -FullName $sourceFile.FullName
        $outputPath = [System.IO.Path]::ChangeExtension($sourceFile.FullName, '.yaml')

        $lines = [System.Collections.Generic.List[string]]::new()
        $lines.Add('id: ' + (ConvertTo-YamlScalar -Value $id))
        $lines.Add('udi: ' + (ConvertTo-YamlScalar -Value $udi))
        $lines.Add('kind: document')
        $lines.Add('version: 1.0.0')
        $lines.Add('tenant: unknown')
        $lines.Add('source:')
        $lines.Add('  created-by: CMF-Wrapper-Utility')
        $lines.Add('  created-date: ' + $executionDate)
        $lines.Add('  last-updated-date: ' + $executionDate)
        $lines.Add('  path: ' + (ConvertTo-YamlScalar -Value $sourcePath))
        $lines.Add('metadata:')
        $lines.Add('  tags: []')
        $lines.Add('relations:')
        $lines.Add('  priority: null')
        $lines.Add('  dependencies: null')
        $lines.Add('  inherits: null')
        $lines.Add('validation:')
        $lines.Add('  agent-review:')
        $lines.Add('    last-review-date: null')
        $lines.Add('    next-review-date: null')
        $lines.Add('    reference-path: null')
        $lines.Add('    findings: null')
        $lines.Add('notes: []')
        $lines.Add('content:')
        foreach ($markdownLine in Get-MarkdownBlockLines -Text $sourceText) {
            $lines.Add($markdownLine)
        }

        $yaml = [string]::Join("`n", $lines) + "`n"
        if (-not $DryRun) {
            [System.IO.File]::WriteAllText($outputPath, $yaml, $utf8NoBom)
            Write-RunLog -LogContext $logContext -Message ("WRITE: {0}" -f $outputPath)
        }
        else {
            Write-RunLog -LogContext $logContext -Message ("DRYRUN WRITE: {0}" -f $outputPath)
        }

        Write-Output $outputPath
    }
    catch {
        $failureCount++
        Write-RunLog -LogContext $logContext -Message ("ERROR: {0} ({1})" -f $sourceFile.FullName, $_.Exception.Message)
        Write-Error "Failed to wrap $($sourceFile.FullName): $($_.Exception.Message)"
    }
}

Write-RunLog -LogContext $logContext -Message ("SUMMARY failures={0} dryrun={1}" -f $failureCount, [bool]$DryRun)
Save-RunLog -LogContext $logContext

if ($failureCount -gt 0) {
    exit 1
}
