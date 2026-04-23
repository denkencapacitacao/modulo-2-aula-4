param(
    [Parameter(Position=0)]
    [string]$action,

    [Parameter(Position=1)]
    [string]$file
)

$BACKUP_DIR = "./backups"
$TIMESTAMP = Get-Date -Format "yyyyMMdd_HHmmss"

if (-Not (Test-Path $BACKUP_DIR)) {
    New-Item -ItemType Directory -Path $BACKUP_DIR | Out-Null
}

$envFile = ".env"
if (Test-Path $envFile) {
    Get-Content $envFile | ForEach-Object {
        if ($_ -match "=") {
            $parts = $_ -split "="
            [System.Environment]::SetEnvironmentVariable($parts[0], $parts[1])
        }
    }
}

$POSTGRES_DB = $env:POSTGRES_DB
if (-not $POSTGRES_DB) { $POSTGRES_DB = "streamdb" }

$POSTGRES_USER = $env:POSTGRES_USER
if (-not $POSTGRES_USER) { $POSTGRES_USER = "streamuser" }

switch ($action) {

    "backup" {
        $fileName = "$BACKUP_DIR/pgdump_${POSTGRES_DB}_$TIMESTAMP.sql"
        Write-Host "[backup] creating $fileName"

        docker compose exec -T postgres pg_dump -U $POSTGRES_USER $POSTGRES_DB > $fileName

        Write-Host "[backup] done"
    }

    "restore" {
        if (-not $file) {
            Write-Host "usage: backup_manager.ps1 restore <file>"
            exit 1
        }

        Write-Host "[restore] restoring $file"

        Get-Content $file | docker compose exec -T postgres psql -U $POSTGRES_USER -d $POSTGRES_DB

        Write-Host "[restore] done"
    }

    "list" {
        Get-ChildItem $BACKUP_DIR
    }

    default {
        Write-Host "usage: backup_manager.ps1 {backup|restore <file>|list}"
    }
}