from lib1c import *
import shutil

def build_epf(name, server_body, out_txt, extra=''):
    """server_body — тело процедуры Заполнение(Т) на сервере (BSL)"""
    d = os.path.join(S, 'epf_' + name)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(os.path.join(d, name, 'Forms', 'Форма', 'Ext', 'Form'))
    def w(rel, t):
        with open(os.path.join(d, rel), 'w', encoding='utf-8-sig', newline='\n') as f: f.write(t)
    w(f'{name}.xml', f'''<?xml version="1.0" encoding="UTF-8"?>
<MetaDataObject xmlns="http://v8.1c.ru/8.3/MDClasses" xmlns:v8="http://v8.1c.ru/8.1/data/core" xmlns:xr="http://v8.1c.ru/8.3/xcf/readable" xmlns:xs="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" version="2.20">
	<ExternalDataProcessor uuid="{u()}">
		<InternalInfo>
			<xr:ContainedObject>
				<xr:ClassId>c3831ec8-d8d5-4f93-8a22-f9bfae07327f</xr:ClassId>
				<xr:ObjectId>{u()}</xr:ObjectId>
			</xr:ContainedObject>
			<xr:GeneratedType name="ExternalDataProcessorObject.{name}" category="Object">
				<xr:TypeId>{u()}</xr:TypeId>
				<xr:ValueId>{u()}</xr:ValueId>
			</xr:GeneratedType>
		</InternalInfo>
		<Properties>
			<Name>{name}</Name>
			<Synonym/>
			<Comment/>
			<DefaultForm>ExternalDataProcessor.{name}.Form.Форма</DefaultForm>
			<AuxiliaryForm/>
		</Properties>
		<ChildObjects><Form>Форма</Form></ChildObjects>
	</ExternalDataProcessor>
</MetaDataObject>''')
    w(f'{name}/Forms/Форма.xml', f'''<?xml version="1.0" encoding="UTF-8"?>
<MetaDataObject xmlns="http://v8.1c.ru/8.3/MDClasses" xmlns:v8="http://v8.1c.ru/8.1/data/core" xmlns:xr="http://v8.1c.ru/8.3/xcf/readable" xmlns:xs="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" version="2.20">
	<Form uuid="{u()}">
		<Properties>
			<Name>Форма</Name>
			<Synonym/>
			<Comment/>
			<FormType>Managed</FormType>
			<IncludeHelpInContents>false</IncludeHelpInContents>
			<UsePurposes>
				<v8:Value xsi:type="app:ApplicationUsePurpose" xmlns:app="http://v8.1c.ru/8.2/managed-application/core">PlatformApplication</v8:Value>
			</UsePurposes>
			<ExtendedPresentation/>
		</Properties>
	</Form>
</MetaDataObject>''')
    w(f'{name}/Forms/Форма/Ext/Form.xml', f'''<?xml version="1.0" encoding="UTF-8"?>
<Form xmlns="http://v8.1c.ru/8.3/xcf/logform" xmlns:app="http://v8.1c.ru/8.2/managed-application/core" xmlns:cfg="http://v8.1c.ru/8.1/data/enterprise/current-config" xmlns:v8="http://v8.1c.ru/8.1/data/core" xmlns:xr="http://v8.1c.ru/8.3/xcf/readable" xmlns:xs="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" version="2.20">
	<Events>
		<Event name="OnOpen">ПриОткрытии</Event>
		<Event name="OnCreateAtServer">ПриСозданииНаСервере</Event>
	</Events>
	<Attributes>
		<Attribute name="Объект" id="1">
			<Type>
				<v8:Type>cfg:ExternalDataProcessorObject.{name}</v8:Type>
			</Type>
			<MainAttribute>true</MainAttribute>
		</Attribute>
	</Attributes>
</Form>''')
    w(f'{name}/Forms/Форма/Ext/Form/Module.bsl', f'''&НаСервере
Процедура ПриСозданииНаСервере(Отказ, СтандартнаяОбработка)
	Т = Новый ТекстовыйДокумент;
	Попытка
		Заполнение(Т);
	Исключение
		Т.ДобавитьСтроку("ОШИБКА: " + ПодробноеПредставлениеОшибки(ИнформацияОбОшибке()));
	КонецПопытки;
	Т.Записать("{out_txt}", КодировкаТекста.UTF8);
КонецПроцедуры

&НаСервереБезКонтекста
Процедура Заполнение(Т)
{server_body}
КонецПроцедуры

{extra}

&НаКлиенте
Процедура ПриОткрытии(Отказ)
	ЗавершитьРаботуСистемы(Ложь);
КонецПроцедуры
''')
    epf = os.path.join(d, name + '.epf')
    rc, out = run(['/LoadExternalDataProcessorOrReportFromFiles', os.path.join(d, name + '.xml'), epf], 'epf.log')
    print('EPF', rc, out[-800:])
    return epf

def run_epf(epf, user=None, timeout=600):
    a = [EXE, 'ENTERPRISE', f'/F{IB}', '/DisableStartupDialogs', '/DisableStartupMessages', '/Execute', epf]
    a[3:3] = [f'/N{user}'] if user else auth()
    return subprocess.run(a, timeout=timeout).returncode


def build_com_epf(name, server_body, extra=''):
    """Обработка с модулем объекта: Функция Выполнить() Экспорт — для запуска через COM"""
    import re as _re
    d = os.path.join(S, 'com_' + name)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(os.path.join(d, name, 'Ext'))
    x = f"""<?xml version="1.0" encoding="UTF-8"?>
<MetaDataObject xmlns="http://v8.1c.ru/8.3/MDClasses" xmlns:v8="http://v8.1c.ru/8.1/data/core" xmlns:xr="http://v8.1c.ru/8.3/xcf/readable" xmlns:xs="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" version="2.20">
	<ExternalDataProcessor uuid="{u()}">
		<InternalInfo>
			<xr:ContainedObject>
				<xr:ClassId>c3831ec8-d8d5-4f93-8a22-f9bfae07327f</xr:ClassId>
				<xr:ObjectId>{u()}</xr:ObjectId>
			</xr:ContainedObject>
			<xr:GeneratedType name="ExternalDataProcessorObject.{name}" category="Object">
				<xr:TypeId>{u()}</xr:TypeId>
				<xr:ValueId>{u()}</xr:ValueId>
			</xr:GeneratedType>
		</InternalInfo>
		<Properties>
			<Name>{name}</Name>
			<Synonym/>
			<Comment/>
			<DefaultForm/>
			<AuxiliaryForm/>
		</Properties>
		<ChildObjects/>
	</ExternalDataProcessor>
</MetaDataObject>"""
    with open(os.path.join(d, name + '.xml'), 'w', encoding='utf-8-sig', newline='\n') as f: f.write(x)
    ex = _re.sub(r'^&\S+\n', '', extra, flags=_re.M)
    mod = ex + '\n\nФункция Выполнить() Экспорт\n\tТ = Новый ТекстовыйДокумент;\n\tПопытка\n\t\tЗаполнение(Т);\n\tИсключение\n\t\tТ.ДобавитьСтроку("ОШИБКА: " + ПодробноеПредставлениеОшибки(ИнформацияОбОшибке()));\n\tКонецПопытки;\n\tВозврат Т.ПолучитьТекст();\nКонецФункции\n\nПроцедура Заполнение(Т)\n' + server_body + '\nКонецПроцедуры\n'
    with open(os.path.join(d, name, 'Ext', 'ObjectModule.bsl'), 'w', encoding='utf-8-sig', newline='\n') as f: f.write(mod)
    epf = os.path.join(d, name + '.epf')
    rc, out = run(['/LoadExternalDataProcessorOrReportFromFiles', os.path.join(d, name + '.xml'), epf], 'epf.log')
    print('EPF', rc, out[-600:])
    return epf

def run_com(epf, out_txt, user=None):
    user = USER if user is None else user
    pwd = f'Pwd="{PWD}";' if PWD else ''
    ps = os.path.join(S, 'run_com.ps1')
    with open(ps, 'w', encoding='utf-8-sig') as f:
        f.write(f"""$c = New-Object -ComObject V83.COMConnector
$b = $c.Connect('File="{IB}";Usr="{user}";{pwd}')
$p = $b.ВнешниеОбработки.Создать('{epf}', $false)
$r = $p.Выполнить()
[IO.File]::WriteAllText('{out_txt}', $r, [Text.Encoding]::UTF8)
""")
    return subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ps], capture_output=True, text=True, encoding='cp866', errors='replace')
