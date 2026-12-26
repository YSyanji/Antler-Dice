$ErrorActionPreference='Stop'
& .\py\python.exe tavern.py
if ($LASTEXITCODE) {exit 1}
& "$env:APPDATA\.minecraft\runtime\java-runtime-epsilon\bin\java.exe" '-DbundlerMainClass=net.minecraft.gametest.Main' -Xmx1G -jar server.jar --packs antler-tests --tests tavern:check --universe antler-world > antler.log
Select-String logs/latest.log -Pattern 'ANTLER_|/ERROR|execution stopped due to limit|Failed to load' | ForEach-Object {$_.Line -replace '.*ANTLER_', ''}
if ($LASTEXITCODE) {exit 1}
$log=Get-Content logs/latest.log -Raw
if ($log -match '/ERROR|execution stopped due to limit') {throw 'Server error'}
foreach ($flag in 'MODELS AIM GAP CLOSED TWO RESETKIT SHARED NEW25 LASTSLOT MINI BOTH SIDE EDGE MINICLEAR'.Split(' ')) {
    if ($log -notmatch "ANTLER_$flag\b") {throw "Missing check: $flag"}
}
foreach ($flag in 'BOARD DICE WAIT DUEL SEAT1 SEAT2 CUPAUTH NOSKIP SHAKE POUR SCATTER TARGET FLIGHT LAND AUTH PICK LIFT INVALID LOCK STILL BUST PASS RUN HOT WIN PAYOUT PAID SOLO AUTOCUP BOT BANK 111555 123455 222222 111155 234561 222334 123451 666666 VACATE REDHOST LIMIT AIKIT RESCUE ONCE BELL SPEND PURSE SLOTS PURSEPAGE UNEQUIP HOSTONLY FANG LEAVE TRANSFER STRESS64 CLEAR'.Split(' ')) {
    if ($log -notmatch "ANTLER_$flag\b") {throw "Missing check: $flag"}
}
