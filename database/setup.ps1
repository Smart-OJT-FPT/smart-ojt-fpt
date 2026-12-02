<#
.SYNOPSIS
    SmartOJT Database-First setup tool (Schema + Seed + Verification).
.DESCRIPTION
    Dựng database [SmartOjt] (28 bảng, 273 cột, 36 FK theo docs/06) và đổ dữ liệu seed.
    Tự động nhận diện SQL Server đang chạy (Docker compose 'sqlserver' hoặc SQL Server local).
.EXAMPLE
    .\database\setup.ps1
.EXAMPLE
    .\database\setup.ps1 -Recreate
.EXAMPLE
    .\database\setup.ps1 -Docker -Password "ChangeMe_123"
.EXAMPLE
    .\database\setup.ps1 -Server "." -Recreate
#>
[CmdletBinding()]
param(
    [string]$Server = "",
    [string]$Username = "",
    [string]$Password = "",
    [switch]$Docker,
    [switch]$Recreate,
    [switch]$SeedOnly,
    [switch]$VerifyOnly
)

$ErrorActionPreference = "Stop"

$DbRoot = $PSScriptRoot
$RepoRoot = Split-Path -Parent $DbRoot

$CreateDbFile = Join-Path $DbRoot "schema\00_create_database.sql"
$SchemaFiles = @(
    (Join-Path $DbRoot "schema\01_create_tables.sql"),
    (Join-Path $DbRoot "schema\02_constraints_and_indexes.sql")
)
$SeedFiles = @(
    (Join-Path $DbRoot "seed\01_seed_system_and_catalog.sql"),
    (Join-Path $DbRoot "seed\02_seed_accounts_and_orgs.sql"),
    (Join-Path $DbRoot "seed\03_seed_workflow_and_ai.sql")
)

function Get-DotEnvValue {
    param([string]$Key)
    $envPath = Join-Path $RepoRoot ".env"
    if (-not (Test-Path $envPath)) { return "" }
    foreach ($line in Get-Content $envPath -Encoding UTF8) {
        $trimmed = $line.Trim()
        if ($trimmed -eq "" -or $trimmed.StartsWith("#")) { continue }
        if ($trimmed -match "^$Key\s*=\s*(.+)$") {
            return $Matches[1].Trim().Trim('"').Trim("'")
        }
    }
    return ""
}

function Test-DockerSqlRunning {
    $dockerCmd = Get-Command docker -ErrorAction SilentlyContinue
    if (-not $dockerCmd) { return $false }
    try {
        Push-Location $RepoRoot
        $cid = (& docker compose ps --status running -q sqlserver 2>$null) | Out-String
        return (-not [string]::IsNullOrWhiteSpace($cid))
    } catch {
        return $false
    } finally {
        Pop-Location
    }
}

function Resolve-Target {
    if ($Docker) {
        if ([string]::IsNullOrWhiteSpace($Username)) { $script:Username = "sa" }
        if ([string]::IsNullOrWhiteSpace($Password)) {
            $script:Password = if ($env:SA_PASSWORD) { $env:SA_PASSWORD } else { Get-DotEnvValue "SA_PASSWORD" }
        }
        if ([string]::IsNullOrWhiteSpace($Password)) {
            throw "Chưa có SA_PASSWORD cho chế độ -Docker. Hãy truyền -Password hoặc đặt SA_PASSWORD trong .env."
        }
        if (-not (Test-DockerSqlRunning)) {
            throw "Container 'sqlserver' chưa chạy. Hãy chạy: docker compose up -d sqlserver"
        }
        $script:Mode = "Docker"
        $script:DockerSqlCmd = Resolve-DockerSqlCmd
        return
    }

    if (-not [string]::IsNullOrWhiteSpace($Server)) {
        $script:Mode = "LocalSqlCmd"
        if (-not (Get-Command sqlcmd -ErrorAction SilentlyContinue)) {
            throw "Không tìm thấy 'sqlcmd' trên máy. Hãy cài SQL Server Command Line Utilities hoặc dùng -Docker."
        }
        return
    }

    # Auto-detect: ưu tiên Docker container nếu đang chạy, sau đó kiểm tra SQL Server local
    if (Test-DockerSqlRunning) {
        $script:Docker = $true
        Resolve-Target
        return
    }

    if (Get-Command sqlcmd -ErrorAction SilentlyContinue) {
        foreach ($candidate in @(".", ".\SQLEXPRESS", "(localdb)\MSSQLLocalDB")) {
            $null = & sqlcmd -S $candidate -E -l 3 -Q "SELECT 1" 2>$null
            if ($LASTEXITCODE -eq 0) {
                $script:Server = $candidate
                $script:Mode = "LocalSqlCmd"
                Write-Host "Auto-detected SQL Server instance: $candidate" -ForegroundColor DarkGray
                return
            }
        }
    }

    throw "Không tìm thấy SQL Server đang chạy (local ., .\SQLEXPRESS, LocalDB hoặc Docker sqlserver). Hãy bật SQL Server hoặc chạy 'docker compose up -d sqlserver' rồi thử lại."
}

function Resolve-DockerSqlCmd {
    Push-Location $RepoRoot
    try {
        foreach ($bin in @("/opt/mssql-tools18/bin/sqlcmd", "/opt/mssql-tools/bin/sqlcmd")) {
            $null = & docker compose exec -T sqlserver test -x $bin 2>$null
            if ($LASTEXITCODE -eq 0) { return $bin }
        }
    } finally {
        Pop-Location
    }
    throw "Không tìm thấy sqlcmd trong container 'sqlserver'."
}

function Get-LocalAuthArgs {
    if ([string]::IsNullOrWhiteSpace($script:Username)) {
        return @("-E")
    }
    return @("-U", $script:Username, "-P", $script:Password)
}

function Invoke-SqlText {
    param(
        [string]$SqlText,
        [string]$Database = ""
    )
    if ($script:Mode -eq "Docker") {
        $cmd = @("compose", "exec", "-T", "sqlserver", $script:DockerSqlCmd, "-C", "-S", "localhost", "-U", $script:Username, "-P", $script:Password, "-b")
        if ($Database) { $cmd += @("-d", $Database) }
        Push-Location $RepoRoot
        try {
            $SqlText | & docker @cmd
        } finally {
            Pop-Location
        }
    } else {
        $cmd = @("-S", $script:Server) + (Get-LocalAuthArgs) + @("-b", "-I", "-f", "65001")
        if ($Database) { $cmd += @("-d", $Database) }
        $cmd += @("-Q", $SqlText)
        & sqlcmd @cmd
    }
    if ($LASTEXITCODE -ne 0) {
        throw "Thực thi SQL thất bại (exit code $LASTEXITCODE)."
    }
}

function Invoke-SqlFile {
    param([string]$FilePath)
    Write-Host "Running: $FilePath" -ForegroundColor Cyan
    if ($script:Mode -eq "Docker") {
        $content = Get-Content -Path $FilePath -Raw -Encoding UTF8
        $cmd = @("compose", "exec", "-T", "sqlserver", $script:DockerSqlCmd, "-C", "-S", "localhost", "-U", $script:Username, "-P", $script:Password, "-b")
        Push-Location $RepoRoot
        try {
            $content | & docker @cmd
        } finally {
            Pop-Location
        }
    } else {
        $cmd = @("-S", $script:Server) + (Get-LocalAuthArgs) + @("-b", "-I", "-f", "65001", "-i", $FilePath)
        & sqlcmd @cmd
    }
    if ($LASTEXITCODE -ne 0) {
        throw "Thực thi thất bại tại tệp $FilePath (exit code $LASTEXITCODE)."
    }
}

function Test-DbTableExists {
    $q = "SET NOCOUNT ON; SELECT CASE WHEN DB_ID(N'SmartOjt') IS NOT NULL AND OBJECT_ID(N'SmartOjt.dbo.Account', N'U') IS NOT NULL THEN 1 ELSE 0 END;"
    if ($script:Mode -eq "Docker") {
        $cmd = @("compose", "exec", "-T", "sqlserver", $script:DockerSqlCmd, "-C", "-S", "localhost", "-U", $script:Username, "-P", $script:Password, "-h", "-1", "-W")
        Push-Location $RepoRoot
        try {
            $out = ($q | & docker @cmd) | Out-String
        } finally {
            Pop-Location
        }
    } else {
        $cmd = @("-S", $script:Server) + (Get-LocalAuthArgs) + @("-h", "-1", "-W", "-Q", $q)
        $out = (& sqlcmd @cmd) | Out-String
    }
    return ($out.Trim() -eq "1")
}

# ----------------------------------------------------------------------------- Main
Resolve-Target
Write-Host "Target mode: $($script:Mode) $(if ($script:Mode -eq 'LocalSqlCmd') { "($($script:Server))" } else { '(docker compose: sqlserver)' })" -ForegroundColor Green

if (-not $VerifyOnly) {
    if ($Recreate) {
        Write-Host "Dropping existing [SmartOjt] database (if exists)..." -ForegroundColor Yellow
        Invoke-SqlText -SqlText "IF DB_ID(N'SmartOjt') IS NOT NULL BEGIN ALTER DATABASE [SmartOjt] SET SINGLE_USER WITH ROLLBACK IMMEDIATE; DROP DATABASE [SmartOjt]; END"
    }

    if (-not $SeedOnly) {
        Invoke-SqlFile -FilePath $CreateDbFile
        if (-not (Test-DbTableExists)) {
            foreach ($f in $SchemaFiles) { Invoke-SqlFile -FilePath $f }
        } else {
            Write-Host "Schema already exists in [SmartOjt]; skipping DDL (use -Recreate to rebuild)." -ForegroundColor Yellow
        }
    }

    foreach ($f in $SeedFiles) { Invoke-SqlFile -FilePath $f }
}

Write-Host "`n=== Verifying SmartOjt Schema & Seed Counts ===" -ForegroundColor Green
$verifySql = @"
SELECT
    (SELECT COUNT(*) FROM sys.tables WHERE is_ms_shipped = 0) AS TableCount,
    (SELECT COUNT(*) FROM sys.columns c JOIN sys.tables t ON c.object_id = t.object_id WHERE t.is_ms_shipped = 0) AS ColumnCount,
    (SELECT COUNT(*) FROM sys.foreign_keys) AS ForeignKeyCount,
    (SELECT COUNT(*) FROM sys.check_constraints) AS CheckConstraintCount,
    (SELECT COUNT(*) FROM sys.indexes WHERE is_unique = 1 AND type > 0) AS UniqueIndexOrConstraintCount;

SELECT t.name AS TableName, p.rows AS [RowCount]
FROM sys.tables t
JOIN sys.partitions p ON t.object_id = p.object_id AND p.index_id IN (0, 1)
WHERE t.is_ms_shipped = 0
ORDER BY t.name;
"@
Invoke-SqlText -SqlText $verifySql -Database "SmartOjt"
