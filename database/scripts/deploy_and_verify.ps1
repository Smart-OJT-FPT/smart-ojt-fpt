param(
    [string]$Server = ".",
    [string]$Username = "",
    [string]$Password = "",
    [switch]$Recreate,
    [switch]$SeedOnly
)

$ErrorActionPreference = "Stop"

$DbRoot = Split-Path -Parent $PSScriptRoot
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

function Invoke-SqlFile {
    param([string]$FilePath)
    Write-Host "Running: $FilePath" -ForegroundColor Cyan
    if ([string]::IsNullOrWhiteSpace($Username)) {
        & sqlcmd -S $Server -E -b -I -f 65001 -i $FilePath
    } else {
        & sqlcmd -S $Server -U $Username -P $Password -b -I -f 65001 -i $FilePath
    }
    if ($LASTEXITCODE -ne 0) {
        throw "sqlcmd failed on $FilePath (exit code $LASTEXITCODE)"
    }
}

function Invoke-SqlQuery {
    param([string]$Query)
    if ([string]::IsNullOrWhiteSpace($Username)) {
        & sqlcmd -S $Server -E -d SmartOjt -b -I -Q $Query
    } else {
        & sqlcmd -S $Server -U $Username -P $Password -d SmartOjt -b -I -Q $Query
    }
    if ($LASTEXITCODE -ne 0) {
        throw "sqlcmd query failed (exit code $LASTEXITCODE)"
    }
}

if ($Recreate) {
    Write-Host "Dropping existing SmartOjt database (if exists)..." -ForegroundColor Yellow
    $dropSql = "IF DB_ID(N'SmartOjt') IS NOT NULL BEGIN ALTER DATABASE [SmartOjt] SET SINGLE_USER WITH ROLLBACK IMMEDIATE; DROP DATABASE [SmartOjt]; END"
    if ([string]::IsNullOrWhiteSpace($Username)) {
        & sqlcmd -S $Server -E -b -Q $dropSql
    } else {
        & sqlcmd -S $Server -U $Username -P $Password -b -Q $dropSql
    }
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to drop database SmartOjt"
    }
}

if (-not $SeedOnly) {
    Invoke-SqlFile -FilePath $CreateDbFile
    $tableExistsSql = "SET NOCOUNT ON; SELECT CASE WHEN OBJECT_ID(N'dbo.Account', N'U') IS NULL THEN 0 ELSE 1 END;"
    if ([string]::IsNullOrWhiteSpace($Username)) {
        $existsOut = (& sqlcmd -S $Server -E -d SmartOjt -h -1 -W -Q $tableExistsSql) | Out-String
    } else {
        $existsOut = (& sqlcmd -S $Server -U $Username -P $Password -d SmartOjt -h -1 -W -Q $tableExistsSql) | Out-String
    }
    if ($existsOut.Trim() -eq "0") {
        foreach ($f in $SchemaFiles) { Invoke-SqlFile -FilePath $f }
    } else {
        Write-Host "Schema already exists in [SmartOjt]; skipping DDL (use -Recreate to rebuild)." -ForegroundColor Yellow
    }
}
foreach ($f in $SeedFiles)   { Invoke-SqlFile -FilePath $f }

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
Invoke-SqlQuery -Query $verifySql
