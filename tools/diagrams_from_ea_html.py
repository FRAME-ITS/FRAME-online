"""Make the diagram images for the model pages from an Enterprise Architect Standard HTML Report.

In EA: select the "Frame Repository" package, Publish > HTML > Standard HTML Report, image format PNG,
image quality "High Resolution", output to an empty folder. EA names the images EA<n>.png; this script finds,
on each diagram page of the report, the diagram's ID (GUID) and writes the image as <GUID>.png, which is the
name tools/model_pages.py looks for. With Pillow installed the images are reduced to 256 colours
(about half the size, no visible loss for EA diagrams).

usage: python tools/diagrams_from_ea_html.py HTML_REPORT_DIR OUT.zip [--model FRAME.qea]
       (--model: check that every diagram under "Frame Repository" got an image)
"""
import argparse, glob, io, os, re, sqlite3, zipfile

IMG = re.compile(r'<img src="(EA\d+\.png)" usemap')
GUID = re.compile(r'ObjectDetailsValue">(\{[0-9A-Fa-f-]{36}\})<')


def find_images(report):
    found = {}
    for page in glob.glob(os.path.join(report, 'EARoot', '**', '*.htm'), recursive=True):
        s = open(page, encoding='utf-8', errors='ignore').read()
        imgs, ids = IMG.findall(s), GUID.findall(s)
        if len(imgs) == 1 and ids:
            src = os.path.join(os.path.dirname(page), imgs[0])
            if os.path.exists(src):
                found[ids[0].strip('{}')] = src
    return found


def png_bytes(path):
    try:
        from PIL import Image
    except ImportError:
        return open(path, 'rb').read()
    im = Image.open(path).convert('RGB').quantize(colors=256, method=Image.Quantize.MEDIANCUT,
                                                  dither=Image.Dither.NONE)
    b = io.BytesIO()
    im.save(b, 'PNG', optimize=True)
    return b.getvalue()


def repository_diagrams(model):
    c = sqlite3.connect(model)
    parent = dict(c.execute('select Package_ID, Parent_ID from t_package'))
    roots = {r[0] for r in c.execute("select Package_ID from t_package where Name = 'Frame Repository'")}

    def under(p):
        while p in parent:
            if p in roots:
                return True
            p = parent[p]
        return False
    return {g.strip('{}'): n for g, n, p in c.execute('select ea_guid, Name, Package_ID from t_diagram') if under(p)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('report')
    ap.add_argument('zip')
    ap.add_argument('--model')
    a = ap.parse_args()
    found = find_images(a.report)
    if a.model:
        guids = {g.lower() for g in found}
        missing = [n for g, n in repository_diagrams(a.model).items() if g.lower() not in guids]
        print(f'{len(missing)} diagrams without image' + (': ' + ', '.join(sorted(missing)) if missing else ''))
    with zipfile.ZipFile(a.zip, 'w', zipfile.ZIP_STORED) as z:
        for g, src in sorted(found.items()):
            z.writestr(g + '.png', png_bytes(src))
    print(f'{len(found)} diagram images -> {a.zip} ({os.path.getsize(a.zip) // 1000000} MB)')


if __name__ == '__main__':
    main()
