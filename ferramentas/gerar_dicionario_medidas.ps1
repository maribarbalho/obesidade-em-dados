# Gera docs/05-dicionario-de-medidas.md a partir do modelo TMDL (fonte única de verdade).
# Uso (Windows PowerShell 5.1, com o Power BI Desktop instalado):
#   powershell -NoProfile -File ferramentas\gerar_dicionario_medidas.ps1
$raiz = Split-Path -Parent $PSScriptRoot
$tom = "C:\Program Files\Microsoft Power BI Desktop\bin\Microsoft.PowerBI.Tabular.dll"
try { Add-Type -Path $tom -ErrorAction Stop } catch { }
$db = [Microsoft.AnalysisServices.Tabular.TmdlSerializer]::DeserializeDatabaseFromFolder("$raiz\Obesidade em Dados.SemanticModel\definition")
$sb = New-Object System.Text.StringBuilder
[void]$sb.AppendLine("# Dicionário de medidas")
[void]$sb.AppendLine("")
[void]$sb.AppendLine("Gerado automaticamente a partir do modelo TMDL por ``ferramentas/gerar_dicionario_medidas.ps1``. Não edite à mão: altere a descrição da medida no modelo e gere de novo.")
[void]$sb.AppendLine("")
$medidas = $db.Model.Tables["_Medidas"].Measures | Sort-Object DisplayFolder, Name
[void]$sb.AppendLine("Total: $($medidas.Count) medidas.")
foreach ($grupo in ($medidas | Group-Object DisplayFolder)) {
  [void]$sb.AppendLine("")
  [void]$sb.AppendLine("## $($grupo.Name)")
  [void]$sb.AppendLine("")
  foreach ($m in $grupo.Group) {
    [void]$sb.AppendLine("### $($m.Name)")
    [void]$sb.AppendLine("")
    if ($m.Description) { [void]$sb.AppendLine($m.Description.Trim()); [void]$sb.AppendLine("") }
    $fmt = if ($m.FormatString) { "``$($m.FormatString)``" } else { "texto" }
    $cat = if ($m.DataCategory) { " · categoria de dados: $($m.DataCategory)" } else { "" }
    [void]$sb.AppendLine("Formato: $fmt$cat")
    [void]$sb.AppendLine("")
    [void]$sb.AppendLine('```dax')
    [void]$sb.AppendLine($m.Expression.Trim())
    [void]$sb.AppendLine('```')
    [void]$sb.AppendLine("")
  }
}
[IO.File]::WriteAllText("$raiz\docs\05-dicionario-de-medidas.md", $sb.ToString(), (New-Object Text.UTF8Encoding $false))
"Dicionário gerado: $($medidas.Count) medidas"
