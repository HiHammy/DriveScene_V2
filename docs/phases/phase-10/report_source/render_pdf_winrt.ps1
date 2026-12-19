$ErrorActionPreference='Stop'
$root='C:\Users\Michael\Downloads\DriveScene_Phase10_Final_Report_20261218'
$out=Join-Path $root 'pdf_render_check'
if (!(Test-Path $out)){New-Item -ItemType Directory $out | Out-Null}
Add-Type -AssemblyName System.Runtime.WindowsRuntime
[Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime] | Out-Null
[Windows.Data.Pdf.PdfDocument,Windows.Data.Pdf,ContentType=WindowsRuntime] | Out-Null
[Windows.Data.Pdf.PdfPageRenderOptions,Windows.Data.Pdf,ContentType=WindowsRuntime] | Out-Null
[Windows.Storage.Streams.InMemoryRandomAccessStream,Windows.Storage.Streams,ContentType=WindowsRuntime] | Out-Null
[Windows.Graphics.Imaging.BitmapEncoder,Windows.Graphics.Imaging,ContentType=WindowsRuntime] | Out-Null
$generic=[System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {$_.Name -eq 'AsTask' -and $_.IsGenericMethodDefinition -and $_.GetGenericArguments().Count -eq 1 -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'} | Select-Object -First 1
$action=[System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {$_.Name -eq 'AsTask' -and !$_.IsGenericMethod -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncAction'} | Select-Object -First 1
if(!$generic -or !$action){throw 'WinRT await methods unavailable'}
function AwaitResult($op,$type){
 $task=$generic.MakeGenericMethod($type).Invoke($null,@($op))
 $task.Wait();return $task.Result
}
function AwaitAction($op){
 $task=$action.Invoke($null,@($op));$task.Wait()
}
$f=AwaitResult ([Windows.Storage.StorageFile]::GetFileFromPathAsync((Join-Path $root 'DriveScene_V2_Phase10_Technical_Report.pdf'))) ([Windows.Storage.StorageFile])
$pdf=AwaitResult ([Windows.Data.Pdf.PdfDocument]::LoadFromFileAsync($f)) ([Windows.Data.Pdf.PdfDocument])
Write-Output ("ACTUAL PDF PAGES: "+$pdf.PageCount)
for($i=0;$i -lt $pdf.PageCount;$i++){
  $pg=$pdf.GetPage([uint32]$i)
  $stream=New-Object Windows.Storage.Streams.InMemoryRandomAccessStream
  $opt=New-Object Windows.Data.Pdf.PdfPageRenderOptions
  $opt.DestinationWidth=[uint32]720
  $opt.BitmapEncoderId=[Windows.Graphics.Imaging.BitmapEncoder]::PngEncoderId
  AwaitAction ($pg.RenderToStreamAsync($stream,$opt))
  $stream.Seek(0)
  $net=[System.IO.WindowsRuntimeStreamExtensions]::AsStreamForRead($stream)
  $filename=Join-Path $out ('page_{0:000}.png' -f ($i+1))
  $fs=[System.IO.File]::Create($filename)
  try {$net.CopyTo($fs)} finally {$fs.Dispose();$net.Dispose();$stream.Dispose();$pg.Dispose()}
  if(($i+1)%25 -eq 0 -or $i -eq 0){Write-Output ("Rendered "+($i+1)+"/"+$pdf.PageCount)}
}
Write-Output ("ACTUAL PDF RENDER COMPLETE: "+$pdf.PageCount)
