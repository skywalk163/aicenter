# 家庭智能中心 - 配置文件测试脚本

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "     家庭智能中心 - 配置文件测试" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host ""

# 检查APPDATA环境变量
$appdata = $env:APPDATA
if (-not $appdata) {
    Write-Host "❌ APPDATA环境变量未设置" -ForegroundColor Red
    exit 1
}
Write-Host "✅ APPDATA: $appdata" -ForegroundColor Green

# 检查配置目录
$configDir = Join-Path $appdata "home-intelligence-center\config"
Write-Host ""
Write-Host "配置目录: $configDir" -ForegroundColor Yellow

if (Test-Path $configDir) {
    Write-Host "✅ 配置目录已存在" -ForegroundColor Green

    # 列出配置文件
    Write-Host ""
    Write-Host "配置文件列表:" -ForegroundColor Yellow
    Get-ChildItem $configDir | ForEach-Object {
        if ($_.PSIsContainer) {
            Write-Host "  📁 $($_.Name)" -ForegroundColor Cyan
        } else {
            Write-Host "  📄 $($_.Name) ($($_.Length) bytes)" -ForegroundColor Green
        }
    }

    # 检查必需的配置文件
    Write-Host ""
    Write-Host "检查必需配置文件:" -ForegroundColor Yellow
    $requiredFiles = @("llm.yaml", "asr.yaml", "tts.yaml", "server.yaml")
    foreach ($file in $requiredFiles) {
        $filePath = Join-Path $configDir $file
        if (Test-Path $filePath) {
            Write-Host "  ✅ $file" -ForegroundColor Green
        } else {
            Write-Host "  ❌ $file (缺失)" -ForegroundColor Red
        }
    }

    # 显示llm.yaml内容
    $llmConfig = Join-Path $configDir "llm.yaml"
    if (Test-Path $llmConfig) {
        Write-Host ""
        Write-Host "LLM配置预览:" -ForegroundColor Yellow
        Write-Host "----------------------------------------" -ForegroundColor Gray
        Get-Content $llmConfig -First 10 | ForEach-Object { Write-Host "  $_" -ForegroundColor Gray }
        Write-Host "----------------------------------------" -ForegroundColor Gray
    }
} else {
    Write-Host "❌ 配置目录不存在" -ForegroundColor Red
    Write-Host ""
    Write-Host "提示: 首次启动服务时会自动创建配置文件" -ForegroundColor Yellow
    Write-Host "运行: home-intelligence-center" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "测试完成" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host ""
