<#
.SYNOPSIS
  ArchAgent — Tiny Windows Setup Script.
  Installs Blender, uv (for Blender MCP), downloads the Blender MCP addon,
  checks for SketchCraft in PATH, and generates a ready-to-use mcp_config.json.

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .\setup.ps1
#>

$ErrorActionPreference = "Stop"
$Workspace = (Get-Location).Path

Write-Host "`n=== ArchAgent Windows Setup ===" -ForegroundColor Green

function Ensure-WingetPackage($Id, $Name, $CheckCmd) {
    if ($CheckCmd -and (& $CheckCmd)) {
        Write-Host "[OK] $Name is already installed." -ForegroundColor Cyan
        return
    }
    Write-Host "[..] Installing $Name via winget..." -ForegroundColor Yellow
    winget install --id $Id -e --accept-source-agreements --accept-package-agreements
}

# 1. Blender 5.x
Ensure-WingetPackage "BlenderFoundation.Blender" "Blender" {
    (Get-Command blender -ErrorAction SilentlyContinue) -or
    (Test-Path "C:\Program Files\Blender Foundation\Blender*\blender.exe")
}

# 2. uv (runs `uvx blender-mcp` cleanly without Python venvs)
Ensure-WingetPackage "astral-sh.uv" "uv (for Blender MCP)" {
    (Get-Command uvx -ErrorAction SilentlyContinue) -or
    (Test-Path "$env:USERPROFILE\.local\bin\uvx.exe")
}

# 3. Download Blender MCP addon into %TEMP% (ready to install in Blender -> Add-ons)
$AddonDest = Join-Path $env:TEMP "blender_mcp_addon.py"
Write-Host "[..] Downloading Blender MCP addon -> $AddonDest" -ForegroundColor Yellow
Invoke-WebRequest -Uri "https://raw.githubusercontent.com/ahujasid/blender-mcp/main/addon.py" -OutFile $AddonDest -UseBasicParsing
Write-Host "[OK] Saved Blender MCP addon to: $AddonDest" -ForegroundColor Cyan

# 4. Check SketchCraft CLI in system PATH
$SketchCraftCmd = (Get-Command sketchcraft -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source -ErrorAction SilentlyContinue)
if ($SketchCraftCmd) {
    Write-Host "[OK] SketchCraft CLI found at: $SketchCraftCmd" -ForegroundColor Cyan
} else {
    Write-Host "[!] SketchCraft CLI not found in PATH." -ForegroundColor Yellow
    Write-Host "    Download it from https://sketchcraft.dev/ and add it to your PATH (e.g., $env:USERPROFILE\.local\bin\sketchcraft.exe)." -ForegroundColor Gray
    $SketchCraftCmd = "sketchcraft"
}

# 5. Generate ready-to-paste local mcp_config.json (git-ignored)
$McpConfig = @{
    mcpServers = @{
        blender = @{
            command = "uvx"
            args    = @("blender-mcp")
        }
        sketchcraft = @{
            command = $SketchCraftCmd
            args    = @("mcp", "--workspace", $Workspace)
        }
    }
} | ConvertTo-Json -Depth 4

$McpOut = Join-Path $Workspace "mcp_config.json"
[System.IO.File]::WriteAllText($McpOut, $McpConfig, (New-Object System.Text.UTF8Encoding($false)))
Write-Host "[OK] Generated local MCP config -> $McpOut" -ForegroundColor Green

Write-Host "`n=== Next Steps (2 minutes) ===" -ForegroundColor Green
Write-Host "1. In Blender: Edit -> Preferences -> Add-ons -> Install from Disk -> select:"
Write-Host "     $AddonDest" -ForegroundColor White
Write-Host "   Enable 'Blender MCP', then in the 3D Viewport press N -> BlenderMCP -> Connect."
Write-Host "2. Copy the contents of '$McpOut' into your Antigravity / Claude Code / OpenCode MCP settings."
Write-Host "3. Drop 3-5 photos of your room into 'input_assets\' and start chatting!"
