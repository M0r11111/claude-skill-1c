"""Помощник для работы с конфигурацией 1С через XML-выгрузку и пакетный Конфигуратор.

Настройки — переменными окружения (или поменяйте значения ниже):
  ONEC_IB    — каталог файловой информационной базы (обязательно)
  ONEC_WORK  — рабочая папка для логов и сборок (по умолчанию ./1c_work)
  ONEC_CFG   — папка XML-выгрузки конфигурации (по умолчанию <ONEC_WORK>/cfg)
  ONEC_EXE   — путь к 1cv8.exe (по умолчанию — самая новая версия в Program Files\1cv8)
  ONEC_USER  — пользователь ИБ (по умолчанию «Администратор»; пустая строка — без /N)
  ONEC_PWD   — пароль (необязательно; не храните пароли в коде)
"""
import os, re, uuid, subprocess, sys, glob

def _find_exe():
    c = []
    for root in (r"C:\Program Files\1cv8", r"C:\Program Files (x86)\1cv8"):
        c += glob.glob(os.path.join(root, "8.*", "bin", "1cv8.exe"))
    def ver(p):
        return [int(x) for x in re.findall(r"\d+", os.path.basename(os.path.dirname(os.path.dirname(p))))]
    return max(c, key=ver) if c else "1cv8.exe"

S = os.path.abspath(os.environ.get("ONEC_WORK", "1c_work"))
W = os.environ.get("ONEC_CFG", os.path.join(S, "cfg"))
EXE = os.environ.get("ONEC_EXE") or _find_exe()
IB = os.environ.get("ONEC_IB", "")
USER = os.environ.get("ONEC_USER", "Администратор")
PWD = os.environ.get("ONEC_PWD", "")
os.makedirs(S, exist_ok=True)

def auth():
    a = []
    if USER: a.append(f"/N{USER}")
    if PWD: a.append(f"/P{PWD}")
    return a

HDR = ('<?xml version="1.0" encoding="UTF-8"?>\n<MetaDataObject xmlns="http://v8.1c.ru/8.3/MDClasses" '
       'xmlns:app="http://v8.1c.ru/8.2/managed-application/core" xmlns:cfg="http://v8.1c.ru/8.1/data/enterprise/current-config" '
       'xmlns:cmi="http://v8.1c.ru/8.2/managed-application/cmi" xmlns:ent="http://v8.1c.ru/8.1/data/enterprise" '
       'xmlns:lf="http://v8.1c.ru/8.2/managed-application/logform" xmlns:style="http://v8.1c.ru/8.1/data/ui/style" '
       'xmlns:sys="http://v8.1c.ru/8.1/data/ui/fonts/system" xmlns:v8="http://v8.1c.ru/8.1/data/core" '
       'xmlns:v8ui="http://v8.1c.ru/8.1/data/ui" xmlns:web="http://v8.1c.ru/8.1/data/ui/colors/web" '
       'xmlns:win="http://v8.1c.ru/8.1/data/ui/colors/windows" xmlns:xen="http://v8.1c.ru/8.3/xcf/enums" '
       'xmlns:xpr="http://v8.1c.ru/8.3/xcf/predef" xmlns:xr="http://v8.1c.ru/8.3/xcf/readable" '
       'xmlns:xs="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" version="2.20">\n')
FTR = '</MetaDataObject>\n'

changed = []

def u():
    return str(uuid.uuid4())

def syn(text):
    if not text:
        return '<Synonym/>'
    return f'<Synonym><v8:item><v8:lang>ru</v8:lang><v8:content>{text}</v8:content></v8:item></Synonym>'

def lstr(tag, text):
    if not text:
        return f'<{tag}/>'
    return f'<{tag}><v8:item><v8:lang>ru</v8:lang><v8:content>{text}</v8:content></v8:item></{tag}>'

def rd(rel):
    with open(os.path.join(W, rel), encoding='utf-8-sig') as f:
        return f.read()

def wr(rel, text, bom=True):
    p = os.path.join(W, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8-sig' if bom else 'utf-8', newline='\n') as f:
        f.write(text)
    if rel not in changed:
        changed.append(rel)

def code(path, section):
    """Текст секции из BSL-файла с заготовками вида  // ===== [K1] Описание"""
    t = open(path, encoding='utf-8-sig').read()
    m = re.search(r'// ===== \[' + re.escape(section) + r'\][^\n]*\n(.*?)(?=\n// ===== \[|\Z)', t, re.S)
    if not m:
        raise KeyError(section)
    return m.group(1).strip('\n') + '\n'

def add_child(kind, name):
    t = rd('Configuration.xml')
    tag = f'<{kind}>{name}</{kind}>'
    if tag in t:
        if 'Configuration.xml' not in changed: changed.append('Configuration.xml')
        return
    items = list(re.finditer(rf'\t\t\t<{kind}>[^<]*</{kind}>\n', t))
    if items:
        pos = items[-1].end()
        t = t[:pos] + f'\t\t\t{tag}\n' + t[pos:]
    else:
        pos = t.index('\t\t</ChildObjects>')
        t = t[:pos] + f'\t\t\t{tag}\n' + t[pos:]
    wr('Configuration.xml', t)

def run(args, log):
    lp = os.path.join(S, log)
    if os.path.exists(lp):
        os.remove(lp)
    if not IB:
        sys.exit('Задайте ONEC_IB — каталог информационной базы')
    a = [EXE, 'DESIGNER', f'/F{IB}'] + auth() + ['/DisableStartupDialogs', '/DisableStartupMessages'] + args + [f'/Out{lp}']
    r = subprocess.run(a)
    out = open(lp, encoding='utf-8-sig', errors='replace').read() if os.path.exists(lp) else ''
    return r.returncode, out

def load(update=True):
    lst = os.path.join(S, 'list.txt')
    with open(lst, 'w', encoding='utf-8-sig') as f:
        f.write('\n'.join(os.path.join(W, c) for c in changed))
    args = ['/LoadConfigFromFiles', W, '-listFile', lst, '-partial']
    if update:
        args.append('/UpdateDBCfg')
    rc, out = run(args, 'load.log')
    print('LOAD rc', rc)
    print(out[-3000:])
    return rc

def dump_to(dirname):
    d = os.path.join(S, dirname)
    rc, out = run(['/DumpConfigToFiles', d], 'dump.log')
    print('DUMP rc', rc, out[-500:])


