#!/usr/bin/env python3
"""
Builds the Oʻzbekcha Kirill Q macOS keyboard layout bundle
based on Apple's built-in Turkish Q (Turkish-QWERTY-PC) layout.
"""

import os
import plistlib
import re
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parent
BUNDLE_NAME = "OzbekchaKirillQ.bundle"
LAYOUT_NAME = "Oʻzbekcha Kirill Q"
LAYOUT_FILE = "OzbekchaKirillQ.keylayout"
LAYOUT_ID = "-24113"
BUNDLE_ID = "com.eskilotin.keyboardlayout.ozbekchakirillq"
TIS_INPUT_SOURCE_ID = f"{BUNDLE_ID}.ozbekchakirillq"

STATE_NAMES = {
    0: "none",
    1: "s1_circumflex",
    2: "s2_tilde",
    3: "s3_diaeresis",
    4: "s4_acute",
    5: "s5_grave",
}

# Primary letter mappings: keycode -> (lower, upper)
PRIMARY_CYRILLIC = {
    # Top letter row (Q W E R T Y U I O P Ğ Ü)
    12: ("қ", "Қ"),  # Q
    13: ("я", "Я"),  # W
    14: ("е", "Е"),  # E
    15: ("р", "Р"),  # R
    17: ("т", "Т"),  # T
    16: ("й", "Й"),  # Y
    32: ("у", "У"),  # U
    34: ("и", "И"),  # ı / I
    31: ("о", "О"),  # O
    35: ("п", "П"),  # P
    33: ("ғ", "Ғ"),  # Ğ
    30: ("ю", "Ю"),  # Ü
    # Home row (A S D F G H J K L Ş İ)
    0: ("а", "А"),   # A
    1: ("с", "С"),   # S
    2: ("д", "Д"),   # D
    3: ("ф", "Ф"),   # F
    5: ("г", "Г"),   # G
    4: ("ҳ", "Ҳ"),   # H
    38: ("ж", "Ж"),  # J
    40: ("к", "К"),  # K
    37: ("л", "Л"),  # L
    41: ("ш", "Ш"),  # Ş
    39: ("э", "Э"),  # i / İ
    # Bottom row (Z X C V B N M Ö Ç)
    6: ("з", "З"),   # Z
    7: ("х", "Х"),   # X
    8: ("ц", "Ц"),   # C
    9: ("в", "В"),   # V
    11: ("б", "Б"),  # B
    45: ("н", "Н"),  # N
    46: ("м", "М"),  # M
    43: ("ў", "Ў"),  # Ö
    47: ("ч", "Ч"),  # Ç
    # Top-left (" / é) -> ъ / Ъ (plus JIS keycode 93)
    10: ("ъ", "Ъ"),
    93: ("ъ", "Ъ"),
}

# Option-layer Cyrillic letters: keycode -> (option, shift+option)
OPTION_CYRILLIC = {
    31: ("ё", "Ё"),  # Option + O
    10: ("ь", "Ь"),  # Option + Ъ (top-left)
    93: ("ь", "Ь"),  # JIS
    41: ("щ", "Щ"),  # Option + Ş
    34: ("ы", "Ы"),  # Option + I (ı / I)
}


def dump_turkish_qwerty_pc_uchr() -> bytes:
    """Extract raw UCKeyboardLayout (uchr) data for Turkish-QWERTY-PC from macOS."""
    with tempfile.NamedTemporaryFile(suffix=".uchr", delete=False) as tmp:
        tmp_path = tmp.name

    swift_code = f'''
import Carbon
import Foundation

let filter = [kTISPropertyInputSourceType as String: kTISTypeKeyboardLayout as String] as CFDictionary
let list = TISCreateInputSourceList(filter, true).takeRetainedValue() as! [TISInputSource]
for src in list {{
    let idPtr = TISGetInputSourceProperty(src, kTISPropertyInputSourceID)
    let id = idPtr.map {{ Unmanaged<CFString>.fromOpaque($0).takeUnretainedValue() as String }} ?? ""
    if id == "com.apple.keylayout.Turkish-QWERTY-PC" {{
        if let dataPtr = TISGetInputSourceProperty(src, kTISPropertyUnicodeKeyLayoutData) {{
            let data = Unmanaged<CFData>.fromOpaque(dataPtr).takeUnretainedValue() as Data
            try data.write(to: URL(fileURLWithPath: "{tmp_path}"))
            exit(0)
        }}
    }}
}}
fputs("Turkish-QWERTY-PC not found\\n", stderr)
exit(1)
'''
    try:
        subprocess.run(["swift", "-e", swift_code], check=True)
        return Path(tmp_path).read_bytes()
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


def xml_escape_output(text: str) -> str:
    """Escape a string for use inside an XML 1.1 attribute value."""
    out = []
    for ch in text:
        cp = ord(ch)
        if cp == 0:
            continue
        elif ch == "&":
            out.append("&#x0026;")
        elif ch == "<":
            out.append("&#x003C;")
        elif ch == ">":
            out.append("&#x003E;")
        elif ch == '"':
            out.append("&#x0022;")
        elif ch == "'":
            out.append("&#x0027;")
        elif cp < 0x20 or cp == 0x7F or cp == 0x00A0 or (0xE000 <= cp <= 0xF8FF):
            out.append(f"&#x{cp:04X};")
        else:
            out.append(ch)
    return "".join(out)


def parse_uchr(data: bytes):
    """Parse UCKeyboardLayout binary into Python structures."""
    hdr_fmt, data_ver, feat_off, kbd_count = struct.unpack_from("<HHII", data, 0)
    assert hdr_fmt == 0x1002, f"Unexpected uchr format: 0x{hdr_fmt:04x}"
    assert kbd_count == 1, f"Expected 1 keyboard type header, got {kbd_count}"

    first, last, mod_off, char_off, sr_off, term_off, seq_off = struct.unpack_from("<7I", data, 12)

    cfmt, ksize, tcount = struct.unpack_from("<HHI", data, char_off)
    toffsets = struct.unpack_from(f"<{tcount}I", data, char_off + 8)
    keymaps = []
    for toff in toffsets:
        keys = struct.unpack_from(f"<{ksize}H", data, toff)
        kmap = {}
        for kc, val in enumerate(keys):
            if val in (0xFFFF, 0xFFFE):
                kmap[kc] = ("output", "")
            elif (val & 0xC000) == 0x4000:
                kmap[kc] = ("action", f"a{val & 0x3FFF}")
            elif (val & 0xC000) == 0x8000:
                raise ValueError(f"Unexpected sequence entry at kc={kc}")
            else:
                if val == 0:
                    kmap[kc] = ("output", "")
                else:
                    kmap[kc] = ("output", chr(val))
        keymaps.append(kmap)

    sr_fmt, sr_cnt = struct.unpack_from("<HH", data, sr_off)
    sr_offs = struct.unpack_from(f"<{sr_cnt}I", data, sr_off + 4)
    actions = {}
    for idx, ro in enumerate(sr_offs):
        zc, zn, ec, ef = struct.unpack_from("<4H", data, ro)
        whens = []
        if zc < 0xFFFE and zn == 0:
            whens.append(("none", chr(zc), None))
        elif zc >= 0xFFFE and zn != 0:
            whens.append(("none", None, STATE_NAMES[zn]))
        elif zc < 0xFFFE and zn != 0:
            whens.append(("none", chr(zc), STATE_NAMES[zn]))

        pos = ro + 8
        for _ in range(ec):
            if ef == 1:
                cs, cd = struct.unpack_from("<HH", data, pos)
                pos += 4
                whens.append((STATE_NAMES[cs], chr(cd) if cd < 0xFFFE else "", None))
            else:
                raise ValueError(f"Unsupported state entry format {ef}")
        actions[f"a{idx}"] = whens

    tfmt, tcnt = struct.unpack_from("<HH", data, term_off)
    terms = struct.unpack_from(f"<{tcnt}H", data, term_off + 4)
    terminators = []
    for i, c in enumerate(terms, start=1):
        if c < 0xFFFE:
            terminators.append((STATE_NAMES[i], chr(c)))

    return keymaps, actions, terminators


def resolve_plain_keymap(kmap, actions):
    """Convert any action references in a keymap to their plain 'none'-state output."""
    resolved = {}
    for kc, (kind, val) in kmap.items():
        if kind == "output":
            resolved[kc] = ("output", val)
        else:
            whens = actions.get(val, [])
            out_char = ""
            for state, output, _next_state in whens:
                if state == "none" and output is not None:
                    out_char = output
                    break
            resolved[kc] = ("output", out_char)
    return resolved


def build_cyrillic_keymaps(base_keymaps, actions):
    """
    Build 10 keyMaps:
      0: Normal (Cyrillic)
      1: Shift (Cyrillic)
      2: CapsLock (Cyrillic)
      3: Option (Cyrillic)
      4: Shift+Option (Cyrillic)
      5: CapsLock+Option (Cyrillic)
      6: Command / Shift+Command (Latin Turkish Q for reliable Cmd shortcuts)
      7: CapsLock+Command (Latin Turkish Q)
      8: Option+Command / Shift+Option+Command / Caps+Option+Command (Latin Turkish Q)
      9: Control (original Control map)
    """
    plain = [resolve_plain_keymap(km, actions) for km in base_keymaps]

    km_normal = dict(plain[0])
    km_shift = dict(plain[1])
    km_caps = dict(plain[2])
    km_opt = dict(plain[3])
    km_shift_opt = dict(plain[4])
    km_caps_opt = dict(plain[5])

    for kc, (lower, upper) in PRIMARY_CYRILLIC.items():
        km_normal[kc] = ("output", lower)
        km_shift[kc] = ("output", upper)
        km_caps[kc] = ("output", upper)

    for kc, (lower, upper) in OPTION_CYRILLIC.items():
        km_opt[kc] = ("output", lower)
        km_shift_opt[kc] = ("output", upper)
        km_caps_opt[kc] = ("output", upper)

    # Straight double quote " on Shift + 3 (keycode 20)
    km_shift[20] = ("output", '"')
    # Numero sign № on Shift + Option + 3 (keycode 20)
    km_shift_opt[20] = ("output", "№")

    # Cyrillic guillemets « / » on Option + Ü / Shift + Option + Ü (keycode 30)
    km_opt[30] = ("output", "«")
    km_shift_opt[30] = ("output", "»")
    km_caps_opt[30] = ("output", "«")

    # Curly double quotes “ / ” on Option + Ğ / Shift + Option + Ğ (keycode 33)
    km_opt[33] = ("output", "“")
    km_shift_opt[33] = ("output", "”")
    km_caps_opt[33] = ("output", "“")

    # En-dash – on Option + , (keycode 42)
    km_opt[42] = ("output", "–")
    km_caps_opt[42] = ("output", "–")

    # Ellipsis … on Option + . (keycode 44)
    km_opt[44] = ("output", "…")
    km_caps_opt[44] = ("output", "…")

    # Command & Control maps stay Latin Turkish Q so ⌘C, ⌘V, ⌘A, ⌘Z, etc. always work
    km_cmd = dict(plain[0])
    km_caps_cmd = dict(plain[2])
    km_opt_cmd = dict(plain[6])
    km_ctrl = dict(plain[7])

    return [
        km_normal,     # 0
        km_shift,      # 1
        km_caps,       # 2
        km_opt,        # 3
        km_shift_opt,  # 4
        km_caps_opt,   # 5
        km_cmd,        # 6
        km_caps_cmd,   # 7
        km_opt_cmd,    # 8
        km_ctrl,       # 9
    ]


def render_keylayout_xml(keymaps) -> str:
    lines = [
        '<?xml version="1.1" encoding="UTF-8"?>',
        '<!DOCTYPE keyboard SYSTEM "file://localhost/System/Library/DTDs/KeyboardLayout.dtd">',
        '<!-- Oʻzbekcha Kirill Q keyboard layout based on Apple Turkish Q (Turkish-QWERTY-PC) -->',
        f'<keyboard group="126" id="{LAYOUT_ID}" name="{LAYOUT_NAME}" maxout="2">',
        '    <layouts>',
        '        <layout first="0" last="0" mapSet="trq_uz_cyrl" modifiers="trq_cyrl_mods"/>',
        '    </layouts>',
        '    <modifierMap id="trq_cyrl_mods" defaultIndex="0">',
        '        <keyMapSelect mapIndex="0">',
        '            <modifier keys=""/>',
        '        </keyMapSelect>',
        '        <keyMapSelect mapIndex="1">',
        '            <modifier keys="anyShift caps?"/>',
        '        </keyMapSelect>',
        '        <keyMapSelect mapIndex="2">',
        '            <modifier keys="caps"/>',
        '        </keyMapSelect>',
        '        <keyMapSelect mapIndex="3">',
        '            <modifier keys="anyOption"/>',
        '        </keyMapSelect>',
        '        <keyMapSelect mapIndex="4">',
        '            <modifier keys="anyShift caps? anyOption"/>',
        '        </keyMapSelect>',
        '        <keyMapSelect mapIndex="5">',
        '            <modifier keys="caps anyOption"/>',
        '        </keyMapSelect>',
        '        <keyMapSelect mapIndex="6">',
        '            <modifier keys="command"/>',
        '            <modifier keys="anyShift caps? command"/>',
        '        </keyMapSelect>',
        '        <keyMapSelect mapIndex="7">',
        '            <modifier keys="caps command"/>',
        '        </keyMapSelect>',
        '        <keyMapSelect mapIndex="8">',
        '            <modifier keys="anyOption command"/>',
        '            <modifier keys="anyShift caps? anyOption command"/>',
        '            <modifier keys="caps anyOption command"/>',
        '        </keyMapSelect>',
        '        <keyMapSelect mapIndex="9">',
        '            <modifier keys="anyShift? caps? anyOption? command? anyControl"/>',
        '        </keyMapSelect>',
        '    </modifierMap>',
        '    <keyMapSet id="trq_uz_cyrl">',
    ]

    for idx, kmap in enumerate(keymaps):
        lines.append(f'        <keyMap index="{idx}">')
        for kc in sorted(kmap.keys()):
            _kind, val = kmap[kc]
            lines.append(f'            <key code="{kc}" output="{xml_escape_output(val)}"/>')
        lines.append('        </keyMap>')

    lines.append('    </keyMapSet>')
    lines.append('</keyboard>')
    lines.append('')
    return "\n".join(lines)


def build_bundle(xml_content: str):
    bundle_dir = WORKSPACE / BUNDLE_NAME
    if bundle_dir.exists():
        shutil.rmtree(bundle_dir)

    contents_dir = bundle_dir / "Contents"
    resources_dir = contents_dir / "Resources"
    resources_dir.mkdir(parents=True, exist_ok=True)

    # Write .keylayout
    keylayout_path = resources_dir / LAYOUT_FILE
    keylayout_path.write_text(xml_content, encoding="utf-8")

    # Copy or generate .icns icon matching .keylayout basename
    icon_src = WORKSPACE / "OzbekchaKirillQ.icns"
    if not icon_src.exists():
        from generate_icon import generate_icon
        generate_icon(icon_src, WORKSPACE / "icon.png")
    shutil.copy2(icon_src, resources_dir / "OzbekchaKirillQ.icns")

    # Write Info.plist
    info_plist = {
        "CFBundleDevelopmentRegion": "uz",
        "CFBundleDisplayName": LAYOUT_NAME,
        "CFBundleIdentifier": BUNDLE_ID,
        "CFBundleInfoDictionaryVersion": "6.0",
        "CFBundleName": LAYOUT_NAME,
        "CFBundlePackageType": "BNDL",
        "CFBundleShortVersionString": "1.0.0",
        "CFBundleVersion": "1.0.0",
        f"KLInfo_{LAYOUT_NAME}": {
            "TISInputSourceID": TIS_INPUT_SOURCE_ID,
            "TISIntendedLanguage": "uz-Cyrl",
        },
    }
    with open(contents_dir / "Info.plist", "wb") as f:
        plistlib.dump(info_plist, f, sort_keys=True)

    # Localized names
    localizations = {
        "uz": "Oʻzbekcha Kirill Q",
        "en": "Uzbek Cyrillic Q",
        "tr": "Özbekçe Kiril Q",
        "ru": "Узбекская Кириллица Q",
    }
    for lang, loc_name in localizations.items():
        lproj = resources_dir / f"{lang}.lproj"
        lproj.mkdir(exist_ok=True)
        (lproj / "InfoPlist.strings").write_text(
            f'"{LAYOUT_NAME}" = "{loc_name}";\n',
            encoding="utf-8",
        )

    # Also write a standalone copy of the .keylayout in workspace root for easy inspection
    (WORKSPACE / LAYOUT_FILE).write_text(xml_content, encoding="utf-8")
    return bundle_dir, keylayout_path


def main():
    uchr_data = dump_turkish_qwerty_pc_uchr()
    base_keymaps, actions, _terminators = parse_uchr(uchr_data)

    cyrl_keymaps = build_cyrillic_keymaps(base_keymaps, actions)
    xml_content = render_keylayout_xml(cyrl_keymaps)
    bundle_dir, keylayout_path = build_bundle(xml_content)

    subprocess.run(["plutil", "-lint", str(bundle_dir / "Contents" / "Info.plist")], check=True)

    xml_10 = xml_content.replace('version="1.1"', 'version="1.0"', 1)
    xml_10 = re.sub(r"&#x00(?:0[1-8BCEF]|1[0-9A-F]);", "X", xml_10)
    with tempfile.NamedTemporaryFile("w", suffix=".keylayout", encoding="utf-8", delete=False) as tmp:
        tmp.write(xml_10)
        tmp_xml = tmp.name
    try:
        subprocess.run(["xmllint", "--valid", "--noout", tmp_xml], check=True)
    finally:
        os.unlink(tmp_xml)
    print(f"DTD validation passed: {keylayout_path}")
    print(f"Built bundle: {bundle_dir}")


if __name__ == "__main__":
    main()
