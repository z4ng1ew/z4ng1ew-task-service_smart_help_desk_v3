# tree.ps1 — Универсальный скрипт для вывода дерева проекта с игнором мусора ✅

# Загружаем паттерны из .treeignore, если есть
$ignorePatterns = Get-Content .treeignore -ErrorAction SilentlyContinue | `
    Where-Object { $_ -notmatch "^\s*#" -and $_ -notmatch "^\s*$" }

# Если .treeignore нет или он пустой → используем дефолтные
if (-not $ignorePatterns) {
    $ignorePatterns = @(
        # JS/React
        "node_modules",
        "dist",
        "build",
        ".next",
        ".cache",
        "coverage",
        "package-lock.json",
        "yarn.lock",

        # Python
        "__pycache__",
        "*.pyc",
        "*.pyo",
        "*.pyd",
        "venv",

        # Общее
        ".git",
        "*.log",
        "*.tmp",
        "*.map",
        ".DS_Store",
        "*.lock",
        "*.bak",
        "temp/",
        "tmp/"
    )
}

# Получаем корневую директорию
$root = Get-Location

# Заголовок
Write-Host "Project Tree (ignoring configured patterns):" -ForegroundColor Green
Write-Host ("=" * 60)

# Рекурсивный обход файлов/папок
Get-ChildItem -Recurse -Force | ForEach-Object {
    # Относительный путь (удаляем корень и нормализуем слеши)
    $relativePath = $_.FullName.Substring($root.Path.Length + 1).Replace('\', '/')

    # Проверяем, нужно ли игнорировать по любому из паттернов
    $shouldIgnore = $false
    foreach ($pattern in $ignorePatterns) {
        if ($relativePath -like "*$pattern*") {
            $shouldIgnore = $true
            break
        }
    }

    # Пропускаем, если совпало с игнор-паттерном
    if ($shouldIgnore) { return }

    # Определяем уровень вложенности
    $parts = $relativePath -split '[\\/]' | Where-Object { $_ }
    $depth = $parts.Count - 1
    $indent = "  " * $depth

    # Выводим с форматированием
    if ($_.PSIsContainer) {
        Write-Host "${indent}+ $($_.Name)/" -ForegroundColor Cyan
    } else {
        Write-Host "${indent}- $($_.Name)" -ForegroundColor White
    }
}

# 👇 Если хочешь запускать без подписи (разовый запуск)
# Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass