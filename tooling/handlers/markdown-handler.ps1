<#
.SYNOPSIS
Transforms CMF markdown content into deterministic structural CMF content.

.DESCRIPTION
This handler is structural-only. It preserves all existing non-content fields and
augments content with a structure block derived from syntactic markdown patterns.
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [AllowEmptyString()]
    [string]$ArtifactText
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function New-OrderedMap {
    return [ordered]@{}
}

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

function Split-Lines {
    param([Parameter(Mandatory = $true)][AllowEmptyString()][string]$Text)
    $parts = $Text.Replace("`r`n", "`n").Replace("`r", "`n").Split("`n")
    return ,$parts
}

function Convert-BlockToMarkdownText {
    param(
        [Parameter(Mandatory = $true)][AllowEmptyString()][string[]]$MarkdownSegment
    )

    if ($MarkdownSegment.Count -eq 0) {
        return ''
    }

    $header = $MarkdownSegment[0]
    if ($header -notmatch '^\s*markdown:\s*\|([+-]?)\s*$') {
        throw "content.markdown must be a literal block scalar."
    }

    $chomp = $Matches[1]
    $decoded = [System.Collections.Generic.List[string]]::new()

    for ($i = 1; $i -lt $MarkdownSegment.Count; $i++) {
        $line = $MarkdownSegment[$i]
        if ($line.StartsWith('    ')) {
            $decoded.Add($line.Substring(4))
        }
        elseif ($line.Trim().Length -eq 0) {
            $decoded.Add('')
        }
        else {
            throw "Invalid markdown block indentation in content.markdown."
        }
    }

    $text = [string]::Join("`n", $decoded)

    if ($chomp -eq '') {
        if (-not $text.EndsWith("`n")) {
            $text += "`n"
        }
    }
    elseif ($chomp -eq '-') {
        while ($text.EndsWith("`n")) {
            $text = $text.Substring(0, $text.Length - 1)
        }
    }

    return $text
}

function Parse-TableRow {
    param([Parameter(Mandatory = $true)][AllowEmptyString()][string]$Line)

    $working = $Line.Trim()
    if ($working.StartsWith('|')) {
        $working = $working.Substring(1)
    }
    if ($working.EndsWith('|')) {
        $working = $working.Substring(0, $working.Length - 1)
    }

    $cells = $working.Split('|')
    $trimmed = [System.Collections.Generic.List[string]]::new()
    foreach ($cell in $cells) {
        $trimmed.Add($cell.Trim())
    }
    return $trimmed
}

function Test-TableSeparator {
    param([Parameter(Mandatory = $true)][AllowEmptyString()][string]$Line)
    return ($Line -match '^\s*\|?[\s:-]+(\|[\s:-]+)+\|?\s*$' -and $Line.Contains('-'))
}

function Test-BulletListItem {
    param([Parameter(Mandatory = $true)][AllowEmptyString()][string]$Line)
    return $Line -match '^\s*[-*+]\s+(.+)\s*$'
}

function Test-NumberedListItem {
    param([Parameter(Mandatory = $true)][AllowEmptyString()][string]$Line)
    return $Line -match '^\s*\d+[.)]\s+(.+)\s*$'
}

function Convert-MarkdownToStructure {
    param([Parameter(Mandatory = $true)][AllowEmptyString()][string]$MarkdownText)

    $headings = [System.Collections.Generic.List[object]]::new()
    $sections = [System.Collections.Generic.List[object]]::new()
    $paragraphs = [System.Collections.Generic.List[object]]::new()
    $lists = [System.Collections.Generic.List[object]]::new()
    $tables = [System.Collections.Generic.List[object]]::new()
    $codeBlocks = [System.Collections.Generic.List[object]]::new()

    $lines = Split-Lines -Text $MarkdownText
    $i = 0

    while ($i -lt $lines.Count) {
        $line = $lines[$i]

        if ($line -match '^\s*```([^`]*)\s*$') {
            $language = $Matches[1].Trim()
            $contentLines = [System.Collections.Generic.List[string]]::new()
            $i++

            while ($i -lt $lines.Count -and $lines[$i] -notmatch '^\s*```\s*$') {
                $contentLines.Add($lines[$i])
                $i++
            }

            if ($i -lt $lines.Count -and $lines[$i] -match '^\s*```\s*$') {
                $i++
            }

            $entry = New-OrderedMap
            $entry.language = $language
            $entry.content = [string]::Join("`n", $contentLines)
            $codeBlocks.Add($entry)
            continue
        }

        if ($line -match '^(#{1,6})\s+(.+?)\s*$') {
            $level = $Matches[1].Length
            $title = $Matches[2].Trim()

            $heading = New-OrderedMap
            $heading.level = $level
            $heading.title = $title
            $headings.Add($heading)

            $section = New-OrderedMap
            $section.level = $level
            $section.title = $title
            $sections.Add($section)

            $i++
            continue
        }

        if ($line.Trim().Length -eq 0) {
            $i++
            continue
        }

        if ($i + 1 -lt $lines.Count -and $line.Contains('|') -and (Test-TableSeparator -Line $lines[$i + 1])) {
            $tableRows = [System.Collections.Generic.List[string[]]]::new()
            $header = Parse-TableRow -Line $line
            $tableRows.Add($header)
            $i += 2

            while ($i -lt $lines.Count -and $lines[$i].Trim().Length -gt 0 -and $lines[$i].Contains('|')) {
                $tableRows.Add((Parse-TableRow -Line $lines[$i]))
                $i++
            }

            $table = New-OrderedMap
            $table.header = $tableRows[0]

            $rows = [System.Collections.Generic.List[object]]::new()
            for ($ri = 1; $ri -lt $tableRows.Count; $ri++) {
                $rows.Add($tableRows[$ri])
            }
            $table.rows = $rows
            $tables.Add($table)
            continue
        }

        if (Test-BulletListItem -Line $line) {
            $items = [System.Collections.Generic.List[string]]::new()
            while ($i -lt $lines.Count -and (Test-BulletListItem -Line $lines[$i])) {
                [void]($lines[$i] -match '^\s*[-*+]\s+(.+)\s*$')
                $items.Add($Matches[1].Trim())
                $i++
            }

            $list = New-OrderedMap
            $list.type = 'bullet'
            $list.items = $items
            $lists.Add($list)
            continue
        }

        if (Test-NumberedListItem -Line $line) {
            $items = [System.Collections.Generic.List[string]]::new()
            while ($i -lt $lines.Count -and (Test-NumberedListItem -Line $lines[$i])) {
                [void]($lines[$i] -match '^\s*\d+[.)]\s+(.+)\s*$')
                $items.Add($Matches[1].Trim())
                $i++
            }

            $list = New-OrderedMap
            $list.type = 'numbered'
            $list.items = $items
            $lists.Add($list)
            continue
        }

        $paragraphLines = [System.Collections.Generic.List[string]]::new()
        while ($i -lt $lines.Count) {
            $current = $lines[$i]
            if ($current.Trim().Length -eq 0) { break }
            if ($current -match '^\s*```([^`]*)\s*$') { break }
            if ($current -match '^(#{1,6})\s+(.+?)\s*$') { break }
            if (Test-BulletListItem -Line $current) { break }
            if (Test-NumberedListItem -Line $current) { break }
            if ($i + 1 -lt $lines.Count -and $current.Contains('|') -and (Test-TableSeparator -Line $lines[$i + 1])) { break }

            $paragraphLines.Add($current)
            $i++
        }

        if ($paragraphLines.Count -gt 0) {
            $paragraph = New-OrderedMap
            $paragraph.text = [string]::Join("`n", $paragraphLines)
            $paragraphs.Add($paragraph)
            continue
        }

        $i++
    }

    $structure = New-OrderedMap
    $structure.headings = $headings
    $structure.sections = $sections
    $structure.paragraphs = $paragraphs
    $structure.lists = $lists
    $structure.tables = $tables
    $structure.'code-blocks' = $codeBlocks
    return $structure
}

function Add-ArrayScalarLines {
    param(
        [Parameter(Mandatory = $true)]$Lines,
        [Parameter(Mandatory = $true)][string]$Prefix,
        [Parameter(Mandatory = $true)][object[]]$Items
    )

    if ($Items.Count -eq 0) {
        $Lines.Add($Prefix + ' []')
        return
    }

    $Lines.Add($Prefix)
    foreach ($item in $Items) {
        $Lines.Add('      - ' + (ConvertTo-YamlScalar -Value ([string]$item)))
    }
}

function Add-StructureYamlLines {
    param(
        [Parameter(Mandatory = $true)]$Lines,
        [Parameter(Mandatory = $true)]$Structure
    )

    $Lines.Add('  structure:')

    if ($Structure.headings.Count -eq 0) {
        $Lines.Add('    headings: []')
    }
    else {
        $Lines.Add('    headings:')
        foreach ($heading in $Structure.headings) {
            $Lines.Add('      - level: ' + $heading.level)
            $Lines.Add('        title: ' + (ConvertTo-YamlScalar -Value $heading.title))
        }
    }

    if ($Structure.sections.Count -eq 0) {
        $Lines.Add('    sections: []')
    }
    else {
        $Lines.Add('    sections:')
        foreach ($section in $Structure.sections) {
            $Lines.Add('      - level: ' + $section.level)
            $Lines.Add('        title: ' + (ConvertTo-YamlScalar -Value $section.title))
        }
    }

    if ($Structure.paragraphs.Count -eq 0) {
        $Lines.Add('    paragraphs: []')
    }
    else {
        $Lines.Add('    paragraphs:')
        foreach ($paragraph in $Structure.paragraphs) {
            $Lines.Add('      - text: |-')
            $parts = Split-Lines -Text $paragraph.text
            if ($parts.Count -eq 1 -and $parts[0].Length -eq 0) {
                continue
            }
            foreach ($part in $parts) {
                $Lines.Add('          ' + $part)
            }
        }
    }

    if ($Structure.lists.Count -eq 0) {
        $Lines.Add('    lists: []')
    }
    else {
        $Lines.Add('    lists:')
        foreach ($list in $Structure.lists) {
            $Lines.Add('      - type: ' + $list.type)
            if ($list.items.Count -eq 0) {
                $Lines.Add('        items: []')
            }
            else {
                $Lines.Add('        items:')
                foreach ($item in $list.items) {
                    $Lines.Add('          - ' + (ConvertTo-YamlScalar -Value $item))
                }
            }
        }
    }

    if ($Structure.tables.Count -eq 0) {
        $Lines.Add('    tables: []')
    }
    else {
        $Lines.Add('    tables:')
        foreach ($table in $Structure.tables) {
            $Lines.Add('      - header:')
            foreach ($headerCell in $table.header) {
                $Lines.Add('          - ' + (ConvertTo-YamlScalar -Value ([string]$headerCell)))
            }

            if ($table.rows.Count -eq 0) {
                $Lines.Add('        rows: []')
            }
            else {
                $Lines.Add('        rows:')
                foreach ($row in $table.rows) {
                    $Lines.Add('          -')
                    foreach ($cell in $row) {
                        $Lines.Add('            - ' + (ConvertTo-YamlScalar -Value ([string]$cell)))
                    }
                }
            }
        }
    }

    if ($Structure.'code-blocks'.Count -eq 0) {
        $Lines.Add('    code-blocks: []')
    }
    else {
        $Lines.Add('    code-blocks:')
        foreach ($codeBlock in $Structure.'code-blocks') {
            $Lines.Add('      - language: ' + (ConvertTo-YamlScalar -Value $codeBlock.language))
            $Lines.Add('        content: |-')
            $parts = Split-Lines -Text $codeBlock.content
            if ($parts.Count -eq 1 -and $parts[0].Length -eq 0) {
                continue
            }
            foreach ($part in $parts) {
                $Lines.Add('          ' + $part)
            }
        }
    }
}

function Split-ContentSegments {
    param([Parameter(Mandatory = $true)][AllowEmptyString()][string[]]$ContentLines)

    $segments = [System.Collections.Generic.List[object]]::new()
    $currentKey = $null
    $currentLines = $null

    foreach ($line in $ContentLines) {
        if ($line -match '^  ([^ \t:][^:]*):') {
            if ($null -ne $currentKey) {
                $entry = New-OrderedMap
                $entry.key = $currentKey
                $entry.lines = $currentLines
                $segments.Add($entry)
            }
            $currentKey = $Matches[1]
            $currentLines = [System.Collections.Generic.List[string]]::new()
            $currentLines.Add($line)
        }
        else {
            if ($null -eq $currentLines) {
                throw "Invalid content block. Expected an indented content child key."
            }
            $currentLines.Add($line)
        }
    }

    if ($null -ne $currentKey) {
        $entry = New-OrderedMap
        $entry.key = $currentKey
        $entry.lines = $currentLines
        $segments.Add($entry)
    }

    return $segments
}

function Get-ContentBounds {
    param([Parameter(Mandatory = $true)][AllowEmptyString()][string[]]$Lines)

    $contentStart = -1
    for ($i = 0; $i -lt $Lines.Count; $i++) {
        if ($Lines[$i] -match '^content:\s*$') {
            $contentStart = $i
            break
        }
    }

    if ($contentStart -lt 0) {
        throw "CMF artifact must contain a root-level content block."
    }

    $contentEnd = $Lines.Count
    for ($j = $contentStart + 1; $j -lt $Lines.Count; $j++) {
        if ($Lines[$j] -match '^[^\s].*:$') {
            $contentEnd = $j
            break
        }
    }

    return @{
        Start = $contentStart
        End = $contentEnd
    }
}

$normalized = $ArtifactText.Replace("`r`n", "`n").Replace("`r", "`n")
$lines = $normalized.Split("`n")
$bounds = Get-ContentBounds -Lines $lines

$before = [System.Collections.Generic.List[string]]::new()
for ($i = 0; $i -le $bounds.Start; $i++) {
    $before.Add($lines[$i])
}

$contentLines = [System.Collections.Generic.List[string]]::new()
for ($i = $bounds.Start + 1; $i -lt $bounds.End; $i++) {
    $contentLines.Add($lines[$i])
}

$after = [System.Collections.Generic.List[string]]::new()
for ($i = $bounds.End; $i -lt $lines.Count; $i++) {
    $after.Add($lines[$i])
}

if ($contentLines.Count -eq 0) {
    throw "content block is empty. Expected content.markdown."
}

$segments = Split-ContentSegments -ContentLines $contentLines
$markdownSegment = $null
$preservedSegments = [System.Collections.Generic.List[object]]::new()

foreach ($segment in $segments) {
    if ($segment.key -eq 'markdown') {
        $markdownSegment = $segment.lines
    }
    elseif ($segment.key -ne 'structure') {
        $preservedSegments.Add($segment)
    }
}

if ($null -eq $markdownSegment) {
    throw "content.markdown literal block is required."
}

$markdownHeader = $markdownSegment[0]
if ($markdownHeader -notmatch '^  markdown:\s*\|[+-]?\s*$') {
    throw "content.markdown must use a literal block scalar (|, |- or |+)."
}

$markdownText = Convert-BlockToMarkdownText -MarkdownSegment $markdownSegment
$structure = Convert-MarkdownToStructure -MarkdownText $markdownText

$result = [System.Collections.Generic.List[string]]::new()
foreach ($line in $before) {
    $result.Add($line)
}

foreach ($line in $markdownSegment) {
    $result.Add($line)
}

Add-StructureYamlLines -Lines $result -Structure $structure

foreach ($segment in $preservedSegments) {
    foreach ($line in $segment.lines) {
        $result.Add($line)
    }
}

foreach ($line in $after) {
    $result.Add($line)
}

return ([string]::Join("`n", $result).TrimEnd("`n") + "`n")
