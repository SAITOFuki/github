"""
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\github.ps1
"""

Set-Location $PSScriptRoot

# GitHub CLIにログイン済みか確認し、未ログインならブラウザ認証を開始する
gh auth status *> $null
if ($LASTEXITCODE -ne 0) {
    gh auth login
}

# Gitリポジトリを初期化し、対象フォルダーの全ファイルをステージする
git init
git add .

# ステージ済みの変更がある場合だけ最初のコミットを作成する
git diff --cached --quiet
if ($LASTEXITCODE -ne 0) {
    git commit -m "first commit"
}

# originリモートの有無を確認して、既存リポジトリへのpushか新規リポジトリ作成のどちらかを実行する
$remotes = git remote
if ($remotes -contains "origin") {
    git push -u origin HEAD
} else {
    gh repo create --source=. --public --push
}
