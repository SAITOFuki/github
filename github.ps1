Set-Location $PSScriptRoot

# Gitリポジトリを初期化し、対象フォルダーの全ファイルをステージする
git init
if ($LASTEXITCODE -ne 0) {
    throw "git init failed."
}

git add .
if ($LASTEXITCODE -ne 0) {
    throw "git add failed."
}

# ステージ済みの変更がある場合だけ、Copilot CLIでメッセージを生成してコミットする
git diff --cached --quiet
$diffExitCode = $LASTEXITCODE
if ($diffExitCode -eq 1) {
    $copilotCommand = Get-Command copilot -ErrorAction SilentlyContinue
    if ($copilotCommand) {
        $copilotPath = $copilotCommand.Source
    } else {
        $copilotPath = Join-Path $env:LOCALAPPDATA "GitHubCopilotCLI\copilot.exe"
    }

    if (-not (Test-Path $copilotPath)) {
        throw "GitHub Copilot CLI is required. Install it with: winget install GitHub.Copilot"
    }

    $prompt = "Read the staged changes with git diff --cached and generate one concise Japanese commit title. Return only the title on one line, without quotes or markdown."
    $commitMessage = & $copilotPath -p $prompt -s --no-ask-user --available-tools=shell "--allow-tool=shell(git diff)"
    if ($LASTEXITCODE -ne 0) {
        throw "Copilot CLI failed to generate a commit message."
    }

    $commitMessage = ($commitMessage -join " ").Trim()
    if ([string]::IsNullOrWhiteSpace($commitMessage)) {
        throw "Copilot CLI returned an empty commit message."
    }

    Write-Host "Generated commit message: $commitMessage"
    git commit -m $commitMessage
    if ($LASTEXITCODE -ne 0) {
        throw "Git commit failed."
    }
} elseif ($diffExitCode -ne 0) {
    throw "Failed to inspect staged changes."
}

# originリモートの有無を確認して、既存リポジトリへのpushか新規リポジトリ作成のどちらかを実行する
$remotes = git remote
if ($LASTEXITCODE -ne 0) {
    throw "Failed to read Git remotes."
}

if ($remotes -contains "origin") {
    git push -u origin HEAD
    if ($LASTEXITCODE -ne 0) {
        throw "Git push failed."
    }
} else {
    if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
        throw "GitHub CLI is required to create a new repository, but 'gh' was not found."
    }

    gh auth status *> $null
    if ($LASTEXITCODE -ne 0) {
        gh auth login
        if ($LASTEXITCODE -ne 0) {
            throw "GitHub CLI authentication failed."
        }
    }

    gh repo create --source=. --public --push
    if ($LASTEXITCODE -ne 0) {
        throw "GitHub repository creation or push failed."
    }
}
