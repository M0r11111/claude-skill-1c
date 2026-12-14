"""Генератор схем компоновки данных и объектов-отчётов."""
from lib1c import *

NS = ('xmlns="http://v8.1c.ru/8.1/data-composition-system/schema" xmlns:dcscom="http://v8.1c.ru/8.1/data-composition-system/common" '
      'xmlns:dcscor="http://v8.1c.ru/8.1/data-composition-system/core" xmlns:dcsset="http://v8.1c.ru/8.1/data-composition-system/settings" '
      'xmlns:v8="http://v8.1c.ru/8.1/data/core" xmlns:v8ui="http://v8.1c.ru/8.1/data/ui" xmlns:xs="http://www.w3.org/2001/XMLSchema" '
      'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"')
SETNS = ('xmlns:style="http://v8.1c.ru/8.1/data/ui/style" xmlns:sys="http://v8.1c.ru/8.1/data/ui/fonts/system" '
         'xmlns:web="http://v8.1c.ru/8.1/data/ui/colors/web" xmlns:win="http://v8.1c.ru/8.1/data/ui/colors/windows"')

def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def ls(t):
    return f'<v8:item><v8:lang>ru</v8:lang><v8:content>{esc(t)}</v8:content></v8:item>'

def _field(path, title=None, field=None):
    x = f'\t\t<field xsi:type="DataSetFieldField">\n\t\t\t<dataPath>{path}</dataPath>\n\t\t\t<field>{field or path}</field>\n'
    if title:
        x += f'\t\t\t<title xsi:type="v8:LocalStringType">{ls(title)}</title>\n'
    return x + '\t\t</field>\n'

def _group(fields, inner='', detail=False):
    gi = ''
    if not detail:
        gi = '<dcsset:groupItems>' + ''.join(
            f'<dcsset:item xsi:type="dcsset:GroupItemField"><dcsset:field>{f}</dcsset:field><dcsset:groupType>Items</dcsset:groupType>'
            '<dcsset:periodAdditionType>None</dcsset:periodAdditionType>'
            '<dcsset:periodAdditionBegin xsi:type="xs:dateTime">0001-01-01T00:00:00</dcsset:periodAdditionBegin>'
            '<dcsset:periodAdditionEnd xsi:type="xs:dateTime">0001-01-01T00:00:00</dcsset:periodAdditionEnd></dcsset:item>'
            for f in fields) + '</dcsset:groupItems>'
    return ('<dcsset:item xsi:type="dcsset:StructureItemGroup">' + gi +
            '<dcsset:order><dcsset:item xsi:type="dcsset:OrderItemAuto"/></dcsset:order>'
            '<dcsset:selection><dcsset:item xsi:type="dcsset:SelectedItemAuto"/></dcsset:selection>' + inner + '</dcsset:item>')

def structure(groups, detail_last=False):
    """groups — список полей группировок по уровням (каждое — имя или список)."""
    inner = _group([], detail=True) if detail_last else ''
    for g in reversed(groups):
        inner = _group(g if isinstance(g, list) else [g], inner)
    return inner

def skd(query, fields, resources, filters, groups, selection, period_param='Период', period_title='Период',
        appearance='', order='', output_extra='', calc='', extra_params='', extra_dataparams='', antique=True,
        detail_last=False, structure_xml=None):
    """fields: [(path, title, field)], resources: [(path, expression)], filters: [field]"""
    x = f'<?xml version="1.0" encoding="UTF-8"?>\n<DataCompositionSchema {NS}>\n'
    x += '\t<dataSource>\n\t\t<name>ИсточникДанных1</name>\n\t\t<dataSourceType>Local</dataSourceType>\n\t</dataSource>\n'
    x += '\t<dataSet xsi:type="DataSetQuery">\n\t\t<name>НаборДанных1</name>\n'
    for f in fields:
        x += _field(*f)
    x += f'\t\t<dataSource>ИсточникДанных1</dataSource>\n\t\t<query>{esc(query)}</query>\n\t</dataSet>\n'
    x += calc
    for p, e in resources:
        x += f'\t<totalField>\n\t\t<dataPath>{p}</dataPath>\n\t\t<expression>{esc(e)}</expression>\n\t</totalField>\n'
    for nm, tl, ex in (('НачалоПериода', 'Начало периода', 'ДатаНачала'), ('КонецПериода', 'Конец периода', 'ДатаОкончания')):
        x += (f'\t<parameter>\n\t\t<name>{nm}</name>\n\t\t<title xsi:type="v8:LocalStringType">{ls(tl)}</title>\n'
              '\t\t<valueType><v8:Type>xs:dateTime</v8:Type><v8:DateQualifiers><v8:DateFractions>DateTime</v8:DateFractions></v8:DateQualifiers></valueType>\n'
              '\t\t<value xsi:type="xs:dateTime">0001-01-01T00:00:00</value>\n\t\t<useRestriction>true</useRestriction>\n'
              f'\t\t<expression>&amp;{period_param}.{ex}</expression>\n\t</parameter>\n')
    x += (f'\t<parameter>\n\t\t<name>{period_param}</name>\n\t\t<title xsi:type="v8:LocalStringType">{ls(period_title)}</title>\n'
          '\t\t<valueType><v8:Type>v8:StandardPeriod</v8:Type></valueType>\n'
          '\t\t<value xsi:type="v8:StandardPeriod"><v8:variant xsi:type="v8:StandardPeriodVariant">Custom</v8:variant>'
          '<v8:startDate>0001-01-01T00:00:00</v8:startDate><v8:endDate>0001-01-01T00:00:00</v8:endDate></value>\n'
          '\t\t<useRestriction>false</useRestriction>\n\t</parameter>\n')
    x += extra_params
    x += f'\t<settingsVariant>\n\t\t<dcsset:name>Основной</dcsset:name>\n\t\t<dcsset:presentation xsi:type="xs:string">Основной</dcsset:presentation>\n'
    x += f'\t\t<dcsset:settings {SETNS}>\n'
    x += '<dcsset:selection>' + ''.join(
        f'<dcsset:item xsi:type="dcsset:SelectedItemField"><dcsset:field>{s}</dcsset:field></dcsset:item>' if isinstance(s, str) else s
        for s in selection) + '</dcsset:selection>\n'
    if filters:
        x += '<dcsset:filter>' + ''.join(
            f'<dcsset:item xsi:type="dcsset:FilterItemComparison"><dcsset:use>false</dcsset:use>'
            f'<dcsset:left xsi:type="dcscor:Field">{f}</dcsset:left><dcsset:comparisonType>Equal</dcsset:comparisonType>'
            f'<dcsset:userSettingID>{u()}</dcsset:userSettingID></dcsset:item>' for f in filters) + '</dcsset:filter>\n'
    x += ('<dcsset:dataParameters><dcscor:item xsi:type="dcsset:SettingsParameterValue">'
          f'<dcscor:parameter>{period_param}</dcscor:parameter><dcscor:value xsi:type="v8:StandardPeriod">'
          '<v8:variant xsi:type="v8:StandardPeriodVariant">ThisMonth</v8:variant></dcscor:value>'
          f'<dcsset:userSettingID>{u()}</dcsset:userSettingID></dcscor:item>{extra_dataparams}</dcsset:dataParameters>\n')
    x += order + appearance
    x += '<dcsset:outputParameters>'
    if antique:
        x += ('<dcscor:item xsi:type="dcsset:SettingsParameterValue"><dcscor:parameter>МакетОформления</dcscor:parameter>'
              '<dcscor:value xsi:type="xs:string">Античный</dcscor:value></dcscor:item>')
    x += ('<dcscor:item xsi:type="dcsset:SettingsParameterValue"><dcscor:parameter>ВыводитьЗаголовок</dcscor:parameter>'
          '<dcscor:value xsi:type="dcsset:DataCompositionTextOutputType">DontOutput</dcscor:value></dcscor:item>')
    x += output_extra + '</dcsset:outputParameters>\n'
    x += (structure_xml if structure_xml is not None else structure(groups, detail_last)) + '\n'
    x += '\t\t</dcsset:settings>\n\t</settingsVariant>\n</DataCompositionSchema>\n'
    return x

def red_negative(fields):
    return ''.join(
        '<dcsset:item><dcsset:selection><dcsset:item><dcsset:field>' + f + '</dcsset:field></dcsset:item></dcsset:selection>'
        '<dcsset:filter><dcsset:item xsi:type="dcsset:FilterItemComparison"><dcsset:left xsi:type="dcscor:Field">' + f +
        '</dcsset:left><dcsset:comparisonType>Less</dcsset:comparisonType><dcsset:right xsi:type="xs:decimal">0</dcsset:right></dcsset:item></dcsset:filter>'
        '<dcsset:appearance><dcscor:item xsi:type="dcsset:SettingsParameterValue"><dcscor:parameter>ЦветТекста</dcscor:parameter>'
        '<dcscor:value xsi:type="v8ui:Color">web:Red</dcscor:value></dcscor:item></dcsset:appearance><dcsset:useInFieldsHeader>DontUse</dcsset:useInFieldsHeader><dcsset:useInHeader>DontUse</dcsset:useInHeader><dcsset:useInParameters>DontUse</dcsset:useInParameters><dcsset:useInFilter>DontUse</dcsset:useInFilter></dcsset:item>'
        for f in fields)

def report(name, synonym, schema_xml, subsystems=()):
    wr(f'Reports/{name}.xml', HDR + f'''	<Report uuid="{u()}">
		<InternalInfo>
			<xr:GeneratedType name="ReportObject.{name}" category="Object">
				<xr:TypeId>{u()}</xr:TypeId>
				<xr:ValueId>{u()}</xr:ValueId>
			</xr:GeneratedType>
			<xr:GeneratedType name="ReportManager.{name}" category="Manager">
				<xr:TypeId>{u()}</xr:TypeId>
				<xr:ValueId>{u()}</xr:ValueId>
			</xr:GeneratedType>
		</InternalInfo>
		<Properties>
			<Name>{name}</Name>
			{syn(synonym)}
			<Comment/>
			<UseStandardCommands>true</UseStandardCommands>
			<DefaultForm/>
			<AuxiliaryForm/>
			<MainDataCompositionSchema>Report.{name}.Template.ОсновнаяСхемаКомпоновкиДанных</MainDataCompositionSchema>
			<DefaultSettingsForm/>
			<AuxiliarySettingsForm/>
			<DefaultVariantForm/>
			<VariantsStorage/>
			<SettingsStorage/>
			<IncludeHelpInContents>false</IncludeHelpInContents>
			<ExtendedPresentation/>
			<Explanation/>
		</Properties>
		<ChildObjects>
			<Template>ОсновнаяСхемаКомпоновкиДанных</Template>
		</ChildObjects>
	</Report>
''' + FTR)
    wr(f'Reports/{name}/Templates/ОсновнаяСхемаКомпоновкиДанных.xml', HDR + f'''	<Template uuid="{u()}">
		<Properties>
			<Name>ОсновнаяСхемаКомпоновкиДанных</Name>
			{syn('Основная схема компоновки данных')}
			<Comment/>
			<TemplateType>DataCompositionSchema</TemplateType>
		</Properties>
	</Template>
''' + FTR)
    wr(f'Reports/{name}/Templates/ОсновнаяСхемаКомпоновкиДанных/Ext/Template.xml', schema_xml)
    add_child('Report', name)
