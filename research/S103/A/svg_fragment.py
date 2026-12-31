def _h8_svg_pages(report):
    """Render existing H8 reports only, never compute a statistic or test.

    Return deterministic self-contained SVG pages. The JSON is authoritative;
    text clipped in a cell is marked and the complete text is in its title.
    """
    import html
    import unicodedata

    width = 1540
    pages = {}

    def escape(value):
        s = str(value)
        # The report permits arbitrary declaration strings; XML 1.0 does not.
        if any(not (c in "\t\n\r" or 32 <= ord(c) <= 0xD7FF
                    or 0xE000 <= ord(c) <= 0xFFFD
                    or 0x10000 <= ord(c) <= 0x10FFFF) for c in s):
            raise ValueError("SVG label contains a character forbidden by XML 1.0")
        return html.escape(s, quote=True)

    def number(value):
        return "n/d" if value is None else str(value)

    def text(x, y, value, size=14, bold=False, max_chars=120, anchor="start"):
        full = str(value)
        # Visible escape for control/bidi formatting; full escaped title below.
        visible = "".join(c if unicodedata.category(c) not in ("Cc", "Cf") else " "
                          for c in full)
        if len(visible) > max_chars:
            visible = visible[:max_chars-1] + "…"
        return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
                f'font-weight="{"bold" if bold else "normal"}"><title>{escape(full)}</title>'
                f'{escape(visible)}</text>')

    def box(x, y, w, h, color):
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>'

    def add(title, subtitle, rows, height, kind):
        if len(pages) >= 150 or not 150 <= height <= 16000:
            raise ValueError("SVG work budget exceeded; fewer declared views required")
        body = (box(0, 0, width, height, "#fbfcfe") +
                text(26, 35, title, 25, True, 90) +
                text(26, 61, subtitle, 14, False, 145) + "".join(rows) +
                text(26, height-16,
                     "TLog H8 · descriptif · aucune causalité, loi physique, rupture ou prédiction certifiée.",
                     13))
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
               f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}">'
               f'<title>{escape(title)}</title><desc>{escape(subtitle)}</desc>'
               '<g font-family="DejaVu Sans,Arial,sans-serif" fill="#17344c">'
               + body + '</g></svg>\n')
        name = f"{len(pages)+1:03d}_{kind}.svg"
        pages[name] = svg.encode("utf-8")

    registry = report["registry"]["fields"]
    fields = sorted(registry, key=lambda f: (registry[f]["h8_class"], f))
    if len(fields) != 29 or set(report["registry"]["rubrics"]) != set("C"+str(i) for i in range(1,9)):
        raise ValueError("SVG H8 registry contract mismatch")
    joint = report["schema"] == "tlog-h8-multiflux-result-v1"
    roles = ([(name, entry["role"], entry["analysis"])
              for name, entry in report["role_reports"].items()]
             if joint else [("single", "observation", report)])
    if len(roles) > 8:
        raise ValueError("SVG role work limit")

    rows = []
    y = 95
    if joint:
        rows.append(text(26, y, "Support conjoint : " + report["status"], 17, True))
        y += 28
        rows.append(text(26, y, "Rôles : " + str(report["roles"]), 14))
        y += 23
        rows.append(text(26, y, "Cutoff exclusif : " + str(report["cutoff_exclusive"]), 14))
        y += 23
        rows.append(text(26, y, "Axe : " + str(report["support_axis"]), 14))
        y += 23
        for reason in report["reasons"]:
            rows.append(text(40, y, "Refus : " + str(reason), 14))
            y += 21
        for diagnostic in report["member_diagnostics"]:
            rows.append(text(40, y, "Membre " + str(diagnostic["name"]) +
                             " | unité " + str(diagnostic["unit"]) +
                             " | n demandé " + str(diagnostic["n_requested"]) +
                             " | manquants " + str(len(diagnostic["missing_slots"])) +
                             " | indisponibles au cutoff " + str(len(diagnostic["future_slots"])), 14))
            y += 23
        for alias in report["alias_indicators"]:
            rows.append(text(40, y, f"Support/alias {alias['left_role']} / {alias['right_role']} : {alias['status']} (indépendance non établie)", 13))
            y += 20
        if "C7_multiplicity" in report:
            rows.append(text(26, y, "C7 conjoint : " + str(report["C7_multiplicity"]), 13))
            y += 22
    rows.append(text(26, y, "C1–C6 : familles descriptives, non exclusives. C7 : nuls nommés ; C8 : qualification du support.", 16, True))
    y += 26
    for name, role, single in roles:
        rows.append(text(26, y, f"{name} | rôle {role} | backend {single['backend']} | cutoff {single['cutoff_exclusive']}", 17, True))
        y += 25
        oc = single["observation_contract"]
        rows.append(text(40, y, f"Axe {oc['axis_kind']} ({oc['axis_unit']}), valeurs ({oc['value_unit']}), cadence déclarée {number(oc['expected_step'])}", 14))
        y += 22
        # Bar lengths represent counts of declared slots, not time or physical state.
        max_n = max(w["support"]["n_requested"] for w in single["windows"])
        for w in single["windows"]:
            s = w["support"]
            n, finite = s["n_requested"], s["n_finite"]
            rows.append(box(270, y-13, 250*n/max_n, 16, "#d0d9e2"))
            rows.append(box(270, y-13, 250*finite/max_n, 16, "#9bd4ca"))
            rows.append(text(40, y, f"{w['name']} {w['source_window']}", 14))
            rows.append(text(540, y, f"n={n}, finis={finite} | étendue axe {number(s['duration'])} {s['axis_unit']} | {s['status']} | regular={s['regular']}", 13))
            y += 23
            for rep_name, rep in w["representations"].items():
                classes = rep["classes"]
                rows.append(text(40, y, f"{rep_name}: support source {rep['source_slice']} | n utilisés={rep['n_used_external']} | C8={classes['C8']['status']} / {classes['C8']['axis_status']}", 13))
                y += 21
                for key in ("C1", "C4"):
                    c = classes[key]
                    rows.append(text(50, y, f"{key} {c['status']} — {c.get('proxy_qualification','')}", 13))
                    y += 20
                    for v in c.get("declared_measurements", []):
                        # Declared values and proxies remain distinct, never aggregated.
                        rows.append(text(65, y, f"déclaré : {v['quantity']} = {number(v['value'])} {v['unit']} | source {v['provenance']}", 13))
                        y += 20
                    for v in c.get("proxies", []):
                        rows.append(text(65, y, f"proxy : {v['quantity']} = {number(v['value'])} {v['unit']} | {v['meaning']}", 13))
                        y += 20
                rows.append(text(50, y, "C7 : " + classes["C7"]["status"], 13))
                y += 22
        for key, reference in single["references"].items():
            rows.append(text(40, y, "Référence "+key+" : "+str(reference), 13))
            y += 22
    add("Carte de qualification H8", "Barres : emplacements déclarés et finis, pas de reconstruction temporelle. Texte complet : survol / JSON.", rows, y+50, "support")

    # A full field page for each role and representation. Values are native
    # strings with units in a separate column; no common amplitude scale.
    for name, role, single in roles:
        rep_names = list(dict.fromkeys(k for w in single["windows"] for k in w["representations"]))
        for rep_name in rep_names:
            windows = [w for w in single["windows"] if rep_name in w["representations"]]
            rows = []
            x0 = 410
            cw = 360
            for j,w in enumerate(windows):
                rows.append(text(x0+j*cw+8, 92, f"{w['name']} · {w['source_window']}", 15, True))
            y = 109
            for f in fields:
                rows.append(text(25, y+18, registry[f]["h8_class"], 14, True))
                rows.append(text(62, y+18, f, 14, True, 34))
                rows.append(text(62, y+36, registry[f]["unit"], 12, False, 50))
                for j,w in enumerate(windows):
                    q = w["representations"][rep_name]["fields"][f]
                    available = q["status"].startswith("AVAILABLE")
                    color = "#dce9e5" if available else "#e0e2e6"
                    x = x0+j*cw
                    rows.append(box(x, y, cw-3, 40, color))
                    prefix = "cat : " if q["kind"] == "categorical" and available else "" if available else "? "
                    rows.append(text(x+8, y+16, prefix+number(q["value"]), 14, True, 37))
                    rows.append(text(x+8, y+33, q["status"], 12, False, 48))
                y += 43
            add(f"29 champs | {role}: {name} | {rep_name}",
                "Valeurs dans leur propre unité ; vert pâle = disponible (pas un verdict), ? = non estimable ; 0 conservé.",
                rows, y+43, "champs")

    # Null matrices: each family remains separate and the raw / Holm / joint
    # ranks are printed without a significance or regime color.
    for name, role, single in roles:
        for w in single["windows"]:
            for rep_name, rep in w["representations"].items():
                fam = rep["classes"]["C7"]["families"]
                if not fam:
                    continue
                rows = []
                x0 = 330
                cw = 1190//len(fam)
                for j, model in enumerate(fam):
                    x = x0+j*cw
                    rows.append(text(x+6, 88, model["model"], 17, True))
                    rows.append(text(x+6, 108, model["status"], 12, False, 51))
                    rows.append(text(x+6, 125, f"B demandé {model['B_requested']} ; généré {model['B_generated']} ; plancher p {number(model['minimum_two_sided_rank_p'])}", 12, False, 51))
                    rows.append(text(x+6, 142, model["p_value_meaning"], 12, False, 51))
                    rows.append(text(x+6, 159, model["declared_hypothesis"], 12, False, 51))
                y = 170
                for f in fields:
                    rows.append(text(25,y+16,registry[f]["h8_class"],13,True))
                    rows.append(text(62,y+16,f,13,True,33))
                    for j,model in enumerate(fam):
                        q = model["fields"][f]
                        x = x0+j*cw
                        rows.append(box(x,y,cw-3,46,"#dce9e5" if q["p_rank"] is not None else "#e0e2e6"))
                        rows.append(text(x+5,y+15,f"p={number(q['p_rank'])} | Holm={number(q['p_holm'])} | joint={number(q.get('p_holm_joint'))}",12,False,59))
                        rows.append(text(x+5,y+30,q["status"],11,False,59))
                        rows.append(text(x+5,y+43,"n nuls disponibles="+str(q["n_available_nulls"])+" | "+q["internal_support_comparison"],11,False,59))
                    y += 48
                add(f"C7 | {role}: {name} | {w['name']} · {rep_name}",
                    "Rangs conditionnels séparés : p brut, Holm du rapport, Holm conjoint si disponible. Aucune preuve physique.", rows,y+43,"nuls")

    # Sign matrices use the *already exported* joint profiles. No sign
    # derivation for single-role, no interpolation and no alignment inference.
    if joint and report["signed_profiles"]:
        keys = list(dict.fromkeys((p["from_window"],p["to_window"],p["representation"]) for p in report["signed_profiles"]))
        role_names = [n for n,_,_ in roles]
        pmap = {(p["from_window"],p["to_window"],p["representation"],p["role_name"],p["field"]):p for p in report["signed_profiles"]}
        if len(keys)>9:
            raise ValueError("SVG orientation work limit")
        palette = {-1:"#ecd1a2",0:"#e3e9f0",1:"#a6d9d2",None:"#d3d7dd"}
        for a,b,rep in keys:
            rows = []
            x0 = 320
            cw = 1190//len(role_names)
            for j, (name,role,_) in enumerate(roles):
                x=x0+j*cw
                rows.append(text(x+cw//2, 93, role, 13, True, 14, "middle"))
                rows.append(text(x+cw//2, 112, name, 13, False, max(6,cw//9), "middle"))
            y=126
            for f in fields:
                rows.append(text(25,y+19,registry[f]["h8_class"],13,True))
                rows.append(text(62,y+19,f,14,True,33))
                for j,name in enumerate(role_names):
                    q=pmap.get((a,b,rep,name,f),{})
                    sign=q.get("sign")
                    st=q.get("status","REPRESENTATION_NOT_DECLARED")
                    label={-1:"−",0:"0",1:"+",None:"?"}[sign]
                    if st=="CATEGORY_CHANGE": label="≠"
                    if st=="CATEGORY_UNCHANGED": label="="
                    x=x0+j*cw
                    # Put the status in the colored rectangle itself, avoiding
                    # transparent overlays (which some renderers fill).
                    rows.append(f'<rect x="{x}" y="{y}" width="{cw-3}" height="27" fill="{palette[sign]}"><title>{escape(st)}</title></rect>')
                    rows.append(text(x+cw//2,y+19,label,16,True,2,"middle"))
                y+=30
            add(f"Profils signés | {a} → {b} | {rep}",
                "+ hausse ; − baisse ; 0 zéro décodé ; =/≠ catégorie ; ? refus ou absent. Signes non calibrés, ordre ≠ causalité.",
                rows,y+43,"signes")
        if report["explicit_cross_field_profiles"]:
            rows=[]
            y=93
            # Prespecified endpoints only, displayed without estimating causality.
            for p in report["explicit_cross_field_profiles"]:
                rows.append(text(26,y,f"{p['from_role']}:{p['from_field']} → {p['to_role']}:{p['to_field']} | {p['from_window']}→{p['to_window']} | {p['representation']} | signes={p['signs']} | {p['statuses']}",13))
                y+=20
                if y>12000:
                    add("Paires déclarées (suite)", "Orientations d'endpoint, jamais un test conjoint, une avance temporelle ou une causalité.", rows,y+43,"paires")
                    rows=[];y=93
            if rows:
                add("Paires déclarées", "Orientations d'endpoint, jamais un test conjoint, une avance temporelle ou une causalité.", rows,y+43,"paires")

    # Existing external scales are distinct from n and support duration.
    for name,role,single in roles:
        if "scale_contract" not in single:
            continue
        sc=single["scale_contract"]
        rows=[text(26,98,"Statut : "+sc["status"],16,True)]
        y=125
        for item in sc["observation_support"]:
            rows.append(text(26,y,f"{item['window']} | n={item['n_slots']} | b déclaré={number(item['b_declared'])} | b/b0={number(item['b_over_b0'])} | étendue axe={number(item['observed_axis_span'])} {item['axis_unit']}",14))
            y+=22
        for reason in sc["reasons"]:
            rows.append(text(26,y,"Refus : "+reason,14))
            y+=23
        for i,v in enumerate(sc["log_ratio_at_points"]):
            rows.append(text(26,y,f"Point {i+1} : ln(Q/référence)={number(v)}",14))
            y+=22
        for segment in sc["segments"]:
            rows.append(text(26,y,f"{segment['from_window']}→{segment['to_window']} | Δln b={segment['delta_log_b']} | Δln ratio={segment['delta_log_ratio']} | pente={segment['local_log_slope']} | signe={segment['sign']}",14))
            y+=22
        rows.append(text(26,y,f"Net={number(sc['net'])} | masse positive={number(sc['positive_mass'])} | masse négative={number(sc['negative_mass'])}",14))
        y+=23
        rows.append(text(26,y,"C7 : non calibré ; C8 : déclaration numérique, incertitude physique non qualifiée.",14))
        add(f"Échelle externe | {role}: {name}", "Déclarations seulement ; conserver les contributions signées séparées, aucun lien automatique au seuil 4.", rows,y+55,"echelles")

    if sum(map(len,pages.values()))>32*1024*1024:
        raise ValueError("SVG total output budget exceeded (32 MiB)")
    return pages


def _h8_svg_preflight(input_path, output, folder):
    """Require completely new destinations; refuse aliases and symlink parents."""
    folder = pathlib.Path(folder)
    destinations = [folder] + ([pathlib.Path(output)] if output is not None else [])
    s46_protect_paths(None,[input_path],destinations)
    for path in destinations:
        if ".." in path.parts or path.exists() or path.is_symlink():
            raise ValueError("SVG/JSON destinations must be new (no traversal, existing file or symlink)")
        absolute=path.absolute()
        for parent in absolute.parents:
            if parent.is_symlink():
                raise ValueError("symbolic parent directory refused for SVG export")
        if not path.parent.is_dir():
            raise ValueError("destination parent directory must already exist")
    if output is not None:
        target=pathlib.Path(output).absolute()
        if folder.absolute() in target.parents or target in folder.absolute().parents:
            raise ValueError("JSON and SVG folder must be independent destinations")


def _h8_svg_publish(folder, pages, report):
    """Write a new directory; individually atomic exclusive files, manifest last.

    Failed exports leave no final manifest. Existing files are never deleted
    or overwritten. Pair publication of JSON and figures is not transactional.
    """
    import tempfile
    folder=pathlib.Path(folder)
    folder.mkdir()  # atomic exclusive creation, fails if any path already exists
    payload=json.dumps(clean_json(report),ensure_ascii=False,indent=2,allow_nan=False,sort_keys=True)+"\n"
    manifest={"schema":"tlog-h8-svg-v1","report_sha256":hashlib.sha256(payload.encode("utf-8")).hexdigest(),
              "report_sha256_scope":"CANONICAL_UTF8_LF_STRICT_JSON_SORT_KEYS_INDENT_2",
              "scope":"DESCRIPTIVE_REPORT_RENDER_ONLY","physical_certified":False,
              "files":[{"name":n,"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()} for n,b in pages.items()]}
    files=[*pages.items(),("MANIFEST.json",(json.dumps(manifest,ensure_ascii=False,indent=2,sort_keys=True)+"\n").encode())]
    for name,raw in files:
        tmp=None
        if folder.is_symlink():
            raise ValueError("SVG folder replaced by symbolic link")
        try:
            with tempfile.NamedTemporaryFile(mode="wb",dir=folder,prefix=".tlog-svg-",delete=False) as fp:
                tmp=fp.name
                fp.write(raw)
                fp.flush()
                os.fsync(fp.fileno())
            os.link(tmp,folder/name)  # exclusive; no replacing existing destination
        finally:
            if tmp is not None:
                os.unlink(tmp)
    return manifest


