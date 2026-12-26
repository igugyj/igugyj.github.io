import html, json, os, shutil

DELAY = 3  # seconds before auto-redirect
ASSET_DIR = './assets'          # 资源目录（整目录遍历复制）
ASSET_NAME = 'loading.gif'      # 模板中引用的资源文件名
TEMPLATE_SRC = './template.html'

config = json.load(open('./redirects.json', encoding='utf-8'))
out_dir = './dist'

if not os.path.isfile(TEMPLATE_SRC):
    raise SystemExit(f'Missing build input: {TEMPLATE_SRC}')
if not os.path.isdir(ASSET_DIR):
    raise SystemExit(f'Missing assets directory: {ASSET_DIR}')
template = open(TEMPLATE_SRC, encoding='utf-8').read()

if os.path.exists(out_dir):
    shutil.rmtree(out_dir)
os.makedirs(out_dir, exist_ok=True)

# 遍历 assets/ 下所有文件，保持相对路径复制到 dist 根
asset_count = 0
for root, dirs, files in os.walk(ASSET_DIR):
    rel = os.path.relpath(root, ASSET_DIR)
    dest_dir = out_dir if rel == '.' else os.path.join(out_dir, rel)
    os.makedirs(dest_dir, exist_ok=True)
    for name in files:
        src = os.path.join(root, name)
        shutil.copy(src, os.path.join(dest_dir, name))
        asset_count += 1

print(f'Copied {asset_count} asset(s) from {ASSET_DIR} -> {out_dir}')

for route, target in config.items():
    clean = route.strip('/')
    target_dir = os.path.join(out_dir, clean)
    os.makedirs(target_dir, exist_ok=True)
    asset_url = ('../' * (clean.count('/') + 1) + ASSET_NAME) if clean else ASSET_NAME
    page = (template
            .replace('{{delay}}', str(DELAY))
            .replace('{{delay_ms}}', str(DELAY * 1000))
            .replace('{{asset}}', asset_url)
            .replace('{{target_html}}', html.escape(target, quote=True))
            .replace('{{target_js}}', json.dumps(target)))
    with open(os.path.join(target_dir, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(page)
    print(f'Generated {target_dir}/index.html -> {target}')

print('All redirects generated successfully.')