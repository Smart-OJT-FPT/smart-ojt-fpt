#!/usr/bin/env bash
set -euo pipefail

# SmartOJT Database-First setup tool (macOS / Linux / Git Bash)
# Dựng database [SmartOjt] (28 bảng, 273 cột, 36 FK theo docs/06) và đổ dữ liệu seed.

DB_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$DB_ROOT/.." && pwd)"

SERVER=""
USERNAME=""
PASSWORD="${SA_PASSWORD:-}"
USE_DOCKER=false
RECREATE=false
SEED_ONLY=false
VERIFY_ONLY=false

usage() {
  cat <<EOF
Usage: ./database/setup.sh [options]
  --docker            Chạy vào container 'sqlserver' của docker-compose.yml
  --server <host>     Địa chỉ SQL Server (ví dụ: localhost,1433)
  --user <username>   Tài khoản SQL (mặc định 'sa' khi dùng --docker)
  --password <pwd>    Mật khẩu SQL (mặc định đọc SA_PASSWORD từ .env hoặc env)
  --recreate          Xóa và tạo lại database [SmartOjt] từ đầu
  --seed-only         Chỉ chạy lại seed (idempotent)
  --verify-only       Chỉ kiểm tra số bảng, cột, FK và số dòng
  -h, --help          Hiển thị trợ giúp
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --docker) USE_DOCKER=true; shift ;;
    --server) SERVER="${2:-}"; shift 2 ;;
    --user) USERNAME="${2:-}"; shift 2 ;;
    --password) PASSWORD="${2:-}"; shift 2 ;;
    --recreate) RECREATE=true; shift ;;
    --seed-only) SEED_ONLY=true; shift ;;
    --verify-only) VERIFY_ONLY=true; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage; exit 1 ;;
  esac
done

read_dotenv() {
  local key="$1"
  local env_file="$REPO_ROOT/.env"
  if [[ -f "$env_file" ]]; then
    local line
    line=$(grep -E "^${key}=" "$env_file" | head -n 1 || true)
    if [[ -n "$line" ]]; then
      local val="${line#*=}"
      val="${val%\"}" ; val="${val#\"}"
      val="${val%\'}" ; val="${val#\'}"
      echo "$val"
    fi
  fi
}

if [[ -z "$PASSWORD" ]]; then
  PASSWORD="$(read_dotenv SA_PASSWORD)"
fi

docker_sql_running() {
  command -v docker >/dev/null 2>&1 || return 1
  local cid
  cid="$(cd "$REPO_ROOT" && docker compose ps --status running -q sqlserver 2>/dev/null || true)"
  [[ -n "$cid" ]]
}

if [[ "$USE_DOCKER" == false && -z "$SERVER" ]]; then
  if docker_sql_running; then
    USE_DOCKER=true
  elif command -v sqlcmd >/dev/null 2>&1; then
    SERVER="localhost,1433"
  else
    echo "Error: Không tìm thấy container 'sqlserver' đang chạy hay 'sqlcmd' trên máy." >&2
    echo "Hãy chạy: docker compose up -d sqlserver" >&2
    exit 1
  fi
fi

DOCKER_SQLCMD=""
if [[ "$USE_DOCKER" == true ]]; then
  [[ -n "$USERNAME" ]] || USERNAME="sa"
  if [[ -z "$PASSWORD" ]]; then
    echo "Error: Thiếu SA_PASSWORD cho chế độ --docker. Truyền --password hoặc đặt SA_PASSWORD trong .env." >&2
    exit 1
  fi
  docker_sql_running || { echo "Error: Container 'sqlserver' chưa chạy." >&2; exit 1; }
  for bin in /opt/mssql-tools18/bin/sqlcmd /opt/mssql-tools/bin/sqlcmd; do
    if (cd "$REPO_ROOT" && docker compose exec -T sqlserver test -x "$bin" 2>/dev/null); then
      DOCKER_SQLCMD="$bin"
      break
    fi
  done
  [[ -n "$DOCKER_SQLCMD" ]] || { echo "Error: Không tìm thấy sqlcmd trong container sqlserver." >&2; exit 1; }
  echo "Target mode: Docker (docker compose: sqlserver)"
else
  [[ -n "$USERNAME" ]] || USERNAME="sa"
  echo "Target mode: Host sqlcmd ($SERVER)"
fi

run_sql_stdin() {
  local db_flag=()
  if [[ -n "${1:-}" ]]; then
    db_flag=(-d "$1")
  fi
  if [[ "$USE_DOCKER" == true ]]; then
    (cd "$REPO_ROOT" && docker compose exec -T sqlserver "$DOCKER_SQLCMD" -C -S localhost -U "$USERNAME" -P "$PASSWORD" -b "${db_flag[@]}")
  else
    sqlcmd -C -S "$SERVER" -U "$USERNAME" -P "$PASSWORD" -b -I -f 65001 "${db_flag[@]}"
  fi
}

run_sql_file() {
  local file="$1"
  echo "Running: $file"
  run_sql_stdin < "$file"
}

table_exists() {
  local q="SET NOCOUNT ON; SELECT CASE WHEN DB_ID(N'SmartOjt') IS NOT NULL AND OBJECT_ID(N'SmartOjt.dbo.Account', N'U') IS NOT NULL THEN 1 ELSE 0 END;"
  local out
  if [[ "$USE_DOCKER" == true ]]; then
    out="$(printf '%s\n' "$q" | (cd "$REPO_ROOT" && docker compose exec -T sqlserver "$DOCKER_SQLCMD" -C -S localhost -U "$USERNAME" -P "$PASSWORD" -h -1 -W) | tr -d '[:space:]')"
  else
    out="$(printf '%s\n' "$q" | sqlcmd -C -S "$SERVER" -U "$USERNAME" -P "$PASSWORD" -h -1 -W | tr -d '[:space:]')"
  fi
  [[ "$out" == "1" ]]
}

if [[ "$VERIFY_ONLY" == false ]]; then
  if [[ "$RECREATE" == true ]]; then
    echo "Dropping existing [SmartOjt] database (if exists)..."
    run_sql_stdin <<< "IF DB_ID(N'SmartOjt') IS NOT NULL BEGIN ALTER DATABASE [SmartOjt] SET SINGLE_USER WITH ROLLBACK IMMEDIATE; DROP DATABASE [SmartOjt]; END"
  fi

  if [[ "$SEED_ONLY" == false ]]; then
    run_sql_file "$DB_ROOT/schema/00_create_database.sql"
    if ! table_exists; then
      run_sql_file "$DB_ROOT/schema/01_create_tables.sql"
      run_sql_file "$DB_ROOT/schema/02_constraints_and_indexes.sql"
    else
      echo "Schema already exists in [SmartOjt]; skipping DDL (use --recreate to rebuild)."
    fi
  fi

  run_sql_file "$DB_ROOT/seed/01_seed_system_and_catalog.sql"
  run_sql_file "$DB_ROOT/seed/02_seed_accounts_and_orgs.sql"
  run_sql_file "$DB_ROOT/seed/03_seed_workflow_and_ai.sql"
fi

echo ""
echo "=== Verifying SmartOjt Schema & Seed Counts ==="
run_sql_stdin "SmartOjt" <<'SQL'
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
SQL
