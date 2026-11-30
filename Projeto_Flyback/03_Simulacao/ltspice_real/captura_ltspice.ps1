# Capturas de tela reais do LTspice. Para cada vista de capturas/vistas.json (gerado por caderno_medicoes.py):
# grava o .plt ao lado do .raw (paineis, tracos e janela de tempo), abre o .raw no LTspice, espera as curvas
# aparecerem, captura a janela do LTspice e acrescenta embaixo uma faixa com o titulo e os valores medidos x teoria.
# Uso: powershell -ExecutionPolicy Bypass -File captura_ltspice.ps1 [-So C01_entrada_90V.png]
# (arquivo so com ASCII: os textos com acento vem do vistas.json)
param([string]$So = "", [int]$Largura = 1500, [int]$Altura = 800, [int]$EsperaMax = 120)
$aqui = Split-Path -Parent $MyInvocation.MyCommand.Path
$exe = Join-Path $env:LOCALAPPDATA "Programs\ADI\LTspice\LTspice.exe"
Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @'
using System; using System.Drawing; using System.Drawing.Text; using System.Runtime.InteropServices;
public class Cap {
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint f);
  [DllImport("user32.dll")] public static extern bool MoveWindow(IntPtr h, int x, int y, int w, int hh, bool rp);
  [DllImport("user32.dll")] public static extern bool ShowWindowAsync(IntPtr h, int c);
  [DllImport("user32.dll", CharSet = CharSet.Auto)] public static extern IntPtr FindWindowEx(IntPtr p, IntPtr a, string cls, string t);
  [DllImport("user32.dll")] public static extern IntPtr SendMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  public static void MaxFilho(IntPtr h) {
    IntPtr mdi = FindWindowEx(h, IntPtr.Zero, "MDIClient", null);
    if (mdi == IntPtr.Zero) return;
    IntPtr f = SendMessage(mdi, 0x0229, IntPtr.Zero, IntPtr.Zero);          // WM_MDIGETACTIVE
    if (f != IntPtr.Zero) SendMessage(mdi, 0x0225, f, IntPtr.Zero);         // WM_MDIMAXIMIZE
  }
  public static Bitmap Foto(IntPtr h) {
    RECT r; GetWindowRect(h, out r); int w = r.R - r.L, a = r.B - r.T;
    Bitmap b = new Bitmap(w, a);
    using (Graphics g = Graphics.FromImage(b)) { IntPtr dc = g.GetHdc(); PrintWindow(h, dc, 2); g.ReleaseHdc(dc); }
    return b;
  }
  // conta pixels coloridos (tracos) na area das curvas, para saber se o .raw ja carregou
  public static int Coloridos(Bitmap b) {
    int n = 0;
    for (int y = 130; y < b.Height - 60; y += 3) for (int x = 60; x < b.Width - 20; x += 3) {
      Color c = b.GetPixel(x, y); int mx = Math.Max(c.R, Math.Max(c.G, c.B)), mn = Math.Min(c.R, Math.Min(c.G, c.B));
      if (mx > 150 && mx - mn > 120) n++;
    }
    return n;
  }
  public static void Salva(Bitmap foto, string titulo, string[] linhas, string arq) {
    int alt = 44 + 23 * linhas.Length + 10;
    using (Bitmap b = new Bitmap(foto.Width, foto.Height + alt)) {
      using (Graphics g = Graphics.FromImage(b)) {
        g.Clear(Color.White); g.DrawImage(foto, 0, 0, foto.Width, foto.Height);
        g.TextRenderingHint = TextRenderingHint.ClearTypeGridFit;
        using (Font ft = new Font("Segoe UI", 12f, FontStyle.Bold)) using (Font fl = new Font("Segoe UI", 11f)) {
          g.DrawString(titulo, ft, Brushes.Black, 12, foto.Height + 8);
          for (int i = 0; i < linhas.Length; i++) g.DrawString(linhas[i], fl, Brushes.Black, 12, foto.Height + 40 + 23 * i);
        }
      }
      b.Save(arq, System.Drawing.Imaging.ImageFormat.Png);
    }
  }
}
'@
$vistas = Get-Content (Join-Path $aqui "capturas\vistas.json") -Raw -Encoding UTF8 | ConvertFrom-Json
foreach ($v in $vistas) {
  if ($So -and $v.arquivo -ne $So) { continue }
  $plt = [IO.Path]::ChangeExtension($v.raw, ".plt")
  [IO.File]::WriteAllText($plt, $v.plt, [Text.Encoding]::ASCII)
  $p = Start-Process -FilePath $exe -ArgumentList ('"' + $v.raw + '"') -PassThru
  $h = [IntPtr]::Zero
  for ($i = 0; $i -lt 60 -and $h -eq [IntPtr]::Zero; $i++) { Start-Sleep -Milliseconds 500; $p.Refresh(); $h = $p.MainWindowHandle }
  if ($h -eq [IntPtr]::Zero) { Write-Output ("sem janela: " + $v.arquivo); continue }
  [Cap]::ShowWindowAsync($h, 1) | Out-Null
  [Cap]::MoveWindow($h, 40, 30, $Largura, $Altura, $true) | Out-Null
  Start-Sleep -Seconds 3
  [Cap]::MaxFilho($h)
  $n = 0; $t0 = Get-Date
  while (((Get-Date) - $t0).TotalSeconds -lt $EsperaMax) {
    Start-Sleep -Seconds 3
    $b = [Cap]::Foto($h); $n = [Cap]::Coloridos($b); $b.Dispose()
    if ($n -gt 150) { break }
  }
  Start-Sleep -Seconds 4
  [Cap]::MaxFilho($h)
  Start-Sleep -Seconds 1
  $b = [Cap]::Foto($h)
  [Cap]::Salva($b, $v.titulo, [string[]]$v.faixa, (Join-Path $aqui ("capturas\" + $v.arquivo)))
  $b.Dispose()
  Stop-Process -Id $p.Id -Force
  Start-Sleep -Milliseconds 800
  Write-Output ("ok: " + $v.arquivo + " (" + $n + " px de traco, " + [int]((Get-Date) - $t0).TotalSeconds + " s)")
}
