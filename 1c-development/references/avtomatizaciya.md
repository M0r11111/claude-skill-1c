# Автоматизация 1С без кликов

## Пакетный Конфигуратор
Базовая строка (лог читать в UTF-8-sig):
```
1cv8.exe DESIGNER /F"<папка базы>" /N"<пользователь>" [/P"<пароль>"] /DisableStartupDialogs /DisableStartupMessages <команды> /Out"<лог>"
```
| Задача | Команда |
|---|---|
| Выгрузить конфигурацию в XML | `/DumpConfigToFiles <dir>` |
| Загрузить всё из XML | `/LoadConfigFromFiles <dir> /UpdateDBCfg` |
| Загрузить точечно | `/LoadConfigFromFiles <dir> -listFile <list.txt> -partial /UpdateDBCfg` (list — полные пути изменённых файлов, UTF-8 BOM) |
| Обновить БД (F7) | `/UpdateDBCfg` |
| Проверка модулей/конфигурации | `/CheckModules -ThinClient -Server` , `/CheckConfig -ConfigLogIntegrity -IncorrectReferences -ThinClient -Server -UnreferenceProcedures` |
| Выгрузить/загрузить .dt | `/DumpIB <файл.dt>` , `/RestoreIB <файл.dt>` |
| Выгрузить .cf | `/DumpCfg <файл.cf>` |
| Создать пустую базу | `1cv8.exe CREATEINFOBASE File="<dir>"` |
| Расширение | те же команды с `-Extension <Имя>`; `.cfe` — `/DumpCfg f.cfe -Extension Имя` |
| Внешняя обработка из XML | `/LoadExternalDataProcessorOrReportFromFiles <root.xml> <out.epf>` |
| И обратно | `/DumpExternalDataProcessorOrReportToFiles <dir> <file.epf>` |
| Объединение | `/MergeCfg <cf> -Settings <xml> -ClearUnresolvedRefs` |

- Открытый Конфигуратор держит `1Cv8.1CD` — для чтения скопировать файл базы в scratchpad и работать с копией. Если Конфигуратор открыт пользователем — после загрузки на копии в его окне: «Конфигурация → Загрузить конфигурацию из файлов».
- Образцы XML нового вида объекта: создать объект в песочнице (копия базы / демо БСП `1Cv8_demo.cf`) и выгрузить.

## Проверка данных
1. **Внешняя обработка** (собрать из XML шаблоном `scripts/epf1c.py`): модуль объекта/формы пишет результат в txt; запуск
   `1cv8.exe ENTERPRISE /F<база> /N"Администратор" /RunModeOrdinaryApplication /Execute x.epf` (в конце `ЗавершитьРаботуСистемы(Ложь)`).
2. **COM** (работает на 8.3.27, см. `scripts/run_com.ps1`):
   ```powershell
   $c = New-Object -ComObject V83.COMConnector
   $b = $c.Connect('File="<база>";Usr="Администратор";')
   $p = $b.ВнешниеОбработки.Создать('<x.epf>', $false); $r = $p.Выполнить()
   ```
3. Заполнение тестовых данных — той же обработкой, в транзакции; проведение документов кодом (`Записать(РежимЗаписиДокумента.Проведение)`).

## Проверка .dt перед сдачей
CREATEINFOBASE пустой базы → `/RestoreIB` → `/CheckModules` + обработка-проверка данных → сравнить с ожидаемым. Свойства конфигурации (Имя, Синоним, Поставщик = фамилия и имя, Версия) — проверить в выгрузке `Configuration.xml`.

## Скрипты (`scripts/`)
Настройка — переменными окружения: `ONEC_IB` (каталог базы, обязательно), `ONEC_WORK` (рабочая папка), `ONEC_CFG` (папка XML-выгрузки), `ONEC_EXE` (по умолчанию ищется новейший 1cv8.exe), `ONEC_USER`, `ONEC_PWD`.
- `lib1c.py` — XML-шапка объектов, `syn()`/`lstr()` (многоязычные строки), `rd()/wr()` файлов выгрузки (UTF-8 BOM), `add_child()` в Configuration.xml, `run()` пакетного Конфигуратора, `load()` точечной загрузки изменённых файлов, `dump_to()`, `code(path, section)` — достать заготовку кода из BSL-файла.
- `epf1c.py` — `build_epf(name, body, out_txt)`: внешняя обработка-проверка, пишет результат в txt и закрывает клиент (`run_epf`); `build_com_epf` + `run_com` — то же через COM.
- `skd1c.py` — генерация схем компоновки данных и отчётов.
- `run_com.ps1 -Base -Epf -Out [-User -Password]` — запуск обработки через COM из PowerShell.

Пример:
```python
import os; os.environ["ONEC_IB"] = r"C:\Bases\Demo"
from epf1c import *
dump_to("cfg")                                   # выгрузить конфигурацию
epf = build_epf("Проверка", '\tТ.ДобавитьСтроку(Метаданные.Имя + " " + Метаданные.Версия);', os.path.join(S, "out.txt"))
run_epf(epf)                                     # результат в out.txt
```
