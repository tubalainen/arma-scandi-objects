# Waits for a "Reimport resource" window of any ArmaReforgerWorkbench process and dumps all UIA text in it.
param([int]$Seconds = 240, [string]$Out = "dialog.txt")
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$end = (Get-Date).AddSeconds($Seconds)
while ((Get-Date) -lt $end) {
  $procs = Get-Process | Where-Object { $_.Name -like 'ArmaReforgerWorkbench*' }
  foreach ($p in $procs) {
    $cond = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ProcessIdProperty, $p.Id)
    $wins = [System.Windows.Automation.AutomationElement]::RootElement.FindAll([System.Windows.Automation.TreeScope]::Children, $cond)
    foreach ($w in $wins) {
      if ($w.Current.Name -like '*Reimport*') {
        $all = $w.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
        $lines = @("WINDOW: " + $w.Current.Name)
        foreach ($e in $all) {
          $t = $e.Current.Name
          try { $vp = $e.GetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern); $t += " | " + $vp.Current.Value } catch {}
          $lines += ($e.Current.ControlType.ProgrammaticName + ": " + $t)
        }
        $lines | Out-File -Encoding utf8 $Out
        exit 0
      }
    }
  }
  Start-Sleep -Milliseconds 1000
}
"timeout" | Out-File -Encoding utf8 $Out
