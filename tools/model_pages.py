"""Generate Markdown pages of the FRAME model for FRAME Online, directly from the Enterprise Architect model file.

The .qea file of a FRAME release is an SQLite database, so no Enterprise Architect is needed. Every element gets
a page with a stable address based on its FRAME number or name, e.g. functions/f3/1/1/14/ for F3.1.1.14 (the
folders follow the hierarchy, user needs likewise: user-needs/7/1/2/1/); the pages are found
by the website search and link to each other. Diagrams need Enterprise Architect: export them once per release
as PNG into <out>/diagrams/<diagram GUID>.png and the pages show them
(tools/diagrams_from_ea_html.py makes these files from an EA Standard HTML Report).

usage: python tools/model_pages.py MODEL.qea OUT_DIR --version 5.3 [--areas F3 F6] [--nav mkdocs.yml]
       (without --areas all Functional Areas are generated)
"""
import argparse, collections, html, os, re, shutil, sqlite3

STEREO = {'FRAME_Low_Level_Function': 'Low-Level Function', 'FRAME_High_Level_Function': 'High-Level Function',
          'FRAME_Low_Level_Data_Flow': 'Data Flow', 'FRAME_High_Level_Data_Flow': 'High-Level Data Flow',
          'FRAME_Terminator': 'Terminator', 'FRAME_Actor': 'Terminator (Actor)', 'FRAME_Datastore': 'Data Store',
          'FRAME_User_Need': 'User Need', 'FRAME_Functional_Area': 'Functional Area',
          'FRAME_User_Need_Topic': 'User Need topic', 'FRAME_User_Need_Group': 'User Need group'}

def clean(note):
    """EA notes: HTML entities, a few tags, CRLF -> Markdown text."""
    if not note:
        return ''
    t = html.unescape(note).replace('\r\n', '\n').replace('\r', '\n')
    t = re.sub(r'<br\s*/?>', '\n', t, flags=re.I)
    t = re.sub(r'</?(b|strong)>', '**', t, flags=re.I)
    t = re.sub(r'</?(i|em)>', '*', t, flags=re.I)
    t = re.sub(r'<[^>]+>', '', t)
    t = re.sub(r'[ \t]+\n', '\n', t)
    t = re.sub(r'\n{3,}', '\n\n', t).strip()
    # numbered points "(1) ..." on their own line, so that Markdown keeps them apart
    t = re.sub(r'\n(\(\d+\))', r'\n\n\1', t)
    return t.replace('|', '\\|')

def first_sentence(t, n=140):
    t = re.sub(r'\s+', ' ', t.replace('**', '')).strip()
    m = re.match(r'(.+?(?<!e\.g)(?<!i\.e)(?<!etc)[.;])(\s|$)', t)
    s = m.group(1) if m else t
    return s if len(s) <= n else s[:n - 1].rstrip() + '…'

def slug(s):
    s = s.strip().lower().replace('&', 'and')
    s = re.sub(r'[^a-z0-9._-]+', '-', s).replace('.', '-')
    return re.sub(r'-{2,}', '-', s).strip('-') or 'x'

class Model:
    def __init__(self, path):
        self.c = sqlite3.connect(path)
        self.c.row_factory = sqlite3.Row
        q = self.q
        # FRAME Repository subtree only (not the reference architectures or the meta-model)
        root = q("select Package_ID from t_package where Name='Frame Repository'")[0]['Package_ID']
        kids = collections.defaultdict(list)
        for r in q('select Package_ID, Parent_ID from t_package'):
            kids[r['Parent_ID']].append(r['Package_ID'])
        pk, stack = set(), [root]
        while stack:
            p = stack.pop(); pk.add(p); stack += kids[p]
        self.obj = {r['Object_ID']: r for r in q('select Object_ID, Name, Alias, Stereotype, Note, ea_guid, Package_ID from t_object')
                    if r['Package_ID'] in pk and r['Stereotype'] in STEREO}
        self.out = collections.defaultdict(list)   # Start_Object_ID -> [(stereotype, End_Object_ID)]
        self.inn = collections.defaultdict(list)   # End_Object_ID -> [(stereotype, Start_Object_ID)]
        for r in q('select Stereotype, Start_Object_ID s, End_Object_ID e from t_connector'):
            if r['s'] in self.obj and r['e'] in self.obj:
                self.out[r['s']].append((r['Stereotype'], r['e'])); self.inn[r['e']].append((r['Stereotype'], r['s']))
        self.diagrams = collections.defaultdict(list)   # object -> diagrams that show it
        dg = {r['Diagram_ID']: r for r in q('select Diagram_ID, Name, ea_guid from t_diagram')}
        self.dg = dg
        self.on_diagram = collections.defaultdict(list)   # Diagram_ID -> objects drawn on it
        for r in q('select Diagram_ID, Object_ID from t_diagramobjects'):
            if r['Object_ID'] in self.obj and r['Diagram_ID'] in dg:
                self.diagrams[r['Object_ID']].append(dg[r['Diagram_ID']])
                self.on_diagram[r['Diagram_ID']].append(r['Object_ID'])
        self.child_diagram = {r['Object_ID']: dg.get(int(r['PDATA1'])) for r in q("select Object_ID, PDATA1 from t_object where NType=8 and PDATA1 glob '[0-9]*'")
                              if r['Object_ID'] in self.obj}
    def q(self, s, *a):
        return self.c.execute(s, a).fetchall()
    def st(self, i):
        return self.obj[i]['Stereotype']
    def rel(self, i, stereo, direction):
        lst = self.out[i] if direction == 'out' else self.inn[i]
        return [o for s, o in lst if s == stereo]

class Site:
    def __init__(self, m, out, version, areas):
        self.m, self.out, self.version = m, out, version
        self.path = {}           # object id -> relative path of its page (without .md)
        self.used = set()
        self.selected = set()
        self.areas = areas
    def numkey(self, name):
        n = self.fnum(name) or ''
        return ([int(x) for x in re.findall(r'\d+', n)], name)
    def un_num(self, i):
        m = re.match(r'(\d+(?:\.\d+)*)', self.m.obj[i]['Name'].strip())
        return tuple(m.group(1).split('.')) if m else None
    def un_tree(self):
        """User Need groups and topics by number: prefix tuple -> (title, object id or None). The number is the
        hierarchy (group 7 > 7.1 > topic 7.1.2 > need 7.1.2.1); a missing level (no group/topic element) is kept
        with the number only, so that every shortened address is a page."""
        m = self.m
        named = {}
        for i in m.obj:
            if m.st(i) in ('FRAME_User_Need_Group', 'FRAME_User_Need_Topic') and self.un_num(i):
                named[self.un_num(i)] = (re.sub(r'\s+', ' ', m.obj[i]['Name']).strip(), i)
        nodes = {}
        for u in self.uns:
            n = self.un_num(u)
            for k in range(1, len(n)):
                nodes[n[:k]] = named.get(n[:k], ('.'.join(n[:k]), None))
        return nodes
    def node_page(self, n):
        return 'user-needs/' + '/'.join(n) + '/index'
    def node_link(self, n, frm):
        rel = os.path.relpath(self.node_page(n) + '.md', os.path.dirname(frm)).replace(os.sep, '/')
        return f'[{self.un_nodes[n][0]}]({rel})'
    def un_children(self, n):
        """(sub-nodes, user needs) directly below node n."""
        sub = sorted([k for k in self.un_nodes if len(k) == len(n) + 1 and k[:len(n)] == n], key=lambda k: [int(x) for x in k])
        uns = sorted([u for u in self.uns if self.un_num(u)[:-1] == n], key=lambda u: [int(x) for x in self.un_num(u)])
        return sub, uns
    @staticmethod
    def table(head, rows):
        """Markdown table in a <div> that the CSS (frame.css, .frame-model) lays out over the full width."""
        cls = f'c{len(head)}' + (' un' if head[0] == 'User Need' else '') + (' count' if head[-1] == 'User Needs' else '')
        return ([f'<div class="frame-model {cls}" markdown>', '', '| ' + ' | '.join(head) + ' |',
                 '|' + '---|' * len(head)] + ['| ' + ' | '.join(r) + ' |' for r in rows] + ['', '</div>', ''])
    def num(self, i):
        o = self.m.obj[i]
        if self.m.st(i) == 'FRAME_Functional_Area':
            return re.search(r'F\d+', o['Name']).group(0)
        return self.fnum(o['Name']) or ''
    def fnum(self, name):
        m = re.match(r'(F\d+(?:\.\d+)*)\b', name)
        return m.group(1) if m else None
    def page_of(self, i):
        if i in self.path:
            return self.path[i]
        o, st = self.m.obj[i], self.m.st(i)
        if st in ('FRAME_Low_Level_Function', 'FRAME_High_Level_Function', 'FRAME_Functional_Area'):
            n = self.num(i)
            if re.fullmatch(r'F\d+(\.\d+)*', n or ''):   # F3.1.1.14 -> functions/f3/1/1/14
                parts = n[1:].split('.')
                p = 'functions/f' + '/'.join(parts)
            else:
                p = 'functions/' + slug(o['Name'])
            if self.children(i):   # index page of its section in the left menu (same address functions/f3-1/)
                p += '/index'
        elif st in ('FRAME_Low_Level_Data_Flow', 'FRAME_High_Level_Data_Flow'):
            p = 'data-flows/' + slug(o['Name'])
        elif st == 'FRAME_Terminator' and i in self.terms:
            p = 'terminators/' + '/'.join(slug(x) for x in o['Alias'].strip().split('.'))   # esp.b -> terminators/esp/b
            if self.term_children(i):
                p += '/index'
        elif st in ('FRAME_Terminator', 'FRAME_Actor'):
            p = 'terminators/' + slug(o['Alias'] or o['Name'])
        elif st == 'FRAME_Datastore':
            p = 'data-stores/' + slug(o['Name'])
        elif st == 'FRAME_User_Need' and self.un_num(i):
            p = 'user-needs/' + '/'.join(self.un_num(i))      # 7.1.2.1 -> user-needs/7/1/2/1
        else:
            p = 'user-needs/' + slug(o['Name'])
        base, n = p, 2
        while p in self.used:
            p, n = f'{base}-{n}', n + 1
        self.used.add(p); self.path[i] = p
        return p
    def link(self, i, frm):
        """Markdown link from page frm to the page of object i (pages are folders: x/y.md -> x/y/)."""
        o = self.m.obj[i]
        label = o['Name'].strip()
        if self.m.st(i) in ('FRAME_Terminator', 'FRAME_Actor') and o['Alias']:
            label += f' ({o["Alias"].strip()})'
        if self.m.st(i) in ('FRAME_Low_Level_Data_Flow', 'FRAME_High_Level_Data_Flow'):
            label = label.replace('_', '_<wbr>')   # long flow names wrap at the underscores
        if i not in self.selected:
            return label
        rel = os.path.relpath(self.page_of(i) + '.md', os.path.dirname(frm))
        return f'[{label}]({rel.replace(os.sep, "/")})'
    # ---------------------------------------------------------------- selection
    def select(self):
        m = self.m
        fa = [i for i in m.obj if m.st(i) == 'FRAME_Functional_Area' and re.search(r'F\d+', m.obj[i]['Name'])]
        if self.areas:
            fa = [i for i in fa if re.search(r'F\d+', m.obj[i]['Name']).group(0) in self.areas]
        funcs = set()
        for a in fa:   # HL/LL functions below the area (by number prefix)
            num = re.search(r'F\d+', m.obj[a]['Name']).group(0)
            funcs |= {i for i in m.obj if m.st(i) in ('FRAME_Low_Level_Function', 'FRAME_High_Level_Function')
                      and (self.fnum(m.obj[i]['Name']) or '').split('.')[0] == num}
        self.fa, self.funcs = sorted(fa, key=lambda i: m.obj[i]['Name']), funcs
        flows = set()
        for f in funcs:
            for s, o in m.out[f] + m.inn[f]:
                if s in ('IN', 'OUT') and m.st(o) == 'FRAME_Low_Level_Data_Flow':
                    flows.add(o)
        ends = set()
        for fl in flows:
            ends |= set(m.rel(fl, 'IN', 'in')) | set(m.rel(fl, 'OUT', 'out'))
        uns = {u for f in funcs for u in m.rel(f, 'served by', 'in') if m.st(u) == 'FRAME_User_Need'}
        self.flows = flows
        self.uns = {u for u in uns if self.un_num(u)}
        self.un_nodes = self.un_tree()
        nums = {re.search(r'F(\d+)', m.obj[a]['Name']).group(1) for a in fa}
        self.stores = {i for i in m.obj if m.st(i) == 'FRAME_Datastore'
                       and (re.match(r'D(\d+)\.', m.obj[i]['Name']) or [None, None])[1] in nums}
        ends |= self.stores
        # all terminators with a mnemonic (alias): their hierarchy is the mnemonic, e.g. esp > esp.b
        self.terms = {i for i in m.obj if m.st(i) == 'FRAME_Terminator' and (m.obj[i]['Alias'] or '').strip()}
        self.selected = set(fa) | funcs | flows | {e for e in ends if m.st(e) in ('FRAME_Terminator', 'FRAME_Actor', 'FRAME_Datastore')} | uns | self.terms
        for i in sorted(self.selected, key=lambda i: (m.st(i), m.obj[i]['Name'])):
            self.page_of(i)
    # ---------------------------------------------------------------- writing
    def write(self, rel, text):
        p = os.path.join(self.out, rel + '.md')
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w', encoding='utf-8') as f:
            f.write(text.rstrip() + '\n')
    def head(self, i, rel):
        o, st = self.m.obj[i], self.m.st(i)
        name = o['Name'].strip()
        lines = ['---', f'title: "{name}"', '---', '', f'# {name}', '',
                 f'<small>FRAME {self.version} · {STEREO[st]}' + (f' · mnemonic **{o["Alias"].strip()}**' if o['Alias'] and st in ('FRAME_Terminator', 'FRAME_Actor') else '') + '</small>', '']
        return lines
    def diagrams_block(self, i, rel):
        L = []
        d = self.m.child_diagram.get(i)
        ds = ([d] if d else []) + [x for x in self.m.diagrams[i] if not d or x['Diagram_ID'] != d['Diagram_ID']]
        if not ds:
            return L
        L += ['## Diagrams', '']
        for x in ds[:8]:
            img = os.path.join(self.out, 'diagrams', x['ea_guid'].strip('{}') + '.png')
            if os.path.exists(img):
                r = os.path.relpath(img, os.path.join(self.out, os.path.dirname(rel))).replace(os.sep, '/')
                L += [f'**{x["Name"]}**', '', f'[![{x["Name"]}]({r})]({r} "Open the full-size diagram")', '']
            else:
                L += [f'- {x["Name"]}']
        L.append('')
        return L
    def flows_table(self, i, rel, stereo, direction, title, other_label):
        m = self.m
        fl = [f for f in m.rel(i, stereo, direction) if m.st(f) == 'FRAME_Low_Level_Data_Flow']
        if not fl:
            return []
        rows = []
        for f in sorted(fl, key=lambda f: m.obj[f]['Name']):
            others = self.ends([x for x in (m.rel(f, 'IN', 'in') if direction == 'in' else m.rel(f, 'OUT', 'out')) if x != i])
            rows.append([self.link(f, rel), '<br>'.join(self.link(x, rel) for x in others) or '–', first_sentence(clean(m.obj[f]['Note']))])
        return [f'## {title} ({len(fl)})', ''] + self.table(['Data flow', other_label, 'Content'], rows)
    def parent(self, i):
        """The direct parent: of the functions i is a «component of» (a function can be linked to several levels,
        e.g. F3.1.1 to F3.1 and to F3), the one with the longest number that is a prefix of the number of i."""
        up = [x for x in self.m.rel(i, 'component of', 'out') if self.m.st(x) in ('FRAME_High_Level_Function', 'FRAME_Functional_Area')]
        n = self.num(i)
        pre = [x for x in up if n.startswith(self.num(x) + '.')]
        return max(pre, key=lambda x: len(self.num(x))) if pre else (up[0] if up else None)
    def children(self, i):
        kids = {x for x in self.m.rel(i, 'component of', 'in')
                if self.m.st(x) in ('FRAME_Low_Level_Function', 'FRAME_High_Level_Function') and x in self.selected
                and self.parent(x) == i}
        return sorted(kids, key=lambda k: self.numkey(self.m.obj[k]['Name']))
    def term_parent(self, i):
        a = self.m.obj[i]['Alias'].strip()
        if '.' not in a:
            return None
        up = a.rsplit('.', 1)[0]
        return next((x for x in self.terms if self.m.obj[x]['Alias'].strip() == up), None)
    def term_children(self, i):
        return sorted([x for x in self.terms if self.term_parent(x) == i], key=lambda x: self.m.obj[x]['Name'].strip().lower())
    def term_tops(self):
        return sorted([x for x in self.terms if self.term_parent(x) is None], key=lambda x: self.m.obj[x]['Name'].strip().lower())
    def diagram_named(self, name):
        """A diagram with this name that has an image (e.g. the terminator diagrams, the FRAME Context Diagram)."""
        for d in self.m.dg.values():
            if d['Name'].strip() == name and os.path.exists(os.path.join(self.out, 'diagrams', d['ea_guid'].strip('{}') + '.png')):
                return d
        return None
    def stores_of(self, i):
        """Data stores drawn on the DFD of function i."""
        d = self.m.child_diagram.get(i)
        if not d:
            return []
        return sorted({x for x in self.m.on_diagram[d['Diagram_ID']] if self.m.st(x) == 'FRAME_Datastore'},
                      key=lambda x: self.numkey(self.m.obj[x]['Name'].replace('D', 'F', 1)))
    def main_diagram(self, i):
        """The one diagram of a function page: the DFD of a function that is decomposed (Functional Area,
        High-Level Function). Low-level functions have no diagram of their own and show none."""
        return self.m.child_diagram.get(i)
    def image(self, d, rel):
        """Markdown of one diagram image (linked to the full-size file), or its name when there is no image."""
        if not d:
            return []
        img = os.path.join(self.out, 'diagrams', d['ea_guid'].strip('{}') + '.png')
        name = d['Name'].strip()
        if not os.path.exists(img):
            return [f'*Diagram: {name}*', '']
        r = os.path.relpath(img, os.path.join(self.out, os.path.dirname(rel))).replace(os.sep, '/')
        return [f'[![{name}]({r})]({r} "Open the full-size diagram")', f'<small>{name} – click to enlarge</small>', '']
    def function_page(self, i):
        """Name, diagram, description, sub-functions (links to the next level), data flows, user needs."""
        m, rel = self.m, self.page_of(i)
        o = m.obj[i]
        L = self.head(i, rel)
        chain, p = [], self.parent(i)
        while p is not None and p not in chain:
            chain.insert(0, p); p = self.parent(p)
        if chain:
            L[-2] = L[-2].replace('</small>', ' · part of ' + ' › '.join(self.link(x, rel) for x in chain) + '</small>')
        L += self.image(self.main_diagram(i), rel)
        if clean(o['Note']):
            L += [clean(o['Note']), '']
        kids = self.children(i)
        if kids:
            L += [f'## Functions ({len(kids)})', '']
            L += self.table(['Function', 'Description'], [[self.link(k, rel), first_sentence(clean(m.obj[k]['Note']), 220)] for k in kids])
            low = [k for k in kids if m.st(k) == 'FRAME_Low_Level_Function']
            st = self.stores_of(i)
            if st:
                L += [f'## Data stores ({len(st)})', '']
                L += self.table(['Data store', 'Description'], [[self.link(x, rel), first_sentence(clean(m.obj[x]['Note']), 220)] for x in st])
            if low:
                L += self.dfd_flows(low, rel)
        else:
            # data flows: producer --IN--> flow, flow --OUT--> consumer
            L += self.flows_table(i, rel, 'OUT', 'in', 'Input data flows', 'From')
            L += self.flows_table(i, rel, 'IN', 'out', 'Output data flows', 'To')
        uns = sorted(m.rel(i, 'served by', 'in'), key=lambda u: [int(n) for n in re.findall(r'\d+', m.obj[u]['Name'])])
        if uns:
            L += [f'## User Needs served ({len(uns)})', '']
            L += self.table(['User Need', 'Text'], [[self.link(u, rel), first_sentence(clean(m.obj[u]['Note']), 200)] for u in uns])
        self.write(rel, '\n'.join(L))
    def dfd_flows(self, funcs, rel):
        """Data flows of the low-level functions of one DFD: From, To, Content."""
        m, fs = self.m, set(funcs)
        fl = {f for k in funcs for s, f in m.out[k] + m.inn[k] if s in ('IN', 'OUT') and m.st(f) == 'FRAME_Low_Level_Data_Flow'}
        if not fl:
            return []
        rows = []
        for f in sorted(fl, key=lambda f: m.obj[f]['Name']):
            frm, to = self.ends(m.rel(f, 'IN', 'in')), self.ends(m.rel(f, 'OUT', 'out'))
            rows.append([self.link(f, rel), '<br>'.join(self.link(x, rel) for x in frm) or '–',
                         '<br>'.join(self.link(x, rel) for x in to) or '–', first_sentence(clean(m.obj[f]['Note']))])
        return [f'## Data flows ({len(fl)})', ''] + self.table(['Data flow', 'From', 'To', 'Content'], rows)
    # ---------------------------------------------------------------- navigation
    def nav(self, mkdocs, docs='docs'):
        """Replace the nav entry of <out>/index.md in mkdocs.yml by the tree of functions (the left menu)."""
        base = os.path.relpath(self.out, docs).replace(os.sep, '/')
        lines = open(mkdocs, encoding='utf-8').read().split('\n')
        pat = re.compile(r'^(\s*)- ("[^"]*"|[^:]+): ' + re.escape(base) + r'/index\.md\s*$')
        hit = [n for n, l in enumerate(lines) if pat.match(l)]
        if not hit:
            print(f'nav: no entry for {base}/index.md in {mkdocs}'); return
        ind, title = pat.match(lines[hit[0]]).groups()
        q = lambda t: '"' + t.replace('\\', '').replace('"', "'") + '"'
        out = [f'{ind}- {title}:', f'{ind}    - {base}/index.md']
        def add(i, d):
            pad, page = ind + '    ' * d, f'{base}/{self.page_of(i)}.md'
            kids = self.children(i)
            if kids:
                out.append(f'{pad}- {q(self.m.obj[i]["Name"].strip())}:')
                out.append(f'{pad}    - {page}')
                for k in kids:
                    add(k, d + 1)
            else:
                out.append(f'{pad}- {q(self.m.obj[i]["Name"].strip())}: {page}')
        for a in self.fa:
            add(a, 1)
            st = [x for x in self.stores if re.match(r'D' + self.num(a)[1:] + r'\.', self.m.obj[x]['Name'])]
            if st:
                pad = ind + '        '
                out.append(f'{pad}- "Data stores {self.num(a)}":')
                for x in sorted(st, key=lambda x: self.numkey(self.m.obj[x]['Name'].replace('D', 'F', 1))):
                    out.append(f'{pad}    - {q(self.m.obj[x]["Name"].strip())}: {base}/{self.page_of(x)}.md')
        def add_un(n, d):
            pad = ind + '    ' * d
            out.append(f'{pad}- {q(self.un_nodes[n][0])}:')
            out.append(f'{pad}    - {base}/{self.node_page(n)}.md')
            sub, uns = self.un_children(n)
            for k in sub:
                add_un(k, d + 1)
            for u in uns:
                out.append(f'{pad}    - {q(self.m.obj[u]["Name"].strip())}: {base}/{self.page_of(u)}.md')
        def add_term(t, d):
            pad, page = ind + '    ' * d, f'{base}/{self.page_of(t)}.md'
            label = q(f'{self.m.obj[t]["Name"].strip()} ({self.m.obj[t]["Alias"].strip()})')
            kids = self.term_children(t)
            if kids:
                out.append(f'{pad}- {label}:')
                out.append(f'{pad}    - {page}')
                for k in kids:
                    add_term(k, d + 1)
            else:
                out.append(f'{pad}- {label}: {page}')
        if self.terms:
            out.append(f'{ind}    - "Terminators":')
            out.append(f'{ind}        - {base}/terminators/index.md')
            for t in self.term_tops():
                add_term(t, 2)
        tops = sorted([n for n in self.un_nodes if len(n) == 1], key=lambda n: int(n[0]))
        if tops:
            out.append(f'{ind}    - "User Needs":')
            for n in tops:
                add_un(n, 2)
        lines[hit[0]:hit[0] + 1] = out
        open(mkdocs, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines))
    def ends(self, lst):
        """Producers/consumers of a low-level flow: the high-level functions it is also drawn to (on the DFD of the
        parent) are left out when a low-level function, terminator or data store is there."""
        low = [x for x in lst if self.m.st(x) != 'FRAME_High_Level_Function']
        return low or lst
    def flow_page(self, i):
        m, rel = self.m, self.page_of(i)
        L = self.head(i, rel)
        frm, to = self.ends(m.rel(i, 'IN', 'in')), self.ends(m.rel(i, 'OUT', 'out'))
        L += ['| From | → | To |', '|---|---|---|',
              f'| {"<br>".join(self.link(x, rel) for x in frm) or "–"} | → | {"<br>".join(self.link(x, rel) for x in to) or "–"} |', '']
        if clean(m.obj[i]['Note']):
            L += ['## Content', '', clean(m.obj[i]['Note']), '']
        hl = [x for x in m.rel(i, 'component of', 'out') if m.st(x) == 'FRAME_High_Level_Data_Flow']
        if hl:
            L += ['Part of the high-level data flow: ' + ', '.join(m.obj[x]['Name'].strip() for x in hl), '']
        L += self.diagrams_block(i, rel)
        self.write(rel, '\n'.join(L))
    def end_page(self, i):
        """Terminator or data store: name, (terminator diagram), description, sub-terminators, data flows."""
        m, rel = self.m, self.page_of(i)
        L = self.head(i, rel)
        if i in self.terms:
            chain, p = [], self.term_parent(i)
            while p is not None and p not in chain:
                chain.insert(0, p); p = self.term_parent(p)
            if chain:
                L[-2] = L[-2].replace('</small>', ' · part of ' + ' › '.join(self.link(x, rel) for x in chain) + '</small>')
            if not chain:
                L += self.image(self.diagram_named(m.obj[i]['Name'].strip()), rel)
        if clean(m.obj[i]['Note']):
            L += [clean(m.obj[i]['Note']), '']
        kids = self.term_children(i) if i in self.terms else []
        if kids:
            L += [f'## Terminators ({len(kids)})', '']
            L += self.table(['Terminator', 'Description'], [[self.link(k, rel), first_sentence(clean(m.obj[k]['Note']), 220)] for k in kids])
        L += self.flows_table(i, rel, 'OUT', 'in', 'Data received', 'From')
        L += self.flows_table(i, rel, 'IN', 'out', 'Data provided', 'To')
        self.write(rel, '\n'.join(L))
    def un_page(self, i):
        m, rel = self.m, self.page_of(i)
        L = self.head(i, rel)
        n = self.un_num(i)
        if n:
            chain = ' › '.join(self.node_link(n[:k], rel) for k in range(1, len(n)))
            L[-2] = L[-2].replace('</small>', f' · {chain}</small>')
        L += [clean(m.obj[i]['Note']) or '–', '']
        fs = m.rel(i, 'served by', 'out')
        if fs:
            L += ['## Served by', ''] + [f'- {self.link(f, rel)}' for f in sorted(fs, key=lambda f: m.obj[f]['Name'])] + ['']
        self.write(rel, '\n'.join(L))
    def un_node_page(self, n):
        """Page of a User Need group or topic: its description, the topics and the user needs below it."""
        rel = self.node_page(n)
        title, i = self.un_nodes[n]
        L = ['---', f'title: "{title}"', '---', '', f'# {title}', '']
        kind = 'User Need group' if len(n) == 1 else 'User Need topic'
        up = ' › '.join(self.node_link(n[:k], rel) for k in range(1, len(n)))
        L += [f'<small>FRAME {self.version} · {kind}' + (f' · {up}' if up else '') + '</small>', '']
        if i is not None and clean(self.m.obj[i]['Note']):
            L += [clean(self.m.obj[i]['Note']), '']
        sub, uns = self.un_children(n)
        if sub:
            L += [f'## Topics ({len(sub)})', '']
            L += self.table(['Topic', 'User Needs'], [[self.node_link(k, rel), str(sum(1 for u in self.uns if self.un_num(u)[:len(k)] == k))] for k in sub])
        if uns:
            L += [f'## User Needs ({len(uns)})', '']
            L += self.table(['User Need', 'Text'], [[self.link(u, rel), first_sentence(clean(self.m.obj[u]['Note']), 200)] for u in uns])
        self.write(rel, '\n'.join(L))
    def terminators_index(self):
        """terminators/index: FRAME Context Diagram and the terminators at the top of the hierarchy."""
        rel = 'terminators/index'
        L = ['---', 'title: "Terminators"', '---', '', '# Terminators', '',
             f'<small>FRAME {self.version} · the context of the system</small>', '']
        ctx = self.diagram_named('FRAME Context Diagram')
        if ctx:
            L += self.image(ctx, rel)
        L += ['Terminators are the people, systems and environment outside the system that exchange data with it. '
              'A terminator can be divided into more specific ones; the mnemonic shows the hierarchy (e.g. esp > esp.b).', '']
        tops = self.term_tops()
        L += [f'## Terminators ({len(tops)})', '']
        L += self.table(['Terminator', 'Description'], [[self.link(t, rel), first_sentence(clean(self.m.obj[t]['Note']), 220)] for t in tops])
        self.write(rel, '\n'.join(L))
    def index(self):
        m = self.m
        L = ['---', f'title: "FRAME {self.version} – model"', '---', '', f'# FRAME {self.version} – browse the model', '',
             f'Generated from the model file of FRAME {self.version}. Every page has a stable address, e.g. '
             f'`functions/f3/1/1/14/` for F3.1.1.14, and the website search finds the elements.', '']
        dfd0 = next((d for d in self.m.dg.values() if '(DFD0)' in d['Name']), None)
        if dfd0:
            L += ['## Data flows between the Functional Areas (DFD0)', ''] + self.image(dfd0, 'index')
        if self.areas:
            L += ['!!! note "Prototype"', '', f'    Only the Functional Area(s) {", ".join(self.areas)} are generated so far.', '']
        L += ['## Functional Areas', '']
        for a in self.fa:
            L.append(f'- {self.link(a, "index.md")}')
        if self.terms:
            L += ['', '## Terminators', '', 'The context of the system: [Terminators](terminators/index.md).']
        cnt = collections.Counter(m.st(i) for i in self.selected)
        L += ['', '## Contents', '', '| Element type | Pages |', '|---|---|']
        L += [f'| {STEREO[k]} | {v} |' for k, v in sorted(cnt.items(), key=lambda kv: STEREO[kv[0]])]
        L += ['', 'How to read the data flows: a function **receives** the flows listed under *Input data flows* (with the '
              'producer in the column *From*) and **sends** the flows under *Output data flows* (with the consumer in *To*). '
              'In the model, the producer is linked to the flow by «IN» and the flow to the consumer by «OUT».']
        self.write('index', '\n'.join(L))
    def run(self):
        self.select()
        for d in ('functions', 'data-flows', 'terminators', 'data-stores', 'user-needs'):
            shutil.rmtree(os.path.join(self.out, d), ignore_errors=True)
        for i in self.selected:
            st = self.m.st(i)
            if st in ('FRAME_Low_Level_Function', 'FRAME_High_Level_Function', 'FRAME_Functional_Area'):
                self.function_page(i)
            elif st == 'FRAME_Low_Level_Data_Flow':
                self.flow_page(i)
            elif st in ('FRAME_Terminator', 'FRAME_Actor', 'FRAME_Datastore'):
                self.end_page(i)
            elif st == 'FRAME_User_Need':
                self.un_page(i)
        for n in self.un_nodes:
            self.un_node_page(n)
        if self.terms:
            self.terminators_index()
        self.index()
        return collections.Counter(self.m.st(i) for i in self.selected)

if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    a.add_argument('model'); a.add_argument('out')
    a.add_argument('--version', required=True)
    a.add_argument('--areas', nargs='*', help='e.g. F3 F6; default: all')
    a.add_argument('--nav', metavar='MKDOCS_YML', help='put the tree of functions into the nav of this mkdocs.yml '
                   '(in place of the entry of OUT/index.md; done in CI, not committed)')
    x = a.parse_args()
    s = Site(Model(x.model), x.out, x.version, x.areas)
    print(dict(s.run()), '->', x.out)
    if x.nav:
        s.nav(x.nav)
