"""Thêm logo thương hiệu thật vào logos.json (dùng cho sơ đồ System Architecture).

Nguồn: gói npm @iconify-json/logos (giấy phép CC0). Hỏi người dùng trước khi tải gói,
rồi tải vào một thư mục tạm riêng:
    mkdir -p /tmp/iconpkg && cd /tmp/iconpkg && npm pack @iconify-json/logos && tar -xzf iconify-json-logos-*.tgz

Dùng:
    python3 -I add_logos.py /tmp/iconpkg/package/icons.json logos.json nestjs postgresql redis ...
Liệt kê tên có sẵn:
    python3 -I add_logos.py /tmp/iconpkg/package/icons.json --search gemini
"""
import json
import re
import sys


def main():
    src = json.load(open(sys.argv[1], encoding='utf-8'))
    icons = src['icons']
    if sys.argv[2] == '--search':
        q = sys.argv[3].lower()
        print('\n'.join(k for k in icons if q in k))
        return
    out_path, names = sys.argv[2], sys.argv[3:]
    try:
        out = json.load(open(out_path, encoding='utf-8'))
    except FileNotFoundError:
        out = {}
    W, H = src.get('width', 256), src.get('height', 256)
    for n in names:
        if n not in icons:
            print(f'không có: {n} (thử --search)')
            continue
        i = icons[n]
        body = i['body']
        # Đổi id nội bộ (gradient, clipPath) thành id riêng để nhiều logo trong một SVG không đè nhau.
        for x in set(re.findall(r'id="([^"]+)"', body)):
            body = (body.replace(f'id="{x}"', f'id="lg-{n}-{x}"')
                        .replace(f'url(#{x})', f'url(#lg-{n}-{x})')
                        .replace(f'href="#{x}"', f'href="#lg-{n}-{x}"'))
        out[n] = {'body': body, 'w': i.get('width', W), 'h': i.get('height', H)}
        print('đã thêm', n)
    json.dump(out, open(out_path, 'w', encoding='utf-8'))


if __name__ == '__main__':
    main()
