"""Genera los datos de habilidades por clase a partir de las tablas del juego (wago.tools, producto wowf).

Uso:
    python tools/build_spells.py             # última build publicada
    python tools/build_spells.py 1.60.1.71427

Escribe Data/Spells.lua (independiente del idioma) y Data/SpellNames_<idioma>.lua.
Formato de cada habilidad: {spellID, icono, línea de habilidad, tipo}; tipo 0 = habilidad, 1 = runa,
2 = talento. La línea permite separar después las especializaciones.
"""
import csv
import io
import re
import sys

import check_catalog as cc

LOCALES = ("enUS", "esES", "esMX")
CLASSES = {"WARRIOR": 1, "PALADIN": 2, "HUNTER": 4, "ROGUE": 8, "PRIEST": 16,
           "SHAMAN": 64, "MAGE": 128, "WARLOCK": 256, "DRUID": 1024}
CLASS_SKILL_CATEGORY = "7"
ENGRAVING_LINE = "2851"
INTERNAL = re.compile(r"\((DND|DNT|NYI|Test|Passive\d*)\)|\bDEPRECATED\b|^zz", re.I)
NO_ICON = 134400


def table(build, name, locale="enUS"):
    url = "https://wago.tools/db2/%s/csv?build=%s&locale=%s" % (name, build, locale)
    rows = list(csv.DictReader(io.StringIO(cc.fetch(url).decode("utf-8-sig"))))
    if not rows:
        sys.exit("La tabla %s (%s) ha llegado vacía." % (name, locale))
    return rows


def collect(build, catalog):
    names = {int(r["ID"]): r["Name_lang"] for r in table(build, "SpellName")}
    icons = {int(r["SpellID"]): int(r["SpellIconFileDataID"]) for r in table(build, "SpellMisc")}
    by_name = {}
    for spell, name in names.items():
        by_name.setdefault(name, []).append(spell)

    def usable(spell):
        name, icon = names.get(spell), icons.get(spell, 0)
        return bool(name) and not INTERNAL.search(name) and icon != NO_ICON and icon in catalog

    class_lines = {r["ID"] for r in table(build, "SkillLine") if r["CategoryID"] == CLASS_SKILL_CATEGORY}
    line_mask = {}
    for r in table(build, "SkillRaceClassInfo"):
        line_mask.setdefault(r["SkillID"], int(r["ClassMask"]))

    found = []  # (máscara, spellID, línea, tipo)
    for r in table(build, "SkillLineAbility"):
        line, spell = r["SkillLine"], int(r["Spell"])
        if line not in class_lines:
            continue
        mask = int(r["ClassMask"]) or line_mask.get(line, 0)
        if line != ENGRAVING_LINE:
            found.append((mask, spell, int(line), 0))
            continue
        # El grabado usa el icono del objeto: el de la habilidad que otorga es el que se busca.
        ability = names.get(spell, "").split(" - ", 1)[-1]
        granted = [s for s in by_name.get(ability, []) if s != spell and usable(s)]
        for s in granted or [spell]:
            found.append((mask, s, int(line), 1))

    tabs = {r["ID"]: int(r["ClassMask"]) for r in table(build, "TalentTab")}
    for r in table(build, "Talent"):
        found.append((tabs.get(r["TabID"], 0), int(r["SpellRank_0"]), 0, 2))

    data = {}
    for token, bit in CLASSES.items():
        seen, spells = set(), []
        # Con el mismo nombre e icono (rangos) queda la habilidad normal de menor ID.
        for mask, spell, line, kind in sorted(found, key=lambda f: (f[3] == 2, f[3], f[1])):
            if mask > 0 and mask & bit and usable(spell):
                key = (names[spell], icons[spell])
                if key not in seen:
                    seen.add(key)
                    spells.append((spell, icons[spell], line, kind))
        data[token] = sorted(spells)
    return data


def write(path, text):
    path.write_text("-- Generado por tools/build_spells.py. No editar a mano.\n" + text,
                    encoding="utf-8", newline="\n")


def lua_string(text):
    return '"%s"' % text.replace("\\", "\\\\").replace('"', '\\"')


def main(build):
    catalog = cc.current_catalog()
    data = collect(build, catalog)
    out = ["local _, BI = ...", "BI.ClassSpells = {"]
    for token, spells in data.items():
        out.append("%s = {" % token)
        out.extend("{%d,%d,%d,%d}," % s for s in spells)
        out.append("},")
        print(token, "habilidades:", len(spells), "| iconos:", len({s[1] for s in spells}))
    write(cc.ROOT / "Data" / "Spells.lua", "\n".join(out + ["}"]) + "\n")

    used = sorted({s[0] for spells in data.values() for s in spells})
    for locale in LOCALES:
        names = {int(r["ID"]): r["Name_lang"] for r in table(build, "SpellName", locale)}
        head = ["local _, BI = ..."]
        if locale != "enUS":
            # enUS se carga siempre porque es el respaldo de los demás idiomas.
            head.append('if not GetLocale or GetLocale() ~= "%s" then return end' % locale)
        head.append("BI.SpellNames = BI.SpellNames or {}")
        head.append("BI.SpellNames.%s = {" % locale)
        rows = ["[%d]=%s," % (s, lua_string(names[s])) for s in used if names.get(s)]
        write(cc.ROOT / "Data" / ("SpellNames_%s.lua" % locale), "\n".join(head + rows + ["}"]) + "\n")
    print("build", build, "| nombres:", len(used))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else cc.latest_build())
