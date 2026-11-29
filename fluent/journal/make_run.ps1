# make_run.ps1 - fill setup_template.jou for one run and (optionally) start Fluent 2ddp in batch.
# Example: .\make_run.ps1 -Tag F0 -Mesh test_left.msh -Rpm 2480 -Ramp 0.5 -DegPerStep 1 -Revs 1.1 -Iters 5 -Cores 4 -Start
param(
    [string]$Tag, [string]$Mesh, [double]$Rpm = 2480, [double]$Ramp = 2, [double]$DegPerStep = 0.5,
    [double]$Revs = 12, [int]$Iters = 20, [int]$Cores = 4, [double]$Tu = 1, [int]$AutoSaveSteps = 720, [int]$OMode = 2, [double]$Ecc = 0.014, [string]$CaseDir = 'case', [switch]$Start, [switch]$Detach
)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$omega = $Rpm * 2 * [Math]::PI / 60
$dt = ($DegPerStep * [Math]::PI / 180) / $omega
$nsteps = [int][Math]::Ceiling($Revs * 360 / $DegPerStep)
$U = $omega * 0.110
$k0 = 1.5 * [Math]::Pow(0.01 * $U, 2)
$om0 = [Math]::Sqrt($k0) / ([Math]::Pow(0.09, 0.25) * 0.01 * 0.070)
$inv = [Globalization.CultureInfo]::InvariantCulture
$map = @{
    '@TAG@' = $Tag; '@MESH@' = $Mesh; '@RPM@' = $Rpm.ToString('0.0###', $inv); '@RAMP@' = $Ramp.ToString('0.0###', $inv);
    '@DT@' = $dt.ToString('0.000000e+00', $inv); '@NSTEPS@' = "$nsteps"; '@ITERS@' = "$Iters";
    '@K0@' = $k0.ToString('0.00000', $inv); '@OM0@' = $om0.ToString('0.0', $inv); '@TU@' = $Tu.ToString('0.0##', $inv);
    '@AUTOSAVE@' = "$AutoSaveSteps"; '@OMODE@' = "$OMode."; '@ECC@' = $Ecc.ToString('0.0#####', $inv)
}
$txt = Get-Content (Join-Path $here 'setup_template.jou') -Raw
foreach ($k in $map.Keys) { $txt = $txt.Replace($k, $map[$k]) }
$out = Join-Path $here "run_$Tag.jou"
Set-Content -Path $out -Value $txt -Encoding ascii
"journal $out : rpm $Rpm, e $($map['@ECC@']) m, dt $($map['@DT@']) s ($DegPerStep deg), $nsteps steps ($Revs rev), $Iters it/step, k0 $($map['@K0@']), omega0 $($map['@OM0@'])"
if ($Start) {
    # each simultaneous run needs its own folder: libudf and pitch_check.csv live in the working directory
    $case = Join-Path (Split-Path -Parent $here) $CaseDir
    New-Item -ItemType Directory -Force $case | Out-Null
    Copy-Item (Join-Path (Split-Path -Parent $here) 'udf\cyclo_motion.c') $case -Force
    Remove-Item Env:NoDefaultCurrentDirectoryInExePath -ErrorAction SilentlyContinue
    $fl = 'D:\Ansys\ANSYS_FINAL\ANSYS Inc\ANSYS Student\v261\fluent\ntbin\win64\fluent.exe'
    if ($Detach) {
        # long runs: Fluent runs as its own process (no -Wait); follow run_$Tag.log / cyclo_forces_$Tag.out
        $p = Start-Process -FilePath $fl -ArgumentList '2ddp', '-g', "-t$Cores", '-i', "..\journal\run_$Tag.jou" `
            -WorkingDirectory $case -PassThru -WindowStyle Hidden
        "fluent started detached, launcher PID $($p.Id)"
    } else {
        $p = Start-Process -FilePath $fl -ArgumentList '2ddp', '-g', "-t$Cores", '-wait', '-i', "..\journal\run_$Tag.jou" `
            -WorkingDirectory $case -PassThru -Wait -NoNewWindow -RedirectStandardOutput (Join-Path $case "run_$Tag.log") -RedirectStandardError (Join-Path $case "run_$Tag.err")
        "fluent exit code: $($p.ExitCode)"
    }
}

