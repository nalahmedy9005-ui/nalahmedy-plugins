# Runs inside an empty Windows Server container. A failing step stops the run and is reported by name.
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = 'Tls12'
function Step($name, [scriptblock]$do) {
  Write-Host "=== $name"; $global:LASTEXITCODE = 0
  try { & $do; if ($LASTEXITCODE -ne 0) { throw "exit $LASTEXITCODE" } } catch { Write-Host "::error title=windows-clean::$name failed: $($_.Exception.Message)"; exit 1 }
}
foreach ($c in 'python', 'node', 'ffmpeg', 'git', 'chrome') { if (Get-Command $c -ErrorAction SilentlyContinue) { Write-Host "::error title=windows-clean::container is not clean: $c"; exit 1 } }
Write-Host '::notice title=windows-clean::container has no python, node, ffmpeg, git or browser'
New-Item -ItemType Directory C:\t | Out-Null; Set-Location C:\t
Step 'python' { curl.exe -sSfLo py.exe https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe; Start-Process .\py.exe '/quiet InstallAllUsers=1 PrependPath=1 TargetDir=C:\Python312' -Wait }
Step 'node' {
  $all = curl.exe -sSf https://nodejs.org/dist/index.json | Out-String | ConvertFrom-Json
  $v = ($all | Where-Object { $_.lts } | Select-Object -First 1).version; if (-not $v) { throw 'no LTS version found' }
  curl.exe -sSfLo n.zip "https://nodejs.org/dist/$v/node-$v-win-x64.zip"; tar.exe -xf n.zip; Rename-Item "node-$v-win-x64" node }
Step 'ffmpeg' { curl.exe -sSfLo f.zip https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip; tar.exe -xf f.zip; Rename-Item (Get-ChildItem -Directory ffmpeg-*).Name ff }
Step 'git' {
  $u = (curl.exe -sSf https://api.github.com/repos/git-for-windows/git/releases/latest | Out-String | ConvertFrom-Json).assets | Where-Object name -like 'MinGit-*-64-bit.zip' | Where-Object name -notlike '*busybox*' | Select-Object -First 1
  curl.exe -sSfLo g.zip $u.browser_download_url; New-Item -ItemType Directory git | Out-Null; tar.exe -xf g.zip -C git }
$env:Path = "C:\Python312;C:\Python312\Scripts;C:\t\node;C:\t\ff\bin;C:\t\git\cmd;$env:Path"
Step 'chrome' { npx.cmd --yes @puppeteer/browsers install chrome@stable --path C:\t\chrome; $global:LASTEXITCODE = 0; $env:CHROME_PATH = (Get-ChildItem C:\t\chrome -Recurse -Filter chrome.exe | Select-Object -First 1).FullName; if (-not $env:CHROME_PATH) { throw 'no chrome.exe' } }
$env:PYTHONIOENCODING = 'utf-8'; $env:NV_QA_MODEL = 'none'; $env:NV_BRAND_FILE = 'none'
Copy-Item C:\repo\plugins\nalahmedy-video C:\p -Recurse; Set-Location C:\p
Step 'setup --install' {
  python setup_check.py --install; $code = $LASTEXITCODE
  if ($code -ne 0) {   # say what is missing in the public run page
    [Console]::OutputEncoding = [Text.Encoding]::UTF8
    $t = (cmd /c "python setup_check.py 2>&1") -join '%0A'
    $b = (cmd /c "$env:CHROME_PATH --headless --no-sandbox --dump-dom about:blank 2>&1" | Select-Object -Last 4) -join '%0A'
    Write-Host "::error title=windows-clean-report::$t%0Achrome: exit $LASTEXITCODE $b"; $global:LASTEXITCODE = $code; throw "exit $code"
  }
}
Step 'setup check' { python setup_check.py }
Step 'colors' { python motion-engine\test_colors.py }
Step 'voice tests' { python motion-engine\test_voice.py }
Step 'cover tests' { node engine\cover\test_cover.js }
Step 'render video and cover' {
  cmd /c "python motion-engine\ci_smoke.py ci_out > C:\t\r.log 2>&1"; $code = $LASTEXITCODE; $log = Get-Content C:\t\r.log -Encoding UTF8; $log
  if ($code -ne 0) {
    [Console]::OutputEncoding = [Text.Encoding]::UTF8; $t = ($log | Where-Object { $_.Trim() } | Select-Object -Last 45 | ForEach-Object { $_.Substring(0, [Math]::Min(170, $_.Length)) }) -join '%0A'
    Write-Host "::error title=windows-clean-render::$t"; $global:LASTEXITCODE = $code; throw "exit $code"
  }
}
Write-Host '::notice title=windows-clean::all steps passed on a clean Windows Server container'
