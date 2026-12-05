Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$script:CmfRootFields = @(
    'id',
    'udi',
    'kind',
    'version',
    'tenant',
    'source',
    'metadata',
    'relations',
    'validation',
    'notes',
    'content'
)

function Get-CmfYamlTargets {
    param(
        [Parameter(Mandatory = $true)]
        [string]$InputPath,
        [switch]$Recurse
    )

    try {
        $resolved = Resolve-Path -LiteralPath $InputPath -ErrorAction Stop
    }
    catch {
        throw "Input path not found: $InputPath"
    }

    $item = Get-Item -LiteralPath $resolved.Path -ErrorAction Stop
    $targets = [System.Collections.Generic.List[System.IO.FileInfo]]::new()

    if ($item.PSIsContainer) {
        $options = @{
            LiteralPath = $item.FullName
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
            $item.Extension.Equals('.yaml', [System.StringComparison]::OrdinalIgnoreCase) -or
            $item.Extension.Equals('.yml', [System.StringComparison]::OrdinalIgnoreCase)
        )) {
            throw "Input file must have .yaml or .yml extension: $($item.FullName)"
        }
        $targets.Add([System.IO.FileInfo]::new($item.FullName))
    }

    return $targets
}

function Split-LinesKeepEmpty {
    param([Parameter(Mandatory = $true)][AllowEmptyString()][string]$Text)
    $normalized = $Text.Replace("`r`n", "`n").Replace("`r", "`n")
    $parts = $normalized.Split("`n")
    return ,$parts
}

function Get-CmfSegments {
    param([Parameter(Mandatory = $true)][AllowEmptyString()][string]$Text)

    $lines = Split-LinesKeepEmpty -Text $Text
    $segments = [System.Collections.Generic.List[object]]::new()
    $preamble = [System.Collections.Generic.List[string]]::new()
    $current = $null

    foreach ($line in $lines) {
        if ($line -match '^([A-Za-z0-9][A-Za-z0-9_-]*):(?:\s.*)?$') {
            if ($null -ne $current) {
                $segments.Add($current)
            }

            $current = [ordered]@{
                Key = $Matches[1]
                Lines = [System.Collections.Generic.List[string]]::new()
            }
            $current.Lines.Add($line)
        }
        else {
            if ($null -eq $current) {
                $preamble.Add($line)
            }
            else {
                $current.Lines.Add($line)
            }
        }
    }

    if ($null -ne $current) {
        $segments.Add($current)
    }

    $hasNonEmptyPreamble = $false
    foreach ($line in $preamble) {
        if ($line.Trim().Length -gt 0 -and -not $line.TrimStart().StartsWith('#')) {
            $hasNonEmptyPreamble = $true
            break
        }
    }

    $result = [ordered]@{
        IsCompliant = $false
        Reason = ''
        SegmentByKey = @{}
        OrderedKeys = @()
    }

    if ($segments.Count -eq 0) {
        $result.Reason = 'No root fields found.'
        return $result
    }

    if ($hasNonEmptyPreamble) {
        $result.Reason = 'Non-empty preamble before root fields.'
        return $result
    }

    $map = @{}
    $orderedKeys = [System.Collections.Generic.List[string]]::new()
    foreach ($segment in $segments) {
        $key = $segment.Key
        if ($map.ContainsKey($key)) {
            $result.Reason = "Duplicate root field: $key"
            return $result
        }
        $map[$key] = $segment.Lines
        $orderedKeys.Add($key)
    }

    if ($map.Count -ne $script:CmfRootFields.Count) {
        $result.Reason = "Root field count mismatch. Found $($map.Count), expected $($script:CmfRootFields.Count)."
        return $result
    }

    foreach ($required in $script:CmfRootFields) {
        if (-not $map.ContainsKey($required)) {
            $result.Reason = "Missing required root field: $required"
            return $result
        }
    }

    foreach ($actual in $map.Keys) {
        if (-not $script:CmfRootFields.Contains($actual)) {
            $result.Reason = "Unexpected root field: $actual"
            return $result
        }
    }

    $result.IsCompliant = $true
    $result.SegmentByKey = $map
    $result.OrderedKeys = $orderedKeys
    return $result
}

function Join-CmfSegments {
    param(
        [Parameter(Mandatory = $true)]
        [hashtable]$SegmentByKey,
        [switch]$EnsureRootSpacing
    )

    $lines = [System.Collections.Generic.List[string]]::new()

    for ($i = 0; $i -lt $script:CmfRootFields.Count; $i++) {
        $key = $script:CmfRootFields[$i]
        foreach ($segmentLine in $SegmentByKey[$key]) {
            $lines.Add($segmentLine)
        }

        if ($EnsureRootSpacing -and $i -lt ($script:CmfRootFields.Count - 1)) {
            $lines.Add('')
        }
    }

    return ([string]::Join("`n", $lines).TrimEnd("`n") + "`n")
}

function Format-DateGmtMinus5 {
    param([Parameter(Mandatory = $true)][datetime]$UtcDateTime)

    $dtoUtc = [System.DateTimeOffset]::new(
        $UtcDateTime.Year,
        $UtcDateTime.Month,
        $UtcDateTime.Day,
        $UtcDateTime.Hour,
        $UtcDateTime.Minute,
        $UtcDateTime.Second,
        [System.TimeSpan]::Zero
    )

    return $dtoUtc.ToOffset([System.TimeSpan]::FromHours(-5)).ToString('yyyy-MM-dd')
}

function Get-SourceChildFieldState {
    param(
        [Parameter(Mandatory = $true)]
        [AllowEmptyString()]
        [System.Collections.Generic.List[string]]$SourceLines,
        [Parameter(Mandatory = $true)]
        [string]$FieldName
    )

    for ($i = 1; $i -lt $SourceLines.Count; $i++) {
        $line = $SourceLines[$i]
        if ($line -match ('^  ' + [regex]::Escape($FieldName) + ':\s*(.*)$')) {
            return [ordered]@{
                Exists = $true
                Index = $i
                Value = $Matches[1].Trim()
            }
        }
    }

    return [ordered]@{
        Exists = $false
        Index = -1
        Value = $null
    }
}

function Set-SourceChildFieldIfMissingOrNull {
    param(
        [Parameter(Mandatory = $true)]
        [AllowEmptyString()]
        [System.Collections.Generic.List[string]]$SourceLines,
        [Parameter(Mandatory = $true)]
        [string]$FieldName,
        [Parameter(Mandatory = $true)]
        [string]$Value,
        [string[]]$InsertAfterPreference = @()
    )

    $state = Get-SourceChildFieldState -SourceLines $SourceLines -FieldName $FieldName

    if ($state.Exists) {
        if ($state.Value -eq '' -or $state.Value -eq 'null' -or $state.Value -eq '~') {
            $SourceLines[$state.Index] = "  ${FieldName}: $Value"
            return $true
        }
        return $false
    }

    $insertIndex = $SourceLines.Count
    foreach ($preferred in $InsertAfterPreference) {
        $preferredState = Get-SourceChildFieldState -SourceLines $SourceLines -FieldName $preferred
        if ($preferredState.Exists) {
            $insertIndex = $preferredState.Index + 1
            break
        }
    }

    $SourceLines.Insert($insertIndex, "  ${FieldName}: $Value")
    return $true
}

function Set-SourceChildField {
    param(
        [Parameter(Mandatory = $true)]
        [AllowEmptyString()]
        [System.Collections.Generic.List[string]]$SourceLines,
        [Parameter(Mandatory = $true)]
        [string]$FieldName,
        [Parameter(Mandatory = $true)]
        [string]$Value,
        [string[]]$InsertAfterPreference = @()
    )

    $state = Get-SourceChildFieldState -SourceLines $SourceLines -FieldName $FieldName
    if ($state.Exists) {
        $SourceLines[$state.Index] = "  ${FieldName}: $Value"
        return $true
    }

    $insertIndex = $SourceLines.Count
    foreach ($preferred in $InsertAfterPreference) {
        $preferredState = Get-SourceChildFieldState -SourceLines $SourceLines -FieldName $preferred
        if ($preferredState.Exists) {
            $insertIndex = $preferredState.Index + 1
            break
        }
    }

    $SourceLines.Insert($insertIndex, "  ${FieldName}: $Value")
    return $true
}

function Get-ProjectRoot {
    param([Parameter(Mandatory = $true)][string]$FullPath)

    $current = Get-Item -LiteralPath $FullPath
    if (-not $current.PSIsContainer) {
        $current = $current.Directory
    }

    while ($null -ne $current) {
        $gitFolder = Join-Path -Path $current.FullName -ChildPath '.git'
        if (Test-Path -LiteralPath $gitFolder) {
            return $current.FullName
        }
        $current = $current.Parent
    }

    return $null
}

function Get-RelativeUnixPath {
    param(
        [Parameter(Mandatory = $true)][string]$RootPath,
        [Parameter(Mandatory = $true)][string]$FullPath
    )

    $root = $RootPath.TrimEnd('\')
    if (-not $FullPath.StartsWith($root + '\', [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Path '$FullPath' is not under root '$RootPath'."
    }

    return $FullPath.Substring($root.Length + 1).Replace('\', '/')
}

function Initialize-LogContext {
    param(
        [AllowEmptyString()][string]$LogPath,
        [switch]$DryRun,
        [Parameter(Mandatory = $true)][string]$ScriptName
    )

    $context = [ordered]@{
        Enabled = $false
        Path = $null
        Entries = [System.Collections.Generic.List[string]]::new()
    }

    if ([string]::IsNullOrWhiteSpace($LogPath)) {
        return $context
    }

    $absolutePath = $LogPath
    if (-not [System.IO.Path]::IsPathRooted($absolutePath)) {
        $absolutePath = Join-Path -Path $PWD.ProviderPath -ChildPath $absolutePath
    }

    $directory = Split-Path -Parent $absolutePath
    if (-not [string]::IsNullOrWhiteSpace($directory) -and -not (Test-Path -LiteralPath $directory)) {
        New-Item -ItemType Directory -Path $directory -Force | Out-Null
    }

    $context.Enabled = $true
    $context.Path = $absolutePath
    $context.Entries.Add(("[{0}] script={1} dryrun={2}" -f (Get-Date -Format 's'), $ScriptName, [bool]$DryRun))
    return $context
}

function Write-RunLog {
    param(
        [Parameter(Mandatory = $true)][hashtable]$LogContext,
        [Parameter(Mandatory = $true)][string]$Message
    )

    if (-not $LogContext.Enabled) {
        return
    }

    $LogContext.Entries.Add(("[{0}] {1}" -f (Get-Date -Format 's'), $Message))
}

function Save-RunLog {
    param([Parameter(Mandatory = $true)][hashtable]$LogContext)

    if (-not $LogContext.Enabled) {
        return
    }

    [System.IO.File]::WriteAllText(
        $LogContext.Path,
        ([string]::Join("`n", $LogContext.Entries) + "`n"),
        [System.Text.UTF8Encoding]::new($false)
    )
}
