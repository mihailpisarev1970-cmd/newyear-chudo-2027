$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$bin = 'C:\Program Files\PostgreSQL\17\bin'
$data = Join-Path $root '.postgres-data'
$logs = Join-Path $root '.postgres-log'
$envFile = Join-Path $root '.env'
$identity = [Security.Principal.WindowsIdentity]::GetCurrent()
$principal = [Security.Principal.WindowsPrincipal]::new($identity)
if ($principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw 'Запустите этот сценарий в обычном PowerShell, не от имени администратора.'
}
if ((Test-Path -LiteralPath $data) -or (Test-Path -LiteralPath $envFile)) {
    throw 'Каталог .postgres-data или файл .env уже существует. Сценарий ничего не перезаписывает.'
}
if (-not (Test-Path -LiteralPath (Join-Path $bin 'initdb.exe'))) {
    throw 'PostgreSQL 17 не найден по ожидаемому пути.'
}
if (Get-NetTCPConnection -LocalPort 55432 -State Listen -ErrorAction SilentlyContinue) {
    throw 'Порт 55432 уже занят. Остановите сценарий и проверьте, какой процесс его использует.'
}
$bytes = New-Object byte[] 32
[Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
$password = [Convert]::ToBase64String($bytes).Replace('+', 'A').Replace('/', 'B').TrimEnd('=')
$passwordFile = Join-Path ([IO.Path]::GetTempPath()) ([IO.Path]::GetRandomFileName())
try {
    [IO.File]::WriteAllText($passwordFile, $password, [Text.Encoding]::ASCII)
    & (Join-Path $bin 'initdb.exe') -D $data -U newyear --auth-host=scram-sha-256 --auth-local=scram-sha-256 --pwfile=$passwordFile --encoding=UTF8
    if ($LASTEXITCODE -ne 0) { throw 'Ошибка инициализации PostgreSQL.' }
    New-Item -ItemType Directory -Path $logs | Out-Null
    & (Join-Path $bin 'pg_ctl.exe') -D $data -l (Join-Path $logs 'postgres.log') -o '-h 127.0.0.1 -p 55432' -w start
    if ($LASTEXITCODE -ne 0) { throw 'Не удалось запустить PostgreSQL.' }
    $env:PGPASSWORD = $password
    & (Join-Path $bin 'createdb.exe') -h 127.0.0.1 -p 55432 -U newyear new_year_2027
    if ($LASTEXITCODE -ne 0) { throw 'Не удалось создать базу данных.' }
    $settings = @"
DJANGO_DEBUG=1
DJANGO_SECRET_KEY=$([Guid]::NewGuid().ToString('N'))$([Guid]::NewGuid().ToString('N'))
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_ENGINE=postgresql
POSTGRES_DB=new_year_2027
POSTGRES_USER=newyear
POSTGRES_PASSWORD=$password
POSTGRES_HOST=127.0.0.1
POSTGRES_PORT=55432
COUNTDOWN_TIME_ZONE=Europe/Moscow
FRONTEND_PORT=8080
"@
    [IO.File]::WriteAllText($envFile, $settings, [Text.Encoding]::UTF8)
    & (Join-Path $root '.venv\Scripts\python.exe') (Join-Path $root 'manage.py') migrate
    if ($LASTEXITCODE -ne 0) { throw 'Ошибка миграций Django.' }
    Write-Host 'Локальный PostgreSQL создан, миграции применены. Пароль сохранён в .env.'
} finally {
    Remove-Item Env:PGPASSWORD -ErrorAction SilentlyContinue
    Remove-Item -LiteralPath $passwordFile -Force -ErrorAction SilentlyContinue
}