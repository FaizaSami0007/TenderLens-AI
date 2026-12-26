# Phase 13C — PostgreSQL Localhost Remediation Execution Record

**Phase:** 13C — PostgreSQL Localhost Binding Remediation & Production Security Verification  
**Status:** **BLOCKED** (Requires Windows Administrator privileges; `IS_ADMIN=False` in the current shell)  
**Date:** 2026-12-26  

## 1. Administrator Preflight Result
- Checked `[Security.Principal.WindowsPrincipal]` role `Administrator`: **`IS_ADMIN=False`**.
- Per Phase 13C authorization and Windows security rules, no privilege escalation was attempted, `C:\Program Files\PostgreSQL\17\data\postgresql.conf` was not modified, and `postgresql-x64-17` was not restarted.

## 2. Owner-Run Administrator PowerShell Procedure

Execute the following script in an **elevated Administrator PowerShell** window:

```powershell
$ErrorActionPreference = "Stop"
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) { throw "Run in an elevated Administrator PowerShell." }

$dataDir = "C:\Program Files\PostgreSQL\17\data"
$conf    = Join-Path $dataDir "postgresql.conf"
$hba     = Join-Path $dataDir "pg_hba.conf"
$ts      = Get-Date -Format "yyyyMMdd_HHmmss"
$confBak = "$conf.bak_$ts"
$hbaBak  = "$hba.bak_$ts"

# 1. Back up postgresql.conf and pg_hba.conf without overwriting prior backups
Copy-Item $conf $confBak -Force
Copy-Item $hba  $hbaBak  -Force
Write-Output "CONF_BACKUP=$confBak (SHA256=$((Get-FileHash $confBak -Algorithm SHA256).Hash))"
Write-Output "HBA_BACKUP=$hbaBak (SHA256=$((Get-FileHash $hbaBak -Algorithm SHA256).Hash))"

# 2. Set listen_addresses = 'localhost'
$text = [System.IO.File]::ReadAllText($conf)
$updated = [regex]::Replace($text, "(?m)^listen_addresses\s*=\s*'[^']*'", "listen_addresses = 'localhost'")
if ($updated -eq $text) { throw "Failed to locate active listen_addresses = '...' line." }
[System.IO.File]::WriteAllText($conf, $updated, (New-Object System.Text.UTF8Encoding($false)))

# 3. Restart PostgreSQL 17 service once
Restart-Service -Name "postgresql-x64-17"
$svc = Get-Service -Name "postgresql-x64-17"
if ($svc.Status -ne "Running") { throw "postgresql-x64-17 failed to enter Running state." }

# 4. Verify active config and TCP listeners
Select-String -Path $conf -Pattern "^listen_addresses\s*="
netstat -ano | Select-String ":5432 "
```
