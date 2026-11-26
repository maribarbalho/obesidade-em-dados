# Renderiza as telas de fundo (PNG, 2x) a partir de ferramentas/layout_fundos.json,
# gerado por gerar_relatorio.py. Usa GDI+ (System.Drawing) e as fontes Segoe do Windows.
# Uso: powershell -NoProfile -File ferramentas\renderizar_fundos.ps1
param([string]$Spec = "", [string]$OutDir = "")
$ErrorActionPreference = "Stop"
$raiz = Split-Path -Parent $PSScriptRoot
if (-not $Spec) { $Spec = Join-Path $PSScriptRoot "layout_fundos.json" }
if (-not $OutDir) { $OutDir = Join-Path $raiz "Obesidade em Dados.Report\StaticResources\RegisteredResources" }
Add-Type -AssemblyName System.Drawing
$cfg = Get-Content $Spec -Raw -Encoding UTF8 | ConvertFrom-Json
$K = [double]$cfg.scale

function Get-Cor([string]$hex, [int]$alpha = 255) {
  $h = $hex.TrimStart('#')
  return [Drawing.Color]::FromArgb($alpha, [Convert]::ToInt32($h.Substring(0,2),16), [Convert]::ToInt32($h.Substring(2,2),16), [Convert]::ToInt32($h.Substring(4,2),16))
}
function New-Arredondado([double]$x, [double]$y, [double]$w, [double]$h, [double]$r, [bool]$soTopo = $false) {
  $p = New-Object Drawing.Drawing2D.GraphicsPath
  $x=$x*$K; $y=$y*$K; $w=$w*$K; $h=$h*$K; $d=[math]::Max(1,$r*2*$K)
  if ($r -le 0) { $p.AddRectangle((New-Object Drawing.RectangleF $x,$y,$w,$h)); return $p }
  $p.AddArc($x, $y, $d, $d, 180, 90)
  $p.AddArc($x+$w-$d, $y, $d, $d, 270, 90)
  if ($soTopo) { $p.AddLine($x+$w, $y+$h, $x, $y+$h) }
  else { $p.AddArc($x+$w-$d, $y+$h-$d, $d, $d, 0, 90); $p.AddArc($x, $y+$h-$d, $d, $d, 90, 90) }
  $p.CloseFigure(); return $p
}
function Draw-Texto($g, [string]$txt, [double]$x, [double]$y, [double]$w, [double]$size, [string]$cor, [bool]$bold = $false, [string]$align = "left", [int]$alpha = 255, [string]$fam = "") {
  if (-not $fam) { $fam = $(if ($bold) { "Segoe UI Semibold" } else { "Segoe UI" }) }
  $f = New-Object Drawing.Font($fam, [single]($size*$K), [Drawing.FontStyle]::Regular, [Drawing.GraphicsUnit]::Point)
  $b = New-Object Drawing.SolidBrush (Get-Cor $cor $alpha)
  $sf = New-Object Drawing.StringFormat
  $sf.Alignment = $(switch ($align) { "center" { "Center" } "right" { "Far" } default { "Near" } })
  $rect = New-Object Drawing.RectangleF ([single]($x*$K)), ([single]($y*$K)), ([single]([math]::Max($w,1)*$K)), ([single](400*$K))
  $g.DrawString($txt, $f, $b, $rect, $sf)
  $f.Dispose(); $b.Dispose()
}
function Draw-Glifo($g, [string]$glifo, [double]$cx, [double]$cy, [double]$size, [string]$cor, [int]$alpha = 255) {
  if ($glifo -eq "forkknife") {
    $pen = New-Object Drawing.Pen((Get-Cor $cor $alpha), [single](1.6*$K)); $pen.StartCap = "Round"; $pen.EndCap = "Round"
    $s = $size/16.0
    $X = { param($v) [single](($cx + $v*$s)*$K) }; $Y = { param($v) [single](($cy + $v*$s)*$K) }
    # garfo
    $g.DrawLine($pen, (& $X -5), (& $Y -8), (& $X -5), (& $Y 8))
    $g.DrawLine($pen, (& $X -8), (& $Y -8), (& $X -8), (& $Y -3))
    $g.DrawLine($pen, (& $X -2), (& $Y -8), (& $X -2), (& $Y -3))
    $g.DrawArc($pen, (& $X -8), (& $Y -6), [single](6*$s*$K), [single](6*$s*$K), 0, 180)
    # faca
    $p = New-Object Drawing.Drawing2D.GraphicsPath
    $p.AddLine((& $X 5), (& $Y 8), (& $X 5), (& $Y -8))
    $p.AddBezier((& $X 5), (& $Y -8), (& $X 9), (& $Y -6), (& $X 9), (& $Y 0), (& $X 5), (& $Y 1))
    $g.DrawPath($pen, $p); $pen.Dispose(); return
  }
  $code = [Convert]::ToInt32($glifo, 16)
  $f = New-Object Drawing.Font("Segoe Fluent Icons", [single]($size*$K), [Drawing.FontStyle]::Regular, [Drawing.GraphicsUnit]::Point)
  $b = New-Object Drawing.SolidBrush (Get-Cor $cor $alpha)
  $sf = New-Object Drawing.StringFormat; $sf.Alignment = "Center"; $sf.LineAlignment = "Center"
  $box = $size*2.2
  $rect = New-Object Drawing.RectangleF ([single](($cx-$box/2)*$K)), ([single](($cy-$box/2)*$K)), ([single]($box*$K)), ([single]($box*$K))
  $g.DrawString([string][char]$code, $f, $b, $rect, $sf); $f.Dispose(); $b.Dispose()
}
function Draw-Card($g, $c) {
  $r = $(if ($c.r -ne $null) { [double]$c.r } else { 14 })
  if ($c.shadow) {
    for ($i = 1; $i -le 10; $i++) {
      $sp = New-Arredondado ($c.x - $i*0.7) ($c.y - $i*0.7 + 2) ($c.w + $i*1.4) ($c.h + $i*1.4) ($r + $i*0.7)
      $sb = New-Object Drawing.SolidBrush (Get-Cor "#14272E" ([int][math]::Max(1, 6 - $i*0.5)))
      $g.FillPath($sb, $sp); $sb.Dispose(); $sp.Dispose()
    }
  }
  $p = New-Arredondado $c.x $c.y $c.w $c.h $r
  $fill = $(if ($c.fill) { $c.fill } else { "#FFFFFF" })
  $fb = New-Object Drawing.SolidBrush (Get-Cor $fill ($(if ($c.alpha -ne $null) { [int]$c.alpha } else { 255 })))
  $g.FillPath($fb, $p); $fb.Dispose()
  if ($c.header) {
    $g.SetClip($p)
    $hp = New-Object Drawing.RectangleF ([single]($c.x*$K)), ([single]($c.y*$K)), ([single]($c.w*$K)), ([single]($c.header.h*$K))
    $lg = New-Object Drawing.Drawing2D.LinearGradientBrush($hp, (Get-Cor $c.header.c1), (Get-Cor $c.header.c2), [single]0)
    $g.FillRectangle($lg, $hp); $lg.Dispose(); $g.ResetClip()
  }
  if ($c.accent) {
    $g.SetClip($p)
    $ab = New-Object Drawing.SolidBrush (Get-Cor $c.accent)
    $g.FillRectangle($ab, [single]($c.x*$K), [single]($c.y*$K), [single](4*$K), [single]($c.h*$K)); $ab.Dispose(); $g.ResetClip()
  }
  if ($c.border) { $pen = New-Object Drawing.Pen((Get-Cor $c.border), [single](1*$K)); $g.DrawPath($pen, $p); $pen.Dispose() }
  $p.Dispose()
  if ($c.icon) {
    $ts = $(if ($c.icon.tile) { [double]$c.icon.tile } else { 40 })
    $tx = $c.x + $(if ($c.icon.dx -ne $null) { [double]$c.icon.dx } else { 16 })
    $ty = $c.y + $(if ($c.icon.dy -ne $null) { [double]$c.icon.dy } else { ($c.h - $ts)/2 })
    $tp = New-Arredondado $tx $ty $ts $ts 10
    $tb = New-Object Drawing.SolidBrush (Get-Cor $c.icon.bg); $g.FillPath($tb, $tp); $tb.Dispose(); $tp.Dispose()
    Draw-Glifo $g $c.icon.glyph ($tx + $ts/2) ($ty + $ts/2) $(if ($c.icon.size) { [double]$c.icon.size } else { 13 }) $c.icon.color
  }
}
function Draw-Sidebar($g, $sb, [double]$H) {
  $w = [double]$sb.w
  $rect = New-Object Drawing.RectangleF 0, 0, ([single]($w*$K)), ([single]($H*$K))
  $lg = New-Object Drawing.Drawing2D.LinearGradientBrush($rect, (Get-Cor "#0E2A2E"), (Get-Cor "#173F45"), [single]90)
  $g.FillRectangle($lg, $rect); $lg.Dispose()
  # autora: foto recortada em círculo + nome (link para o portfólio fica num botão transparente por cima)
  $ax = 20; $ay = 22; $ad = 46
  $ring = New-Object Drawing.SolidBrush (Get-Cor "#FFFFFF" 40)
  $g.FillEllipse($ring, [single](($ax-2)*$K), [single](($ay-2)*$K), [single](($ad+4)*$K), [single](($ad+4)*$K)); $ring.Dispose()
  if ($sb.foto -and (Test-Path $sb.foto)) {
    $img = [Drawing.Image]::FromFile($sb.foto)
    $clip = New-Object Drawing.Drawing2D.GraphicsPath
    $clip.AddEllipse([single]($ax*$K), [single]($ay*$K), [single]($ad*$K), [single]($ad*$K))
    $g.SetClip($clip)
    $c = $sb.crop
    $src = New-Object Drawing.Rectangle ([int]($c[0] - $c[2]/2)), ([int]($c[1] - $c[2]/2)), ([int]$c[2]), ([int]$c[2])
    $dst = New-Object Drawing.Rectangle ([int]($ax*$K)), ([int]($ay*$K)), ([int]($ad*$K)), ([int]($ad*$K))
    $g.DrawImage($img, $dst, $src, [Drawing.GraphicsUnit]::Pixel)
    $g.ResetClip(); $clip.Dispose(); $img.Dispose()
  }
  Draw-Texto $g "Mariana Barbalho" 74 27 132 10.5 "#FFFFFF" $true
  Draw-Texto $g "Ver portfólio ↗" 74 46 132 8.5 "#9CC3C1"
  $pen = New-Object Drawing.Pen((Get-Cor "#FFFFFF" 26), [single](1*$K)); $g.DrawLine($pen, [single](20*$K), [single](86*$K), [single](($w-20)*$K), [single](86*$K)); $pen.Dispose()
  Draw-Texto $g "ANÁLISES" 24 102 160 7.5 "#6F9A9C" $true
  $i = 0
  foreach ($it in $sb.items) {
    $y = [double]$sb.y0 + $i * [double]$sb.step
    if ($i -eq [int]$sb.active) {
      $ap = New-Arredondado 12 $y ($w-24) 40 10
      $ab = New-Object Drawing.SolidBrush (Get-Cor "#FFFFFF" 30); $g.FillPath($ab, $ap); $ab.Dispose(); $ap.Dispose()
      $bp = New-Arredondado 12 ($y+10) 3 20 1.5
      $bb = New-Object Drawing.SolidBrush (Get-Cor "#9CC9C5"); $g.FillPath($bb, $bp); $bb.Dispose(); $bp.Dispose()
      $cor = "#FFFFFF"; $corI = "#B5DAD6"
    } else { $cor = "#A7C4C6"; $corI = "#7FA5A7" }
    Draw-Glifo $g $it.glyph 36 ($y+20) 12 $corI
    Draw-Texto $g $it.label 56 ($y+10) 140 10 $cor ($i -eq [int]$sb.active)
    $i++
  }
  $fy = $H - 92
  $pen = New-Object Drawing.Pen((Get-Cor "#FFFFFF" 26), [single](1*$K)); $g.DrawLine($pen, [single](20*$K), [single]($fy*$K), [single](($w-20)*$K), [single]($fy*$K)); $pen.Dispose()
  # LinkedIn: ícone "in" + texto (link em botão transparente por cima)
  $lp = New-Arredondado 24 ($fy+16) 30 30 7
  $lb = New-Object Drawing.SolidBrush (Get-Cor "#FFFFFF" 34); $g.FillPath($lb, $lp); $lb.Dispose(); $lp.Dispose()
  Draw-Texto $g "in" 24 ($fy+19) 30 11.5 "#FFFFFF" $true "center"
  Draw-Texto $g "LinkedIn" 64 ($fy+15) 130 10 "#FFFFFF" $true
  Draw-Texto $g "Conecte-se comigo ↗" 64 ($fy+32) 130 8.5 "#9CC3C1"
  Draw-Texto $g "Dados: UCI ML Repository" 24 ($fy+62) 180 7.5 "#6F9A9C"
}

New-Item -ItemType Directory -Force $OutDir | Out-Null
foreach ($pg in $cfg.pages) {
  $bmp = New-Object Drawing.Bitmap ([int]($pg.w*$K)), ([int]($pg.h*$K))
  $g = [Drawing.Graphics]::FromImage($bmp)
  $g.SmoothingMode = "AntiAlias"; $g.TextRenderingHint = "AntiAliasGridFit"; $g.InterpolationMode = "HighQualityBicubic"; $g.PixelOffsetMode = "HighQuality"
  $g.Clear((Get-Cor $pg.canvas))
  if ($pg.gradient) {
    $gr = New-Object Drawing.RectangleF 0, 0, ([single]($pg.w*$K)), ([single]($pg.h*$K))
    $gb = New-Object Drawing.Drawing2D.LinearGradientBrush($gr, (Get-Cor $pg.gradient.c1), (Get-Cor $pg.gradient.c2), [single]$pg.gradient.angle)
    $g.FillRectangle($gb, $gr); $gb.Dispose()
  }
  foreach ($gl in $pg.glows) {
    # brilho radial suave: elipse com degradê do centro (cor) para a borda (transparente)
    $ep = New-Object Drawing.Drawing2D.GraphicsPath
    $ep.AddEllipse([single](($gl.x - $gl.r)*$K), [single](($gl.y - $gl.r)*$K), [single](2*$gl.r*$K), [single](2*$gl.r*$K))
    $pb = New-Object Drawing.Drawing2D.PathGradientBrush($ep)
    $pb.CenterColor = (Get-Cor $gl.color ([int]$gl.alpha))
    $pb.SurroundColors = [Drawing.Color[]]@((Get-Cor $gl.color 0))
    $g.FillPath($pb, $ep); $pb.Dispose(); $ep.Dispose()
  }
  if ($pg.sidebar) { Draw-Sidebar $g $pg.sidebar ([double]$pg.h) }
  foreach ($c in $pg.cards) { Draw-Card $g $c }
  foreach ($a in $pg.avatars) {
    if ($pg.foto -and (Test-Path $pg.foto)) {
      $ring = New-Object Drawing.SolidBrush (Get-Cor "#FFFFFF" 40)
      $g.FillEllipse($ring, [single](($a.x-2)*$K), [single](($a.y-2)*$K), [single](($a.d+4)*$K), [single](($a.d+4)*$K)); $ring.Dispose()
      $img = [Drawing.Image]::FromFile($pg.foto)
      $clip = New-Object Drawing.Drawing2D.GraphicsPath
      $clip.AddEllipse([single]($a.x*$K), [single]($a.y*$K), [single]($a.d*$K), [single]($a.d*$K)); $g.SetClip($clip)
      $c2 = $pg.crop
      $src = New-Object Drawing.Rectangle ([int]($c2[0] - $c2[2]/2)), ([int]($c2[1] - $c2[2]/2)), ([int]$c2[2]), ([int]$c2[2])
      $dst = New-Object Drawing.Rectangle ([int]($a.x*$K)), ([int]($a.y*$K)), ([int]($a.d*$K)), ([int]($a.d*$K))
      $g.DrawImage($img, $dst, $src, [Drawing.GraphicsUnit]::Pixel)
      $g.ResetClip(); $clip.Dispose(); $img.Dispose()
    }
  }
  foreach ($t in $pg.texts) { Draw-Texto $g $t.text $t.x $t.y $t.w $t.size $t.color ([bool]$t.bold) $(if ($t.align) { $t.align } else { "left" }) -fam $(if ($t.font) { $t.font } else { "" }) }
  foreach ($b in $pg.badges) {
    $bp = New-Arredondado $b.x $b.y $b.d $b.d ($b.d/2)
    $bb = New-Object Drawing.SolidBrush (Get-Cor $b.fill); $g.FillPath($bb, $bp); $bb.Dispose(); $bp.Dispose()
    Draw-Texto $g $b.text $b.x ($b.y + $b.d*0.16) $b.d ($b.d*0.42) $b.color $true "center"
  }
  $g.Dispose()
  $bmp.Save((Join-Path $OutDir $pg.file), [Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
  "fundo: $($pg.file)"
}
