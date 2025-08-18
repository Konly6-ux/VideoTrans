Write-Host "=== 一键安装 Windows 日语语音包（系统TTS）==="
Write-Host "此脚本将为 Windows 添加日语语言与语音功能（需管理员权限）"

try {
  # 添加日语语言包
  Write-Host "添加日语语言（ja-JP）..."
  $lang = New-WinUserLanguageList -Language "ja-JP"
  Set-WinUserLanguageList -LanguageList $lang -Force

  # 安装语音组件
  Write-Host "安装语音组件..."
  dism /Online /Add-Capability /CapabilityName:Language.Basic~~~ja-JP~0.0.1.0 | Out-Null
  dism /Online /Add-Capability /CapabilityName:Language.Handwriting~~~ja-JP~0.0.1.0 | Out-Null
  dism /Online /Add-Capability /CapabilityName:Language.Speech~~~ja-JP~0.0.1.0 | Out-Null

  Write-Host "完成。建议重启电脑以使日语语音包生效。"
} catch {
  Write-Error $_
  exit 1
}


