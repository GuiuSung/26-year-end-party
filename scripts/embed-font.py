#!/usr/bin/env python3
"""Pretendard Variable을 필요한 글자만 남겨 index.html 안에 base64로 임베딩한다.
사용: pip install fonttools brotli && python3 scripts/embed-font.py
글자 범위: 기본 라틴 + 문장부호 + KS X 1001 한글 2,350자 + index.html에서 쓰는 모든 글자.
Pretendard: SIL Open Font License 1.1 (fonts/ 의 원본과 함께 배포)"""
import base64, io, pathlib, re, sys
from fontTools import subset
from fontTools.ttLib import TTFont

root = pathlib.Path(__file__).resolve().parent.parent
html_path = root / "index.html"
src = root / "fonts" / "PretendardVariable.woff2"
html = html_path.read_text(encoding="utf-8")

chars = {chr(c) for c in range(0x20, 0x7F)}
for hi in range(0xB0, 0xC9):
    for lo in range(0xA1, 0xFF):
        try: chars.add(bytes([hi, lo]).decode("euc-kr"))
        except UnicodeDecodeError: pass
body = re.sub(r'(?m)^<style id="pretendard">.*?</style>', "", html, flags=re.S)
chars |= set(body)
chars |= set("『』「」·…—–‘’“”←→↓")

opts = subset.Options(); opts.flavor = "woff2"; opts.layout_features = ["*"]; opts.notdef_outline = True
font = TTFont(src)
sub = subset.Subsetter(opts); sub.populate(text="".join(sorted(chars))); sub.subset(font)
buf = io.BytesIO(); font.flavor = "woff2"; font.save(buf)
b64 = base64.b64encode(buf.getvalue()).decode()
css = ('@font-face{font-family:"Pretendard Variable";font-weight:45 920;font-style:normal;font-display:swap;'
       'src:url(data:font/woff2;base64,%s) format("woff2-variations")}' % b64)
new = re.sub(r'(?m)^<style id="pretendard">.*?</style>', lambda m: '<style id="pretendard">' + css + '</style>', html, flags=re.S)
html_path.write_text(new, encoding="utf-8")
print("embedded %d glyph chars, %.0f KB font, index.html %.0f KB" % (len(chars), len(buf.getvalue())/1024, len(new.encode())/1024))
