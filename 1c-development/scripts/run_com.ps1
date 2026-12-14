# Запуск внешней обработки через COM-соединение и запись результата в файл.
# Обработка должна иметь в модуле объекта: Функция Выполнить() Экспорт ... Возврат Текст; КонецФункции
# Пример: .\run_com.ps1 -Base "C:\Bases\Demo" -Epf "C:\work\Check.epf" -Out "C:\work\out.txt"
param(
    [Parameter(Mandatory)] [string]$Base,
    [Parameter(Mandatory)] [string]$Epf,
    [Parameter(Mandatory)] [string]$Out,
    [string]$User = "Администратор",
    [string]$Password = ""
)
$conn = "File=""$Base"";Usr=""$User"";"
if ($Password) { $conn += "Pwd=""$Password"";" }
$c = New-Object -ComObject V83.COMConnector
$b = $c.Connect($conn)
$p = $b.ВнешниеОбработки.Создать($Epf, $false)
$r = $p.Выполнить()
[IO.File]::WriteAllText($Out, $r, [Text.Encoding]::UTF8)
