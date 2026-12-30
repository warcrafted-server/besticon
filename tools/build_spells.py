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

LOCALES = ("enUS", "esES", "esMX", "deDE")
CLASSES = {"WARRIOR": 1, "PALADIN": 2, "HUNTER": 4, "ROGUE": 8, "PRIEST": 16,
           "SHAMAN": 64, "MAGE": 128, "WARLOCK": 256, "DRUID": 1024}
CLASS_SKILL_CATEGORY = "7"
ENGRAVING_LINE = "2851"
INTERNAL = re.compile(r"\((DND|DNT|NYI|Test|Passive\d*)\)|\bDEPRECATED\b|^zz", re.I)
NO_ICON = 134400
# Líneas de habilidad de los filtros que no dependen de la clase.
GROUPS = {
    "racials": ("754", "101", "126", "753", "2980", "125", "220", "124", "733"),
    "professions": ("171", "164", "333", "202", "182", "165", "186", "393", "197",
                    "185", "129", "356", "40"),
}
# Árboles de talentos cuyo nombre no coincide con el de su línea de habilidad.
TAB_LINE_NAMES = {"Shadow": "Shadow Magic", "Elemental": "Elemental Combat"}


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

    class_lines = {r["ID"]: r["DisplayName_lang"] for r in table(build, "SkillLine")
                   if r["CategoryID"] == CLASS_SKILL_CATEGORY}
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

    # Cada árbol de talentos es una especialización: se identifica con su línea de habilidad.
    tabs, specs = {}, {}
    for r in sorted(table(build, "TalentTab"), key=lambda r: int(r["OrderIndex"])):
        mask = int(r["ClassMask"])
        wanted = TAB_LINE_NAMES.get(r["Name_lang"], r["Name_lang"])
        lines = {line for m, _, line, _ in found if m & mask and class_lines.get(str(line)) == wanted}
        if len(lines) != 1:
            sys.exit("No se localiza la línea de la especialización %s." % r["Name_lang"])
        line = lines.pop()
        tabs[r["ID"]] = (mask, line)
        for token, bit in CLASSES.items():
            if mask & bit:
                specs.setdefault(token, []).append(line)
    for r in table(build, "Talent"):
        mask, line = tabs.get(r["TabID"], (0, 0))
        found.append((mask, int(r["SpellRank_0"]), line, 2))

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
    skill_names = {r["ID"]: r["DisplayName_lang"] for r in table(build, "SkillLine")}
    abilities = table(build, "SkillLineAbility")
    groups = {}
    for group, lines in GROUPS.items():
        entries = []
        for line in lines:
            spells = sorted(int(r["Spell"]) for r in abilities if r["SkillLine"] == line)
            # Las recetas repiten icono: se guarda una por icono, mejor la que se llama como la línea.
            spells.sort(key=lambda s: names.get(s) != skill_names.get(line))
            seen = set()
            for spell in filter(usable, spells):
                if icons[spell] not in seen:
                    seen.add(icons[spell])
                    entries.append((spell, icons[spell], int(line), 0))
        groups[group] = entries
    return data, specs, groups


def write(path, text):
    path.write_text("-- Generado por tools/build_spells.py. No editar a mano.\n" + text,
                    encoding="utf-8", newline="\n")


def lua_string(text):
    return '"%s"' % text.replace("\\", "\\\\").replace('"', '\\"')


def main(build):
    catalog = cc.current_catalog()
    data, specs, groups = collect(build, catalog)
    out = ["local _, BI = ...", "BI.ClassSpells = {"]
    for token, spells in data.items():
        out.append("%s = {" % token)
        out.extend("{%d,%d,%d,%d}," % s for s in spells)
        out.append("},")
        print(token, "habilidades:", len(spells), "| iconos:", len({s[1] for s in spells}))
    out.append("}")
    # Líneas de las especializaciones de cada clase, en el orden de sus árboles de talentos.
    out.append("BI.ClassSpecs = {")
    out.extend("%s = {%s}," % (t, ",".join(map(str, specs[t]))) for t in CLASSES)
    out.append("}")
    out.append("BI.SkillGroups = {")
    for group, entries in groups.items():
        out.append("%s = {" % group)
        out.extend("{%d,%d,%d,%d}," % e for e in entries)
        out.append("},")
        print(group, "habilidades:", len(entries), "| iconos:", len({e[1] for e in entries}))
    out.append("}")
    out.append("BI.GroupLines = {")
    out.extend("%s = {%s}," % (g, ",".join(GROUPS[g])) for g in groups)
    write(cc.ROOT / "Data" / "Spells.lua", "\n".join(out + ["}"]) + "\n")

    used = sorted({s[0] for spells in [*data.values(), *groups.values()] for s in spells})
    spec_lines = {str(line) for lines in [*specs.values(), *GROUPS.values()] for line in lines}
    for locale in LOCALES:
        names = {int(r["ID"]): r["Name_lang"] for r in table(build, "SpellName", locale)}
        head = ["local _, BI = ..."]
        # enUS y esES se cargan siempre: se puede elegir el idioma y la búsqueda vale en los dos. Con esMX, sus nombres hacen de español.
        if locale == "esES":
            head.append('if GetLocale and GetLocale() == "esMX" then return end')
        elif locale != "enUS":
            head.append('if not GetLocale or GetLocale() ~= "%s" then return end' % locale)
        head.append("BI.SpellNames = BI.SpellNames or {}")
        head.append("BI.SpellNames.%s = {" % locale)
        rows = ["[%d]=%s," % (s, lua_string(names[s])) for s in used if names.get(s)]
        lines = {r["ID"]: r["DisplayName_lang"] for r in table(build, "SkillLine", locale)}
        rows += ["}", "BI.SpecNames = BI.SpecNames or {}", "BI.SpecNames.%s = {" % locale]
        rows += ["[%s]=%s," % (i, lua_string(lines[i])) for i in sorted(spec_lines, key=int)]
        write(cc.ROOT / "Data" / ("SpellNames_%s.lua" % locale), "\n".join(head + rows + ["}"]) + "\n")
    print("build", build, "| nombres:", len(used))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else cc.latest_build())
