#!/usr/bin/env python3
"""更新前的安全檢查，只用標準函式庫。用法：check.py 新檔 [舊檔]
結構壞掉、資料缺漏、出現不該有的程式碼，或和舊檔差太多，就以 1 結束。"""
import json, re, shutil, subprocess, sys, tempfile, os

for s in (sys.stdout, sys.stderr):
    s.reconfigure(encoding='utf-8')
new = open(sys.argv[1], encoding='utf-8').read()
old = open(sys.argv[2], encoding='utf-8').read() if len(sys.argv) > 2 else None
bad = []


def need(ok, msg):
    if not ok:
        bad.append(msg)


def block(t, start, end):
    i = t.find(start)
    j = t.find(end, i)
    return t[i:j] if i >= 0 and j > i else ''


def cards(t):
    b = block(t, 'const C=[', 'const WEB=')
    return {m[1]: bool(m[2]) for m in re.finditer(r"\{id:'(\w+)',(mini:1)?", b)}


def table(t, name):
    m = re.search(r'^const ' + name + r'=(\{.*?\});?$', t, re.M)
    try:
        return json.loads(m[1]) if m else None
    except ValueError:
        return None


need(new.startswith('<!DOCTYPE html>') and new.rstrip().endswith('</html>'), 'HTML 開頭或結尾不完整')
for v in ('changes', 'review', 'scenarios', 'ranking', 'guide'):
    need(f'id="p-{v}"' in new and f'href="#{v}"' in new, f'缺少分頁 {v}')
need('\ufffd' not in new, '有亂碼字元')
need(re.search(r'資料截至 20\d\d/\d{1,2}/\d{1,2}', new), '頁首缺少資料日期')

c = cards(new)
need(len(c) >= 30, f'卡片只有 {len(c)} 張')
need(len(c) == len(re.findall(r"\{id:'\w+'", block(new, 'const C=[', 'const WEB='))), '卡片 id 重複')
for name in ('WEB', 'AP', 'PY'):
    d = table(new, name)
    need(d is not None, f'{name} 不是有效的 JSON')
    miss = [k for k, mini in c.items() if not mini and k not in (d or {})]
    need(not miss, f'{name} 缺少卡片：{miss}')
sc = block(new, 'const SC=[', 'const GP=')
sids = re.findall(r"^(?:const SC=\[)?\{id:'(\w+)',n:", sc, re.M)
need(len(sids) >= 30, f'情境只有 {len(sids)} 個')
gp = re.search(r'^const GP=(.*)$', new, re.M)
grouped = re.findall(r"'([a-z]\w*)'", gp[1]) if gp else []
need(sorted(grouped) == sorted(sids), f'情境與分組不一致：{set(grouped) ^ set(sids)}')
for m in re.finditer(r",r:\{(.*?)\},tip:", sc):
    for k in re.findall(r"(?:^|,)([a-z]\w*):", re.sub(r'\[[^\[\]]*(?:\[[^\[\]]*\][^\[\]]*)*\]', '0', m[1])):
        need(k in c, f'情境用到不存在的卡片 {k}')

# 頁面是純靜態的：不該連外、不該載入外部程式
for pat, msg in ((r'<script[^>]+src', '外部程式'), (r'<iframe|<object|<embed|<form', '內嵌框架或表單'),
                 (r'\bfetch\s*\(|XMLHttpRequest|WebSocket|sendBeacon|\bimport\s*\(', '連外程式'),
                 (r'\beval\s*\(|new Function|document\.cookie|atob\s*\(', '可疑程式'),
                 (r'http-equiv="?refresh|location\.(?:href|replace|assign)|(?:javascript|data):', '轉址或特殊連結'),
                 (r'192\.168\.|\b100\.\d+\.\d+\.\d+|@gmail', '個人環境資訊')):
    need(not re.search(pat, new, re.I), f'出現{msg}')
need(not re.search(r'["\']http://', new), '有非 https 連結')

if old:
    need(0.7 < len(new) / len(old) < 1.5, f'檔案大小變化過大：{len(old)} → {len(new)}')
    gone = set(cards(old)) - set(c)
    need(len(gone) <= 3, f'一次移除太多卡片：{gone}')
    # 程式邏輯不該在每週查核時改動
    f = lambda t: t[t.find('const sid='):t.find('/* 把內文裡的卡名')] + t[t.find('const V=['):]
    need(f(old) == f(new), '計算或介面程式被改動；每週查核只能改資料與文字')

node = shutil.which('node')
if node:
    js = '\n'.join(re.findall(r'<script>(.*?)</script>', new, re.S))
    p = os.path.join(tempfile.mkdtemp(), 'x.js')
    open(p, 'w', encoding='utf-8').write(js)
    r = subprocess.run([node, '--check', p], capture_output=True, text=True, encoding='utf-8')
    need(r.returncode == 0, 'JavaScript 語法錯誤：' + r.stderr[:500])

print('\n'.join('✗ ' + b for b in bad) or f'通過：{len(c)} 張卡、{len(sids)} 個情境' + ('' if node else '（沒有 node，未檢查語法）'))
sys.exit(bool(bad))
