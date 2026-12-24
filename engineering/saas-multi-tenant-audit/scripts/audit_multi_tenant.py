#!/usr/bin/env python3
"""Read-only static multi-tenant security hotspot scanner for SaaS codebases.

Scans Java/Kotlin, TypeScript/JavaScript, Python, SQL, and Prisma files for
common cross-tenant data leak hotspots without modifying the target repository.

Usage:
  python3 audit_multi_tenant.py <target_repo> \
      [--tenant-keys tenant_id,school_id,org_id,organization_id] \
      [--out report.md] [--json report.json]
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

ALLOWED_EXTS = {
    ".java",
    ".kt",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".py",
    ".sql",
    ".prisma",
}

SKIP_DIRS = {
    "node_modules",
    "target",
    "build",
    "dist",
    "vendor",
    "coverage",
    "venv",
    "__pycache__",
    "logs",
    "libs",
    "out",
    "generated",
    "public",
    "static",
    "assets",
}

MAX_FILE_BYTES_CODE = 2 * 1024 * 1024
MAX_FILE_BYTES_SQL = 5 * 1024 * 1024

GLOBAL_TABLES = {
    "dual",
    "information_schema",
    "pg_catalog",
    "flyway_schema_history",
    "databasechangelog",
    "databasechangeloglock",
    "schema_migrations",
    "alembic_version",
    "prisma_migrations",
    "countries",
    "provinces",
    "districts",
    "wards",
    "currencies",
    "languages",
    "timezones",
    "roles",
    "permissions",
    "role_permissions",
    "system_configs",
    "app_versions",
}

SEVERITY_ORDER = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}

RULE_META = {
    "CLIENT_TRUSTED_TENANT": (
        "HIGH",
        "Client-supplied tenant identifier read without verified auth/context check nearby",
    ),
    "UNSCOPED_FIND_BY_ID": (
        "HIGH",
        "Direct ID lookup or deletion without accompanying tenant filter nearby",
    ),
    "RAW_SQL_NO_TENANT": (
        "HIGH",
        "Raw SQL query referencing business table without tenant filter or with OR-precedence risk",
    ),
    "POSTGRES_MISSING_RLS": (
        "MEDIUM",
        "Tenant-scoped table lacks PostgreSQL ENABLE ROW LEVEL SECURITY migration",
    ),
    "REDIS_UNPREFIXED_KEY": (
        "HIGH",
        "Redis or cache operation uses key without tenant namespace prefix",
    ),
    "STORAGE_UNSCOPED_PATH": (
        "HIGH",
        "Object storage operation lacks verified tenant prefix or path guard",
    ),
    "SCHEDULED_JOB_CONTEXT": (
        "MEDIUM",
        "Scheduled or background worker performs data access without explicit per-tenant scoping",
    ),
    "EXPORT_BULK_ENDPOINT": (
        "MEDIUM",
        "Bulk export handler (Excel/PDF/CSV) requires verified auth-derived tenant filter",
    ),
}

# Secret redaction patterns for safe 1-line previews
SECRET_ASSIGN_RE = re.compile(
    r"(?i)(\b(?:password|passwd|pwd|secret|api_?key|access_?key|private_?key|auth_?token|bearer|token|client_?secret)\b\s*[:=]\s*)(['\"][^'\"]{3,}['\"]|\S+)"
)
CONN_STR_RE = re.compile(
    r"(?i)\b(?:jdbc:[a-z0-9:]+|postgres(?:ql)?|mysql|mariadb|mongodb(?:\+srv)?|rediss?)://\S+"
)
JWT_RE = re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}(?:\.[A-Za-z0-9_-]*)?\b")
LONG_HEX_RE = re.compile(r"(?<=['\"])[A-Fa-f0-9]{32,}(?=['\"])")

# Auth / verification context markers
AUTH_VERIFY_RE = re.compile(
    r"\b(?:"
    r"SecurityContextHolder|AuthenticationPrincipal|TenantContext|TenantContextHolder|"
    r"getCurrentTenant|getCurrentSchool|getCurrentOrg|requireTenant|requireSchool|"
    r"assertTenant|assertSchool|verifyTenant|verifySchool|checkTenant|checkSchool|"
    r"hasTenantAccess|hasSchoolAccess|belongsToTenant|belongsToSchool|"
    r"assertUserMember|checkMembership|allowedTenants|allowedSchools|authorizedTenants|"
    r"req\.user|request\.user|current_user|currentUser|principal\.get|jwt|claims\.get|"
    r"PreAuthorize|SUPER_ADMIN|SYSTEM_ADMIN|requireTenantId|tenantStorage\.getStore"
    r")\b"
)

TENANT_CACHE_HELPER_RE = re.compile(
    r"\b(?:"
    r"tenantKey|tenantPrefix|scopedKey|buildTenantKey|TenantRedis|TenantCache|"
    r"tenantCacheKey|schoolPrefix|orgPrefix|TenantContext|requireTenantId|"
    r"requireSchoolId|keyGenerator\s*=\s*['\"]tenant"
    r")\b",
    re.I,
)

STORAGE_GUARD_RE = re.compile(
    r"\b(?:"
    r"assertTenantKey|validateAndRequirePrefix|tenantStorageKey|buildTenantPath|"
    r"scopedStorageKey|tenantPrefix|schoolPrefix|storageKeyGuard|buildNewKey|"
    r"tenants/|schools/"
    r")",
    re.I,
)

JOB_DATA_ACCESS_RE = re.compile(
    r"\b(?:"
    r"Repository|Service|findAll|findBy|findMany|findFirst|query|select|update|delete|"
    r"prisma|session|entityManager|jdbcTemplate|objects\.|invoice|student|user|parent|"
    r"export|notify|notification|sendMail|sendEmail|sendBatch"
    r")\b",
    re.I,
)

JOB_TENANT_LOOP_RE = re.compile(
    r"\b(?:"
    r"TenantContext\.set|runWithTenant|forEachTenant|withTenant|tenantStorage\.run|"
    r"findAllActiveSchool|findAllActiveTenant|findAllSchool|findAllTenant|"
    r"findAllOrg|listTenants|listSchools|set_config|SET\s+LOCAL|"
    r"job\.data\.|payload\.|current_tenant_var\.set"
    r")\b",
    re.I,
)

EXPORT_HANDLER_RE = re.compile(
    r"(?:"
    r"\b(?:export|download|generate)[A-Za-z0-9_]*(?:Excel|Xlsx|Csv|Pdf|Report|Students|Invoices|Billing|Tuition|Attendance|Users|Sheet|List)\b|"
    r"['\"][^'\"]*/(?:export|export-excel|export-pdf|export-csv|download-report|download-excel)[^'\"]*['\"]|"
    r"\b(?:XSSFWorkbook|SXSSFWorkbook|HSSFWorkbook|JasperExportManager|ExcelJS\.Workbook|openpyxl\.Workbook|csv\.writer)\b"
    r")"
)

CLIENT_INPUT_JAVA_RE_TMPL = (
    r"(?:@RequestParam|@RequestHeader|@PathVariable|getHeader|getParameter)\b[^\n;]{0,140}\b(?:__KEYS__)\b"
)
CLIENT_INPUT_JAVA_BODY_RE_TMPL = (
    r"(?:@RequestBody\b[^\n;]{0,100}\b(?:__KEYS__)\b|\b(?:req|request|body|dto|payload|cmd|filter)\.get(?:__PASCAL_KEYS__)\s*\()"
)
CLIENT_INPUT_JS_RE_TMPL = (
    r"(?:\b(?:req|request)\.(?:query|body|params|headers)\s*(?:\.|\[['\"]?)(?:x-)?(?:__KEYS__)\b|"
    r"(?:const|let|var)\s*\{[^}]*\b(?:__KEYS__)\b[^}]*\}\s*=\s*(?:req|request)\.(?:query|body|params|headers)\b|"
    r"@(?:Query|Headers|Param|Body)\s*\([^)]*\b(?:__KEYS__)\b)"
)
CLIENT_INPUT_PY_RE_TMPL = (
    r"(?:\brequest\.(?:args|json|form|headers|GET|POST|data|query_params)\b[^\n]{0,100}\b(?:__KEYS__)\b|"
    r"\b(?:Header|Query|Path|Body)\s*\([^\n]{0,80}\b(?:__KEYS__)\b|"
    r"\b(?:__KEYS__)\s*:\s*(?:str|int|UUID)\s*=\s*(?:Query|Header|Path)\s*\()"
)

UNSCOPED_JAVA_RE = re.compile(
    r"\.\s*(?:findById|deleteById|getById|getReferenceById)\s*\("
)
UNSCOPED_JS_DIRECT_RE = re.compile(
    r"\.\s*(?:findUnique|findUniqueOrThrow|findFirst|findFirstOrThrow|findOneBy|findOne|findById|findByIdAndUpdate|findByIdAndDelete)\s*\("
)
UNSCOPED_JS_PRISMA_MUT_RE = re.compile(
    r"\bprisma\.[A-Za-z0-9_]+\.(?:update|delete)\s*\("
)
UNSCOPED_PY_RE = re.compile(
    r"(?:\b(?:session|db|db_session)\s*\.\s*get\s*\(|\.\s*objects\s*\.\s*get\s*\()"
)

REDIS_JAVA_RE = re.compile(
    r"(?:\b(?:redisTemplate|stringRedisTemplate|jedis|redissonClient)\b[^\n]{0,60}"
    r"\.\s*(?:get|set|delete|del|hget|hset|expire|hasKey|keys|getBucket|getMap)\s*\(|"
    r"@(?:Cacheable|CachePut|CacheEvict)\s*\()"
)
REDIS_JS_RE = re.compile(
    r"\b(?:redis|redisClient|ioredis|cacheClient|cacheManager)\s*\.\s*"
    r"(?:get|set|setex|setEx|del|hget|hGet|hset|hSet|hgetall|hGetAll|incr|decr|expire|keys)\s*\("
)
REDIS_PY_RE = re.compile(
    r"\b(?:redis|redis_client|r_client|cache_client)\s*\.\s*"
    r"(?:get|set|setex|delete|hget|hset|hgetall|incr|expire|keys)\s*\("
)

STORAGE_JAVA_RE = re.compile(
    r"(?:\b(?:s3|s3Client|amazonS3|minio|minioClient|storage|storageClient|bucket|blobClient|gcs|ossClient)\w*\s*\.\s*(?:putObject|getObject|deleteObject|getPresignedObjectUrl|presignGetObject|uploadObject|removeObject)\s*\(|"
    r"\.\s*(?:putObject|deleteObject|getPresignedObjectUrl|presignGetObject|uploadObject|removeObject)\s*\(|"
    r"\b(?:PutObjectRequest|GetObjectRequest|DeleteObjectRequest|PutObjectArgs|GetObjectArgs|RemoveObjectArgs|GetPresignedObjectUrlArgs)\b)",
    re.I,
)
JDBC_RESULTSET_GET_OBJECT_RE = re.compile(
    r"(?:\b(?:rs\d*|resultSet|row)\s*\.\s*getObject\s*\(|\.\s*getObject\s*\(\s*\d+\s*\))"
)
STORAGE_JS_RE = re.compile(
    r"(?:\bnew\s+(?:PutObjectCommand|GetObjectCommand|DeleteObjectCommand)\s*\(|"
    r"\b(?:s3|s3Client|minioClient|storageBucket)\s*\.\s*(?:upload|putObject|getObject|deleteObject|presignedGetObject|removeObject|file)\s*\()"
)
STORAGE_PY_RE = re.compile(
    r"\b(?:s3|s3_client|minio_client|storage_client)\s*\.\s*"
    r"(?:put_object|get_object|delete_object|upload_file|upload_fileobj|generate_presigned_url|fput_object|fget_object)\s*\("
)

SCHEDULED_JAVA_RE = re.compile(
    r"(?:@Scheduled\s*\(|extends\s+QuartzJobBean\b|implements\s+Job\b)"
)
SCHEDULED_JS_RE = re.compile(
    r"(?:\bcron\.schedule\s*\(|@Cron\s*\(|\bnew\s+CronJob\s*\(|\bnew\s+Worker\s*\(|@Process\s*\(|\bagenda\.define\s*\()"
)
SCHEDULED_PY_RE = re.compile(
    r"(?:@(?:celery|app|shared_task)\.(?:task|periodic_task)\b|@shared_task\b|\bscheduler\.add_job\s*\()"
)

RAW_SQL_START_RE = re.compile(
    r"\b(?:SELECT\b.{0,220}?\bFROM\s+[\w.\"\[\]]+|UPDATE\s+[\w.\"\[\]]+\s+SET\b|DELETE\s+FROM\s+[\w.\"\[\]]+)",
    re.I,
)
RAW_SQL_TABLE_RE = re.compile(
    r"\b(?:FROM|UPDATE|DELETE\s+FROM)\s+(?:([\w\"]+)\.)?[\"\[]?([a-zA-Z_][a-zA-Z0-9_]*)[\"\]]?",
    re.I,
)
CREATE_TABLE_RE = re.compile(
    r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?(?:[\w\"]+\.)?[\"\[]?([a-zA-Z_][a-zA-Z0-9_]*)[\"\]]?\s*\(",
    re.I,
)
ENABLE_RLS_RE = re.compile(
    r"ALTER\s+TABLE\s+(?:ONLY\s+)?(?:IF\s+EXISTS\s+)?(?:[\w\"]+\.)?[\"\[]?([a-zA-Z_][a-zA-Z0-9_]*)[\"\]]?\s+ENABLE\s+ROW\s+LEVEL\s+SECURITY",
    re.I,
)
PRISMA_MODEL_RE = re.compile(r"^\s*model\s+([A-Za-z_][A-Za-z0-9_]*)\s*\{")
PRISMA_MAP_RE = re.compile(r'@@map\(\s*"([^"]+)"\s*\)')


@dataclass(frozen=True)
class Finding:
    rule_id: str
    severity: str
    file: str
    line: int
    message: str
    preview: str


def build_tenant_variants(
    raw_keys: list[str],
) -> tuple[re.Pattern[str], re.Pattern[str], str, str]:
    tokens: list[str] = []
    pascal_tokens: list[str] = []
    seen: set[str] = set()
    for raw in raw_keys:
        cleaned = re.sub(r"[^a-zA-Z0-9_-]", "", raw.strip())
        if not cleaned:
            continue
        parts = [p for p in re.split(r"[_-]|(?=[A-Z])", cleaned) if p]
        lower_parts = [p.lower() for p in parts]
        if not lower_parts:
            continue
        snake = "_".join(lower_parts)
        kebab = "-".join(lower_parts)
        camel = lower_parts[0] + "".join(p.capitalize() for p in lower_parts[1:])
        pascal = "".join(p.capitalize() for p in lower_parts)
        for cand in (snake, kebab, camel, pascal):
            if cand.lower() not in seen:
                seen.add(cand.lower())
                tokens.append(re.escape(cand))
        if pascal not in pascal_tokens:
            pascal_tokens.append(re.escape(pascal))
    if not tokens:
        tokens = ["tenant_id", "tenantId", "school_id", "schoolId", "org_id", "orgId"]
        pascal_tokens = ["TenantId", "SchoolId", "OrgId"]
    joined = "|".join(sorted(tokens, key=len, reverse=True))
    pascal_joined = "|".join(sorted(pascal_tokens, key=len, reverse=True))
    ident_re = re.compile(r"\b(?:" + joined + r")\b", re.I)
    accessor_re = re.compile(
        r"\b(?:"
        + joined
        + r"|(?:get|set|require|current|verified|expected|user|principal|session|auth)(?:"
        + pascal_joined
        + r"))\b",
        re.I,
    )
    return ident_re, accessor_re, joined, pascal_joined


def redact_preview(line: str, max_len: int = 100) -> str:
    compact = " ".join(line.strip().split())
    compact = CONN_STR_RE.sub("[REDACTED_URI]", compact)
    compact = JWT_RE.sub("[REDACTED_JWT]", compact)
    compact = SECRET_ASSIGN_RE.sub(r"\1[REDACTED]", compact)
    compact = LONG_HEX_RE.sub("[REDACTED_HEX]", compact)
    if len(compact) > max_len:
        return compact[: max_len - 3] + "..."
    return compact


def strip_line_comment(line: str, ext: str) -> str:
    if ext == ".py":
        in_quote: str | None = None
        for idx, ch in enumerate(line):
            if ch in ("'", '"') and (idx == 0 or line[idx - 1] != "\\"):
                if in_quote is None:
                    in_quote = ch
                elif in_quote == ch:
                    in_quote = None
            elif ch == "#" and in_quote is None:
                return line[:idx]
        return line
    if ext == ".sql":
        idx = line.find("--")
        return line[:idx] if idx >= 0 else line
    # C-style comments for Java/Kotlin/TS/JS/Prisma
    in_quote = None
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        if ch in ("'", '"') and (i == 0 or line[i - 1] != "\\"):
            if in_quote is None:
                in_quote = ch
            elif in_quote == ch:
                in_quote = None
        elif in_quote is None and ch == "/" and i + 1 < n and line[i + 1] == "/":
            return line[:i]
        i += 1
    return line


def is_comment_only(line: str, ext: str) -> bool:
    stripped = line.strip()
    if not stripped:
        return True
    if ext == ".py" and stripped.startswith("#"):
        return True
    if ext == ".sql" and (stripped.startswith("--") or stripped.startswith("/*") or stripped.startswith("*")):
        return True
    if stripped.startswith("//") or stripped.startswith("/*") or stripped.startswith("*"):
        return True
    return False


def code_window(lines: list[str], idx: int, ext: str, before: int, after: int) -> str:
    start = max(0, idx - before)
    end = min(len(lines), idx + after + 1)
    cleaned = [strip_line_comment(lines[i], ext) for i in range(start, end)]
    return "\n".join(cleaned)


TEST_DIR_NAMES = {"__tests__", "test", "tests"}
TEST_FILE_RE = re.compile(
    r"(?:Test\.java|Tests\.java|IT\.java|Test\.kt|\.test\.[jt]sx?|\.spec\.[jt]sx?|_test\.py|^test_.*\.py)$"
)


def is_test_path(rel_path: Path) -> bool:
    parts = rel_path.parts
    for i, part in enumerate(parts[:-1]):
        if part in TEST_DIR_NAMES:
            if part == "__tests__":
                return True
            if i > 0 and parts[i - 1] == "src":
                return True
    return bool(TEST_FILE_RE.search(rel_path.name))


def collect_files(target: Path, include_tests: bool = False) -> tuple[list[Path], int]:
    files: list[Path] = []
    skipped = 0
    if target.is_file():
        if not target.name.startswith(".") and target.suffix.lower() in ALLOWED_EXTS:
            return [target], 0
        return [], 1

    for dp, dirnames, filenames in os.walk(target):
        kept_dirs: list[str] = []
        for d in sorted(dirnames):
            if d.startswith(".") or d in SKIP_DIRS:
                skipped += 1
            else:
                kept_dirs.append(d)
        dirnames[:] = kept_dirs

        for fn in sorted(filenames):
            if fn.startswith("."):
                skipped += 1
                continue
            low = fn.lower()
            if low.endswith(".min.js") or low.endswith(".bundle.js"):
                skipped += 1
                continue
            fpath = Path(dp) / fn
            ext = fpath.suffix.lower()
            if ext not in ALLOWED_EXTS:
                skipped += 1
                continue
            if not include_tests and is_test_path(fpath.relative_to(target)):
                skipped += 1
                continue
            try:
                size = fpath.stat().st_size
            except OSError:
                skipped += 1
                continue
            limit = MAX_FILE_BYTES_SQL if ext == ".sql" else MAX_FILE_BYTES_CODE
            if size > limit:
                skipped += 1
                continue
            files.append(fpath)
    return files, skipped


def has_sql_or_precedence_bug(sql_text: str, tenant_re: re.Pattern[str]) -> bool:
    m_where = re.search(r"\bWHERE\b([\s\S]+)", sql_text, re.I)
    if not m_where:
        return False
    where_clause = m_where.group(1)
    # Stop before GROUP BY / ORDER BY / LIMIT / HAVING / UNION
    where_clause = re.split(
        r"\b(?:GROUP\s+BY|ORDER\s+BY|LIMIT|HAVING|UNION|RETURNING)\b",
        where_clause,
        maxsplit=1,
        flags=re.I,
    )[0]
    if not tenant_re.search(where_clause):
        return False
    # Walk top-level parenthesis depth=0 looking for bare OR after tenant filter
    depth = 0
    top_chars: list[str] = []
    for ch in where_clause:
        if ch == "(":
            depth += 1
            top_chars.append(" ")
        elif ch == ")":
            depth = max(0, depth - 1)
            top_chars.append(" ")
        elif depth == 0:
            top_chars.append(ch)
        else:
            top_chars.append(" ")
    top_level = "".join(top_chars)
    return bool(re.search(r"\bOR\b", top_level, re.I))


def extract_table_name(sql_snippet: str) -> str | None:
    m = RAW_SQL_TABLE_RE.search(sql_snippet)
    if not m:
        return None
    schema = (m.group(1) or "").strip('"').lower()
    table = m.group(2).lower()
    if schema in {"information_schema", "pg_catalog", "sys", "performance_schema"}:
        return schema
    return table


def extract_inline_sql_block(lines: list[str], idx: int, ext: str, max_lines: int = 12) -> str:
    collected: list[str] = []
    end = min(len(lines), idx + max_lines)
    for cur in range(idx, end):
        code_part = strip_line_comment(lines[cur], ext)
        if cur > idx:
            stripped = code_part.strip()
            if not stripped:
                break
            if stripped.startswith(("@Query", "@Modifying", "public ", "private ", "protected ", "def ", "async def ", "function ", "export ")):
                break
            if RAW_SQL_START_RE.search(code_part) and not stripped.startswith(("+", '"', "'")):
                break
        collected.append(code_part)
        stripped_cur = code_part.strip()
        if "nativeQuery" in code_part and stripped_cur.endswith(")"):
            break
        if cur > idx and (stripped_cur.endswith(";") or stripped_cur.endswith('")') or stripped_cur.endswith("')")):
            break
        if cur == idx and (stripped_cur.endswith(";") or stripped_cur.endswith('")') or stripped_cur.endswith("')")):
            break
    return "\n".join(collected)


def collect_rls_enabled_tables(sql_files: list[Path]) -> set[str]:
    rls_tables: set[str] = set()
    for fpath in sql_files:
        try:
            text = fpath.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for m in ENABLE_RLS_RE.finditer(text):
            rls_tables.add(m.group(1).lower())
    return rls_tables


def scan_sql_file(
    fpath: Path,
    rel_path: str,
    lines: list[str],
    tenant_re: re.Pattern[str],
    rls_tables: set[str],
) -> list[Finding]:
    findings: list[Finding] = []
    full_text = "\n".join(lines)

    # 1. POSTGRES_MISSING_RLS on CREATE TABLE blocks with tenant column
    for m in CREATE_TABLE_RE.finditer(full_text):
        table_name = m.group(1).lower()
        if table_name in GLOBAL_TABLES:
            continue
        start_pos = m.start()
        line_no = full_text.count("\n", 0, start_pos) + 1
        # Find closing ); of CREATE TABLE
        depth = 0
        end_pos = start_pos
        started = False
        for i in range(m.end() - 1, len(full_text)):
            ch = full_text[i]
            if ch == "(":
                depth += 1
                started = True
            elif ch == ")":
                depth -= 1
                if started and depth == 0:
                    end_pos = i + 1
                    break
        block = full_text[start_pos:end_pos]
        if tenant_re.search(block) and table_name not in rls_tables:
            findings.append(
                Finding(
                    rule_id="POSTGRES_MISSING_RLS",
                    severity=RULE_META["POSTGRES_MISSING_RLS"][0],
                    file=rel_path,
                    line=line_no,
                    message=(
                        "Table '"
                        + table_name
                        + "' contains a tenant column without ENABLE ROW LEVEL SECURITY"
                    ),
                    preview=redact_preview(lines[line_no - 1]),
                )
            )

    # 2. RAW_SQL_NO_TENANT on standalone SELECT/UPDATE/DELETE statements in SQL files
    stmt_start_line = 1
    buf: list[str] = []
    for idx, raw_line in enumerate(lines, start=1):
        code_part = strip_line_comment(raw_line, ".sql").strip()
        if not code_part:
            continue
        if not buf:
            stmt_start_line = idx
        buf.append(code_part)
        if ";" in code_part:
            stmt = " ".join(buf)
            buf = []
            upper = stmt.lstrip().upper()
            if upper.startswith(("CREATE ", "ALTER ", "DROP ", "INSERT ", "SET ", "GRANT ", "REVOKE ", "COMMENT ", "BEGIN", "COMMIT", "ROLLBACK")):
                continue
            if not RAW_SQL_START_RE.search(stmt):
                continue
            table_name = extract_table_name(stmt)
            if not table_name or table_name in GLOBAL_TABLES or table_name.startswith("pg_"):
                continue
            if "current_setting(" in stmt.lower():
                continue
            if not tenant_re.search(stmt):
                findings.append(
                    Finding(
                        rule_id="RAW_SQL_NO_TENANT",
                        severity=RULE_META["RAW_SQL_NO_TENANT"][0],
                        file=rel_path,
                        line=stmt_start_line,
                        message=(
                            "SQL statement on table '"
                            + table_name
                            + "' has no tenant filter predicate"
                        ),
                        preview=redact_preview(lines[stmt_start_line - 1]),
                    )
                )
            elif has_sql_or_precedence_bug(stmt, tenant_re):
                findings.append(
                    Finding(
                        rule_id="RAW_SQL_NO_TENANT",
                        severity=RULE_META["RAW_SQL_NO_TENANT"][0],
                        file=rel_path,
                        line=stmt_start_line,
                        message=(
                            "SQL statement on table '"
                            + table_name
                            + "' has unparenthesized OR that may bypass tenant filter"
                        ),
                        preview=redact_preview(lines[stmt_start_line - 1]),
                    )
                )
    return findings


def scan_prisma_file(
    rel_path: str,
    lines: list[str],
    tenant_re: re.Pattern[str],
    rls_tables: set[str],
) -> list[Finding]:
    findings: list[Finding] = []
    idx = 0
    n = len(lines)
    while idx < n:
        m = PRISMA_MODEL_RE.match(lines[idx])
        if not m:
            idx += 1
            continue
        model_name = m.group(1)
        start_line = idx + 1
        block_lines = [lines[idx]]
        idx += 1
        while idx < n:
            block_lines.append(lines[idx])
            if "}" in strip_line_comment(lines[idx], ".prisma"):
                idx += 1
                break
            idx += 1
        block = "\n".join(block_lines)
        if not tenant_re.search(block):
            continue
        mapped = PRISMA_MAP_RE.search(block)
        candidates = {model_name.lower()}
        snake = re.sub(r"(?<!^)(?=[A-Z])", "_", model_name).lower()
        candidates.add(snake)
        candidates.add(snake + "s")
        if mapped:
            candidates.add(mapped.group(1).lower())
        if not (candidates & rls_tables):
            findings.append(
                Finding(
                    rule_id="POSTGRES_MISSING_RLS",
                    severity=RULE_META["POSTGRES_MISSING_RLS"][0],
                    file=rel_path,
                    line=start_line,
                    message=(
                        "Prisma model '"
                        + model_name
                        + "' has a tenant field without matching SQL ENABLE ROW LEVEL SECURITY"
                    ),
                    preview=redact_preview(lines[start_line - 1]),
                )
            )
    return findings


def scan_code_file(
    rel_path: str,
    ext: str,
    lines: list[str],
    tenant_re: re.Pattern[str],
    tenant_accessor_re: re.Pattern[str],
    client_patterns: dict[str, list[re.Pattern[str]]],
) -> list[Finding]:
    findings: list[Finding] = []
    seen_rule_lines: set[tuple[str, int]] = set()

    def add_finding(rule_id: str, line_no: int, message: str, raw_line: str) -> None:
        key = (rule_id, line_no)
        if key in seen_rule_lines:
            return
        seen_rule_lines.add(key)
        findings.append(
            Finding(
                rule_id=rule_id,
                severity=RULE_META[rule_id][0],
                file=rel_path,
                line=line_no,
                message=message,
                preview=redact_preview(raw_line),
            )
        )

    is_java = ext in {".java", ".kt"}
    is_js = ext in {".ts", ".tsx", ".js", ".jsx"}
    is_py = ext == ".py"

    lang_key = "java" if is_java else ("js" if is_js else "py")
    client_res = client_patterns[lang_key]

    for idx, raw_line in enumerate(lines):
        if is_comment_only(raw_line, ext):
            continue
        code = strip_line_comment(raw_line, ext)
        line_no = idx + 1

        # 1. CLIENT_TRUSTED_TENANT
        for cre in client_res:
            if cre.search(code):
                win = code_window(lines, idx, ext, before=2, after=8)
                if not AUTH_VERIFY_RE.search(win):
                    add_finding(
                        "CLIENT_TRUSTED_TENANT",
                        line_no,
                        RULE_META["CLIENT_TRUSTED_TENANT"][1],
                        raw_line,
                    )
                break

        # 2. UNSCOPED_FIND_BY_ID
        unscoped_hit = False
        if is_java and UNSCOPED_JAVA_RE.search(code):
            unscoped_hit = True
        elif is_js and (UNSCOPED_JS_DIRECT_RE.search(code) or UNSCOPED_JS_PRISMA_MUT_RE.search(code)):
            # Skip obvious DOM helpers
            if "getElementById" not in code and "document." not in code:
                unscoped_hit = True
        elif is_py and UNSCOPED_PY_RE.search(code):
            unscoped_hit = True

        if unscoped_hit:
            win = code_window(lines, idx, ext, before=3, after=8)
            if not tenant_accessor_re.search(win) and not re.search(
                r"\b(?:assertSameTenant|verifyOwnership|checkTenantAccess|TenantContext\.(?:require|get))\w*\b",
                win,
            ):
                add_finding(
                    "UNSCOPED_FIND_BY_ID",
                    line_no,
                    RULE_META["UNSCOPED_FIND_BY_ID"][1],
                    raw_line,
                )

        # 3. RAW_SQL_NO_TENANT (inline raw SQL in Java/TS/JS/Python)
        if RAW_SQL_START_RE.search(code):
            sql_block = extract_inline_sql_block(lines, idx, ext, max_lines=12)
            table_name = extract_table_name(sql_block)
            if table_name and table_name not in GLOBAL_TABLES and not table_name.startswith("pg_"):
                if not tenant_re.search(sql_block):
                    add_finding(
                        "RAW_SQL_NO_TENANT",
                        line_no,
                        "Raw SQL referencing '" + table_name + "' without tenant filter predicate",
                        raw_line,
                    )
                elif has_sql_or_precedence_bug(sql_block, tenant_re):
                    add_finding(
                        "RAW_SQL_NO_TENANT",
                        line_no,
                        "Raw SQL referencing '"
                        + table_name
                        + "' has unparenthesized OR that may bypass tenant filter",
                        raw_line,
                    )

        # 5. REDIS_UNPREFIXED_KEY
        redis_hit = (
            (is_java and REDIS_JAVA_RE.search(code))
            or (is_js and REDIS_JS_RE.search(code))
            or (is_py and REDIS_PY_RE.search(code))
        )
        if redis_hit:
            win = code_window(lines, idx, ext, before=4, after=3)
            if not tenant_accessor_re.search(win) and not TENANT_CACHE_HELPER_RE.search(win):
                add_finding(
                    "REDIS_UNPREFIXED_KEY",
                    line_no,
                    RULE_META["REDIS_UNPREFIXED_KEY"][1],
                    raw_line,
                )

        # 6. STORAGE_UNSCOPED_PATH
        storage_hit = (
            (is_java and STORAGE_JAVA_RE.search(code) and not JDBC_RESULTSET_GET_OBJECT_RE.search(code))
            or (is_js and STORAGE_JS_RE.search(code))
            or (is_py and STORAGE_PY_RE.search(code))
        )
        if storage_hit:
            win = code_window(lines, idx, ext, before=5, after=8)
            if not tenant_accessor_re.search(win) and not STORAGE_GUARD_RE.search(win):
                add_finding(
                    "STORAGE_UNSCOPED_PATH",
                    line_no,
                    RULE_META["STORAGE_UNSCOPED_PATH"][1],
                    raw_line,
                )

        # 7. SCHEDULED_JOB_CONTEXT
        sched_hit = (
            (is_java and SCHEDULED_JAVA_RE.search(code))
            or (is_js and SCHEDULED_JS_RE.search(code))
            or (is_py and SCHEDULED_PY_RE.search(code))
        )
        if sched_hit:
            job_body = code_window(lines, idx, ext, before=0, after=25)
            if JOB_DATA_ACCESS_RE.search(job_body):
                if not JOB_TENANT_LOOP_RE.search(job_body) and not tenant_accessor_re.search(job_body):
                    add_finding(
                        "SCHEDULED_JOB_CONTEXT",
                        line_no,
                        RULE_META["SCHEDULED_JOB_CONTEXT"][1],
                        raw_line,
                    )

        # 8. EXPORT_BULK_ENDPOINT
        if EXPORT_HANDLER_RE.search(code):
            stripped = code.lstrip()
            if not stripped.startswith(("import ", "from ", "require(")):
                export_win = code_window(lines, idx, ext, before=3, after=18)
                has_auth = bool(AUTH_VERIFY_RE.search(export_win))
                has_tenant = bool(tenant_accessor_re.search(export_win))
                if not (has_auth and has_tenant):
                    add_finding(
                        "EXPORT_BULK_ENDPOINT",
                        line_no,
                        RULE_META["EXPORT_BULK_ENDPOINT"][1],
                        raw_line,
                    )

    return findings


def scan_repository(
    target: Path, tenant_keys: list[str], include_tests: bool = False
) -> dict:
    tenant_re, tenant_accessor_re, keys_joined, pascal_joined = build_tenant_variants(
        tenant_keys
    )

    client_patterns = {
        "java": [
            re.compile(CLIENT_INPUT_JAVA_RE_TMPL.replace("__KEYS__", keys_joined), re.I),
            re.compile(
                CLIENT_INPUT_JAVA_BODY_RE_TMPL.replace("__KEYS__", keys_joined).replace(
                    "__PASCAL_KEYS__", pascal_joined
                ),
                re.I,
            ),
        ],
        "js": [re.compile(CLIENT_INPUT_JS_RE_TMPL.replace("__KEYS__", keys_joined), re.I)],
        "py": [re.compile(CLIENT_INPUT_PY_RE_TMPL.replace("__KEYS__", keys_joined), re.I)],
    }

    files, skipped = collect_files(target, include_tests=include_tests)
    sql_files = [f for f in files if f.suffix.lower() == ".sql"]
    rls_tables = collect_rls_enabled_tables(sql_files)

    all_findings: list[Finding] = []
    base_root = target.parent if target.is_file() else target

    for fpath in files:
        try:
            content = fpath.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        lines = content.splitlines()
        rel_path = str(fpath.relative_to(base_root))
        ext = fpath.suffix.lower()

        if ext == ".sql":
            all_findings.extend(scan_sql_file(fpath, rel_path, lines, tenant_re, rls_tables))
        elif ext == ".prisma":
            all_findings.extend(scan_prisma_file(rel_path, lines, tenant_re, rls_tables))
        else:
            all_findings.extend(
                scan_code_file(
                    rel_path, ext, lines, tenant_re, tenant_accessor_re, client_patterns
                )
            )

    all_findings.sort(
        key=lambda f: (SEVERITY_ORDER.get(f.severity, 9), f.rule_id, f.file, f.line)
    )

    by_severity = Counter(f.severity for f in all_findings)
    by_rule = Counter(f.rule_id for f in all_findings)
    by_file = Counter(f.file for f in all_findings)

    return {
        "schema_version": "1.0",
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "target": str(target.resolve()),
        "tenant_keys": tenant_keys,
        "summary": {
            "files_scanned": len(files),
            "entries_skipped": skipped,
            "total_hotspots": len(all_findings),
            "rls_enabled_tables_detected": sorted(rls_tables),
            "by_severity": {
                sev: by_severity.get(sev, 0) for sev in ("CRITICAL", "HIGH", "MEDIUM", "LOW")
            },
            "by_rule": {rule: by_rule.get(rule, 0) for rule in RULE_META},
            "top_hotspot_files": [
                {"file": fname, "count": cnt} for fname, cnt in by_file.most_common(15)
            ],
        },
        "findings": [asdict(f) for f in all_findings],
    }


def render_markdown(report: dict, max_per_rule: int = 50) -> str:
    summary = report["summary"]
    lines: list[str] = []
    lines.append("# Multi-Tenant Static Security Hotspot Report")
    lines.append("")
    lines.append("- **Generated (UTC):** " + report["generated_at_utc"])
    lines.append("- **Target:** " + report["target"])
    lines.append("- **Tenant Keys:** " + ", ".join(report["tenant_keys"]))
    lines.append("- **Files Scanned:** " + str(summary["files_scanned"]))
    lines.append("- **Total Hotspots:** " + str(summary["total_hotspots"]))
    lines.append("")
    lines.append(
        "> **Note:** Static hotspots are triage leads. Manually verify each finding in code "
        "to separate True Positives from intentional Super-Admin or global lookup logic."
    )
    lines.append("")
    lines.append("## Summary by Severity")
    lines.append("")
    lines.append("| Severity | Count |")
    lines.append("| :--- | ---: |")
    for sev in ("CRITICAL", "HIGH", "MEDIUM", "LOW"):
        lines.append("| " + sev + " | " + str(summary["by_severity"].get(sev, 0)) + " |")
    lines.append("")
    lines.append("## Summary by Detector")
    lines.append("")
    lines.append("| Rule ID | Severity | Count | Description |")
    lines.append("| :--- | :---: | ---: | :--- |")
    for rule_id, (sev, desc) in RULE_META.items():
        cnt = summary["by_rule"].get(rule_id, 0)
        lines.append("| " + rule_id + " | " + sev + " | " + str(cnt) + " | " + desc + " |")
    lines.append("")

    if summary["top_hotspot_files"]:
        lines.append("## Top Hotspot Files")
        lines.append("")
        lines.append("| File | Hotspots |")
        lines.append("| :--- | ---: |")
        for item in summary["top_hotspot_files"]:
            lines.append("| " + item["file"] + " | " + str(item["count"]) + " |")
        lines.append("")

    grouped: dict[str, list[dict]] = defaultdict(list)
    for finding in report["findings"]:
        grouped[finding["rule_id"]].append(finding)

    lines.append("## Detailed Hotspots")
    lines.append("")
    if not report["findings"]:
        lines.append("No multi-tenant static hotspots detected.")
        lines.append("")
    else:
        for rule_id in RULE_META:
            items = grouped.get(rule_id, [])
            if not items:
                continue
            sev, desc = RULE_META[rule_id]
            lines.append("### " + rule_id + " (" + sev + " — " + str(len(items)) + ")")
            lines.append("")
            lines.append(desc)
            lines.append("")
            lines.append("| Location | Message | Redacted Preview |")
            lines.append("| :--- | :--- | :--- |")
            shown = items[:max_per_rule]
            for f in shown:
                loc = f["file"] + ":" + str(f["line"])
                safe_msg = f["message"].replace("|", "/")
                safe_prev = f["preview"].replace("|", "/")
                lines.append("| " + loc + " | " + safe_msg + " | " + safe_prev + " |")
            if len(items) > max_per_rule:
                omitted = len(items) - max_per_rule
                lines.append("")
                lines.append(
                    "... and "
                    + str(omitted)
                    + " additional hotspots for "
                    + rule_id
                    + " (see JSON output for complete list)."
                )
            lines.append("")

    return "\n".join(lines)


def parse_args(argv: Iterable[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Read-only SaaS multi-tenant isolation hotspot scanner."
    )
    parser.add_argument("target", help="Path to target repository directory or source file")
    parser.add_argument(
        "--tenant-keys",
        default="tenant_id,school_id,org_id,organization_id",
        help="Comma-separated tenant column/field names (default: tenant_id,school_id,org_id,organization_id)",
    )
    parser.add_argument("--out", help="Optional path to write Markdown report")
    parser.add_argument("--json", dest="json_out", help="Optional path to write JSON report")
    parser.add_argument(
        "--max-findings-per-rule",
        type=int,
        default=50,
        help="Maximum rows per rule in Markdown report (default: 50; JSON always contains all)",
    )
    parser.add_argument(
        "--include-tests",
        action="store_true",
        help="Include unit/integration test files in the scan (skipped by default)",
    )
    return parser.parse_args(list(argv))


def main(argv: Iterable[str]) -> int:
    args = parse_args(argv)
    target = Path(args.target)
    if not target.exists():
        sys.stderr.write("Error: target path does not exist: " + str(target) + "\n")
        return 2

    tenant_keys = [k.strip() for k in args.tenant_keys.split(",") if k.strip()]
    report = scan_repository(target, tenant_keys, include_tests=args.include_tests)

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            render_markdown(report, max_per_rule=max(1, args.max_findings_per_rule)),
            encoding="utf-8",
        )

    if args.json_out:
        json_path = Path(args.json_out)
        json_path.parent.mkdir(parents=True, exist_ok=True)
        json_path.write_text(
            json.dumps(report, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    summary = report["summary"]
    sys.stdout.write(
        "Scanned "
        + str(summary["files_scanned"])
        + " files | Total hotspots: "
        + str(summary["total_hotspots"])
        + " (HIGH="
        + str(summary["by_severity"]["HIGH"])
        + ", MEDIUM="
        + str(summary["by_severity"]["MEDIUM"])
        + ")\n"
    )
    for rule_id in RULE_META:
        cnt = summary["by_rule"][rule_id]
        if cnt:
            sys.stdout.write("  - " + rule_id + ": " + str(cnt) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
