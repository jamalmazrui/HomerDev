# getNuGet.ps1 -- one NuGet package, pinned, its .NET Framework assembly copied where the program will load it. Part of
# the HomerDev kit (1.450.0, 11 December 2026), refreshed into an app's scripts by its build.
#
#     getNuGet.cmd -Id Handlebars.Net -Version 2.1.4 -Dll Handlebars.dll            (run from the project folder)
#     getNuGet.cmd -Id Handlebars.Net -Version 2.1.4 -Dll Handlebars.dll -Out C:\Somewhere
#
# WHY THIS EXISTS. getPdfPig fetches one package and follows its whole dependency tree, because PdfPig needs seven
# assemblies. Most packages a Homer app wants are simpler: one assembly whose .NET Framework build needs nothing the
# Framework lacks. This fetches such a package by name and pinned version, the same way for every app, so no app grows
# its own download code (Homer DRY). Run it before getPdfPig in an app's build: getPdfPig writes the program's
# .exe.config from every managed assembly in exec, so the binding redirect for this one is written too.
#
# PINNED, WITH THE REASON WRITTEN WHERE THE APP CALLS IT. A version is never "the latest": the day a package drops its
# .NET Framework build, an unpinned build that worked yesterday fails with nothing changed here.
#
# COMPARE BEFORE DOWNLOADING. The package is unpacked once under work\packages\<Id>.<Version>; a later run finds it
# there and only copies the assembly, so no build downloads it twice.
#
# THE FRAMEWORK BUILD. The newest lib\net4x folder at or below net48 is taken, then netstandard2.0 if the package has
# no Framework build. The log says which.
param([string] $Id = "", [string] $Version = "", [string] $Dll = "", [string] $Out = "")
$ErrorActionPreference = 'Stop'
function Say($sText) { Write-Output ("  [nuget] " + $sText) }

if ($Id -eq "" -or $Version -eq "" -or $Dll -eq "") {
  Say "usage: getNuGet -Id <package> -Version <version> -Dll <assembly.dll> [-Out <folder>]"
  exit 2
}
if ($Out -eq "") { $Out = Join-Path $PWD 'exec' }
if (-not (Test-Path $Out)) { New-Item -ItemType Directory -Path $Out | Out-Null }
$sPackages = Join-Path $PWD 'work\packages'
$sUnpacked = Join-Path $sPackages ($Id + '.' + $Version)
Say ("getNuGet " + $Id + " " + $Version + ", assembly " + $Dll + ", into " + $Out + "; PowerShell " + $PSVersionTable.PSVersion + ", cwd " + $PWD)

if (Test-Path (Join-Path $sUnpacked ($Id + '.nuspec'))) {
  Say ($Id + " " + $Version + " is already unpacked under work\packages; not downloaded again")
} else {
  [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
  $ProgressPreference = 'SilentlyContinue'
  $sUrl = 'https://www.nuget.org/api/v2/package/' + $Id + '/' + $Version
  $sZip = Join-Path $env:TEMP ($Id + '.' + $Version + '.nupkg.zip')
  Say ("downloading " + $sUrl)
  try {
    Invoke-WebRequest -Uri $sUrl -OutFile $sZip -UseBasicParsing
  } catch {
    Say ("could not download " + $sUrl + ": " + $_.Exception.Message)
    exit 1
  }
  if (Test-Path $sUnpacked) { Remove-Item -Recurse -Force $sUnpacked }
  New-Item -ItemType Directory -Path $sUnpacked -Force | Out-Null
  Add-Type -AssemblyName System.IO.Compression.FileSystem
  [IO.Compression.ZipFile]::ExtractToDirectory($sZip, $sUnpacked)
  Remove-Item -Force $sZip
  Say ("unpacked into " + $sUnpacked)
}

$sLib = Join-Path $sUnpacked 'lib'
if (-not (Test-Path $sLib)) { Say ("the package has no lib folder: " + $sLib); exit 1 }
$lsFolders = @(Get-ChildItem -Path $sLib -Directory | ForEach-Object { $_.Name })
Say ("frameworks in the package: " + ($lsFolders -join ', '))
$sChosen = ""
foreach ($sWant in @('net48', 'net472', 'net471', 'net47', 'net462', 'net461', 'net46', 'net452', 'net451', 'net45', 'net40', 'netstandard2.0')) {
  if ($lsFolders -contains $sWant -and (Test-Path (Join-Path (Join-Path $sLib $sWant) $Dll))) { $sChosen = $sWant; break }
}
if ($sChosen -eq "") { Say ("no .NET Framework or netstandard2.0 build of " + $Dll + " in " + $sLib); exit 1 }
$sSource = Join-Path (Join-Path $sLib $sChosen) $Dll
Copy-Item -Path $sSource -Destination (Join-Path $Out $Dll) -Force
$oName = [Reflection.AssemblyName]::GetAssemblyName((Join-Path $Out $Dll))
Say ("copied " + $Dll + " from lib\" + $sChosen + ", assembly version " + $oName.Version + ", into " + $Out)
exit 0
