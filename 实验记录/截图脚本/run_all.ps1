$ErrorActionPreference = "Stop"
$base = "C:\Users\37926\Desktop\project\计算机学习\操作系统\2026年重庆大学操作系统大作业-学生资料\实验记录"
$shots = @(
  @{ name = "S00a"; title = "S00a 环境与构建" },
  @{ name = "S00b"; title = "S00b ELF 头 LOAD INTERP sha256" },
  @{ name = "S01a"; title = "S01a lab1 启动栈 GDB" },
  @{ name = "S01b"; title = "S01b lab1 组号标记" },
  @{ name = "S02";  title = "S02 lab2 格式化与长度边界" },
  @{ name = "S04";  title = "S04 lab4 SVC 与异常现场" },
  @{ name = "S05a"; title = "S05a lab5 1000Hz" },
  @{ name = "S05b"; title = "S05b lab5c 500Hz" },
  @{ name = "S06";  title = "S06 lab6 6c 任务与调度" },
  @{ name = "S07a"; title = "S07a lab7 初值0" },
  @{ name = "S07b"; title = "S07b lab7c 初值1" },
  @{ name = "S08";  title = "S08 lab8 MMU 分页" },
  @{ name = "S10a"; title = "S10a lab10 交互 top tick topxxx" },
  @{ name = "S10b"; title = "S10b lab10 边界 271 272 burst" },
  @{ name = "S10c"; title = "S10c lab10c 满载与 02 对照" }
)
New-Item -ItemType Directory -Force -Path "$base\截图\分图" | Out-Null
foreach ($s in $shots) {
  $n = $s.name
  Write-Output "=== capturing $n"
  & "$base\截图脚本\capture.ps1" -BashScript "$base\截图脚本\$n.sh" -Out "$base\截图\分图\$n.png" -Title $s.title -ReadyFile "$base\截图脚本\ready\$n.flag"
}
