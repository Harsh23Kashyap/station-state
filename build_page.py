"""Compose the page and complete local presentation editor infrastructure."""
from pathlib import Path
root=Path(__file__).resolve().parent
page=(root/'templates/page.html').read_text()
editor=(root/'templates/editor.html').read_text().replace('policy-margin-font-scale','station-state-font-scale')
editor=editor.replace('document.getElementById("workspace").contentEditable = "false";', 'document.getElementById("desk").contentEditable = "false";')
editor=editor.replace('const snapshot = content.cloneNode(true);','const snapshot = document.querySelector("main").cloneNode(true);')
editor=editor.replace('const styleEl = document.querySelector("head style");\n    const html =', 'snapshot.querySelectorAll("[contenteditable]").forEach(el => el.removeAttribute("contenteditable"));\n    snapshot.querySelectorAll("script").forEach(el => el.remove());\n    snapshot.querySelectorAll("*").forEach(el => { for (const a of Array.from(el.attributes)) if (a.name.startsWith("on")) el.removeAttribute(a.name); });\n    const styleEl = document.querySelector("head style");\n    const html =')
editor=editor.replace('"\\n</head>\\n<body>\\n" +', '"\\n</head>\\n<body class=\\\"" + document.body.className + "\\\">\\n" +')
editor=editor.replace('    // Fix for Keynote: ensure active slide accepts pointer events\n    content.querySelectorAll(".slide").forEach((s) => {\n      s.style.pointerEvents = "all";\n    });','')
editor=editor.replace('document.querySelector("head style")', 'document.getElementById("app-style")')
editor=editor.replace('editSnapshot = content.innerHTML;', 'editSnapshot = content.innerHTML;\n    editStyleSnapshot = document.getElementById("app-style").textContent;')
editor=editor.replace('editSnapshot = "",', 'editSnapshot = "", editStyleSnapshot = "",')
editor=editor.replace('content.innerHTML = editSnapshot;', 'content.innerHTML = editSnapshot;\n    document.getElementById("app-style").textContent = editStyleSnapshot;')
page=page.replace('<link rel="stylesheet" href="style.css">','<style id="app-style">'+ (root/'site/style.css').read_text()+'</style>')
page=page.replace('<section class="opening">','<div id="ui-content"><section class="opening">',1).replace('</section><nav class="workspaces"','</section></div><nav class="workspaces"',1)
page=page.replace('</body>',editor+'</body>')
(root/'site/index.html').write_text(page)
print('Built page with complete local presentation editor; computed desk outside editable content.')
