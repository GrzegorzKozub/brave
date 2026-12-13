foreach ($manifest in Get-ChildItem (Join-Path $PSScriptRoot '*\host\*.json')) {
  foreach ($key in `
    'HKCU:\Software\Google\Chrome\NativeMessagingHosts', `
    'HKCU:\Software\BraveSoftware\Brave-Origin\NativeMessagingHosts' `
  ) {
    New-Item (Join-Path $key $manifest.BaseName) -Value $manifest.FullName -Force | Out-Null
  }
}
