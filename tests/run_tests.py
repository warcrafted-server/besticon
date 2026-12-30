"""Tests del catálogo, índice y búsqueda de BestIcon fuera del cliente."""

import sys
import time
from pathlib import Path

from lupa.lua51 import LuaRuntime

ROOT = Path(__file__).resolve().parent.parent
ADDON = ROOT
LOCALE = sys.argv[1] if len(sys.argv) > 1 else "enUS"

lua = LuaRuntime(unpack_returned_tuples=True)
lua.execute("""
BI = {}
CURRENT_LOCALE = "enUS"
UISpecialFrames = {}
SlashCmdList = {}
function GetLocale() return CURRENT_LOCALE end
function CreateFrame(...)
    return {
        RegisterEvent = function() end,
        SetScript = function() end,
        Hide = function() end,
        Show = function() end,
        IsShown = function() return false end,
        SetSize = function() end,
        SetClampedToScreen = function() end,
        SetMovable = function() end,
        EnableMouse = function() end,
        RegisterForDrag = function() end,
        CreateFontString = function() return { SetPoint = function() end, SetText = function() end } end,
        StartMoving = function() end,
        StopMovingOrSizing = function() end,
        GetPoint = function() return "CENTER", nil, "CENTER", 0, 0 end,
        ClearAllPoints = function() end,
        SetPoint = function() end,
    }
end
C_Timer = {}
""")
lua.globals().CURRENT_LOCALE = LOCALE

BI = lua.globals().BI
loader = lua.eval("function(source, name) local chunk, err = loadstring(source, name); if not chunk then error(err) end; return chunk end")


def load_toc():
    files = []
    for line in (ADDON / "BestIcon.toc").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("##") or line.startswith("UI/"):
            continue
        files.append(line)
    for relative in files:
        path = ADDON / relative
        chunk = loader(path.read_text(encoding="utf-8"), relative)
        chunk("BestIcon", BI)
    return files


def to_list(value):
    return [value[i] for i in range(1, len(value) + 1)]


def name_of(position):
    result = BI.DB.Get(position)
    return result[1] if isinstance(result, tuple) else result


def names_of(positions):
    return {name_of(position) for position in positions}


def id_of(position):
    result = BI.DB.Get(position)
    return result[0] if isinstance(result, tuple) else result


failures = []


def check(condition, label):
    if condition:
        print("  OK   " + label)
    else:
        print("  FAIL " + label)
        failures.append(label)


def main():
    started = time.perf_counter()
    files = load_toc()
    print("TOC: %d archivos cargados (sin UI/)" % len(files))

    print("(a) normalizacion")
    check(BI.Normalize("HOGUERAS") == "hogueras", "Normalize minusculas")
    check(BI.Normalize("Poción") == "pocion", "Normalize tildes")
    check(BI.Normalize("Pingüino") == "pinguino", "Normalize dieresis")
    check(BI.Normalize("ÁÉÍÓÚÜÑÇ") == "aeiouunc", "Normalize mayusculas acentuadas")
    check(BI.Stem("hogueras") == "hoguera", "Stem hogueras")
    check(BI.Stem("pociones") == "pocion", "Stem pociones")
    check(BI.Stem("bolsas") == "bolsa", "Stem bolsas")
    check(BI.Stem("totems") == "totem", "Stem totems")
    check(to_list(BI.Words("¡Hogueras, FOGATA!_camp")) == ["hoguera", "fogata", "camp"], "Words")

    print("(b) catalogo")
    check(BI.DB.Count() == 27714, "Count == 27714")
    by_id = BI.DB.GetByID(7808148)
    check(by_id[1] == "INV_Camelot_Camping_WelcomingCampfire", "GetByID nombre")
    check(BI.DB.Path(7808148) == "Interface\\ICONS\\INV_Camelot_Camping_WelcomingCampfire", "Path")
    first_id, first_name = BI.DB.Get(1)
    check(first_id is not None and first_name is not None, "Get(1)")

    print("(b2) indice")
    build_started = time.perf_counter()
    BI.Index.BuildSync()
    build_elapsed = time.perf_counter() - build_started
    check(BI.Index.IsReady(), "IsReady")
    print("       BuildSync: %.3f s, tokens: %d, alias: %d" % (
        build_elapsed, len(BI.Index.TokenKeys()), len(BI.Index.AliasKeys())))

    print("(c) campamento")
    required = {
        "INV_Camelot_Camping_CampfireNearby",
        "INV_Camelot_Camping_WelcomingCampfire",
    }
    for query in ("hoguera", "Hogueras", "campfire", "fogata"):
        names = names_of(to_list(BI.Search.Run(query)))
        check(required <= names, "%r incluye los dos Campfire" % query)
    for query in ("camp", "campamento"):
        names = names_of(to_list(BI.Search.Run(query)))
        check("INV_Camelot_Camping_CampBenefits" in names, "%r incluye CampBenefits" % query)

    print("(c2) conceptos")
    concept_tokens = {
        "gracias": "gift", "thanks": "gift", "ayuda": "bandage", "help": "bandage",
        "fiesta": "cake", "party": "cake", "brindis": "beer", "victoria": "trophy",
        "muerte": "skull", "bienvenida": "campfire",
    }
    for query, token in concept_tokens.items():
        names = [n.lower() for n in names_of(to_list(BI.Search.Run(query)))]
        check(len(names) > 0, "concepto %r da resultados" % query)
        check(any(token in n for n in names), "concepto %r incluye iconos con %r" % (query, token))
    # «gracias» encuentra además las habilidades «Gracia de…».
    check(set(to_list(BI.Search.Run("gracias"))) >= set(to_list(BI.Search.Run("thanks"))), "gracias incluye lo de thanks")

    print("(d) pares EN/ES")
    pairs = [
        ("campfire", "hoguera"), ("fish", "pescado"), ("food", "comida"),
        ("totem", "totem"), ("lightning", "rayo"), ("storm", "tormenta"),
        ("sword", "espada"), ("shield", "escudo"), ("cooking", "cocina"),
        ("fishing", "pesca"), ("bedroll", "saco de dormir"), ("fire", "fuego"),
        ("potion", "pocion"), ("herb", "hierba"), ("gem", "gema"),
        ("bag", "bolsa"), ("mount", "montura"), ("dragon", "dragon"),
        ("skull", "calavera"), ("scroll", "pergamino"), ("key", "llave"),
        ("bear", "oso"), ("wolf", "lobo"), ("ring", "anillo"),
        ("cape", "capa"), ("helm", "yelmo"), ("glove", "guantes"),
        ("belt", "cinturon"), ("shoulder", "hombreras"), ("armor", "armadura"),
        ("axe", "hacha"), ("bow", "arco"), ("staff", "baston"),
        ("wand", "varita"), ("dagger", "daga"), ("mace", "maza"),
        ("hammer", "martillo"), ("arrow", "flecha"), ("book", "libro"),
        ("coin", "moneda"), ("tent", "tienda"), ("water", "agua"),
        ("ice", "hielo"),
    ]
    pair_failures = []
    warnings = []
    for en, es in pairs:
        en_positions = set(to_list(BI.Search.Run(en)))
        es_positions = set(to_list(BI.Search.Run(es)))
        exact_table = BI.Index.TokenPostings(en)
        exact = set(to_list(exact_table)) if exact_table is not None else set()
        union = en_positions | es_positions
        diff = en_positions ^ es_positions
        missing_en = exact - en_positions
        missing_es = exact - es_positions
        ratio = (len(diff) / len(union)) if union else 1.0
        if not en_positions or not es_positions:
            check(False, "%s / %s (resultado vacio)" % (en, es))
            pair_failures.append("%s/%s: resultado vacio" % (en, es))
            continue
        ok = not missing_en and not missing_es and ratio <= 0.30
        if ok:
            print("  OK   %s / %s" % (en, es))
        else:
            message = (
                "%s/%s: en=%d es=%d exact=%d diff=%.0f%% missing_en=%d missing_es=%d"
                % (en, es, len(en_positions), len(es_positions), len(exact),
                   ratio * 100, len(missing_en), len(missing_es))
            )
            print("  WARN " + message)
            warnings.append(message)
    if pair_failures:
        print("       Fallos de pares:")
        for line in pair_failures:
            print("       - " + line)
    if warnings:
        print("       Avisos de pares (diferencia > 30%% o falta un token exacto):")
        for line in warnings:
            print("       - " + line)

    print("(e) ID y ruta")
    numeric = to_list(BI.Search.Run("7808148"))
    check(bool(numeric) and name_of(numeric[0]) == "INV_Camelot_Camping_WelcomingCampfire",
          "busqueda por ID exacto")
    prefix = to_list(BI.Search.Run("78081"))
    check(bool(prefix) and all(str(id_of(p)).startswith("78081") for p in prefix),
          "busqueda por prefijo de ID")
    path = to_list(BI.Search.Run("Interface\\ICONS\\INV_Camelot_Camping_WelcomingCampfire"))
    check(bool(path) and name_of(path[0]) == "INV_Camelot_Camping_WelcomingCampfire",
          "busqueda por ruta")

    print("(f) categoria")
    camps = to_list(BI.Search.Run("camp", "camps"))
    check(bool(camps) and all(BI.Index.InCategory("camps", p) for p in camps),
          "filtro camps")
    all_camps = to_list(BI.Search.Run("", "camps"))
    check(bool(all_camps) and all(BI.Index.InCategory("camps", p) for p in all_camps),
          "categoria con consulta vacia")
    camp_benefits = None
    for position in to_list(BI.Search.Run("camp")):
        if name_of(position) == "INV_Camelot_Camping_CampBenefits":
            camp_benefits = position
            break
    check(camp_benefits is not None, "CampBenefits encontrado")
    if camp_benefits is not None:
        check("camps" in to_list(BI.Index.CategoriesOf(camp_benefits)),
              "CategoriesOf incluye camps")

    print("(g) rendimiento")
    queries = ["camp", "fire", "sword", "fish", "hoguera", "pocion", "dragon",
               "agua", "tela", "mount", "staff", "calavera", "oro", "wolf",
               "comida", "ice", "llave", "cooking", "shield", "anillo"]
    search_started = time.perf_counter()
    for i in range(200):
        BI.Search.Run(queries[i % len(queries)])
    elapsed = time.perf_counter() - search_started
    check(elapsed < 2.0, "200 busquedas en %.3f s (< 2 s)" % elapsed)

    print("(h) cadenas visibles")
    localized = True
    for i in range(1, len(BI.Categories) + 1):
        key = BI.Categories[i].key
        value = BI.L["cat_" + key]
        if value == "cat_" + key or not value:
            localized = False
    check(localized, "categorias localizadas en BI.L")
    logic = ["Core/DB.lua", "Search/Normalize.lua", "Search/Index.lua",
             "Search/Search.lua", "Data/Categories.lua"]
    visible = False
    for relative in logic:
        text = (ADDON / relative).read_text(encoding="utf-8")
        if "print(" in text:
            visible = True
    check(not visible, "sin print() en la logica")

    print("(i) compilacion UI y TOC")
    for path in sorted((ADDON / "UI").glob("*.lua")):
        relative = "UI/" + path.name
        try:
            loader(path.read_text(encoding="utf-8"), relative)
            check(True, relative)
        except Exception as error:
            check(False, "%s: %s" % (relative, error))
    toc = [line.strip() for line in (ADDON / "BestIcon.toc").read_text(encoding="utf-8").splitlines()]
    check("UI/Main.lua" in toc and "UI/Grid.lua" in toc and "UI/Info.lua" in toc,
          "TOC incluye Main, Grid e Info")
    if "UI/Main.lua" in toc and "UI/Grid.lua" in toc and "UI/Info.lua" in toc:
        check(toc.index("UI/Main.lua") < toc.index("UI/Grid.lua") < toc.index("UI/Info.lua"),
              "orden Main, Grid, Info")

    print("(j) macros")
    try:
        loader((ADDON / "Macros" / "Macros.lua").read_text(encoding="utf-8"), "Macros/Macros.lua")
        check(True, "compila Macros/Macros.lua")
    except Exception as error:
        check(False, "Macros/Macros.lua: %s" % error)
    check("Macros/Macros.lua" in toc, "TOC incluye Macros/Macros.lua")
    if "Macros/Macros.lua" in toc and "UI/Main.lua" in toc:
        check(toc.index("Macros/Macros.lua") < toc.index("UI/Main.lua"),
              "Macros antes de UI/Main")

    lua.execute("""
function TestPopup()
    local popup = { shown = true, icons = {7808148, 42}, confirmCalls = 0, selected = nil }
    function popup:IsShown() return self.shown end
    function popup:GetIndexOfIcon(id)
        for i, value in ipairs(self.icons) do
            if value == id then return i end
        end
    end
    function popup:GetSelectedIndex() return self.selected end
    function popup:SetSelectedIconText() self.textSet = true end
    function popup:ConfirmIcon() self.confirmCalls = self.confirmCalls + 1 end
    popup.IconSelector = {}
    function popup.IconSelector:SetSelectedIndex(index)
        self.selectedIndex = index
        popup.selected = index
    end
    function popup.IconSelector:ScrollToSelectedIndex() popup.scrolled = true end
    return popup
end
""")
    popup = lua.eval("TestPopup()")
    lua.globals().MacroPopupFrame = popup
    check(BI.Macros.Apply(7808148) == "applied", "estado applied")
    check(popup.selected == 1, "indice seleccionado")
    check(popup.confirmCalls == 0, "ConfirmIcon no llamado")

    check(BI.Macros.Apply(999999) == "notInList", "estado notInList")
    popup.shown = False
    check(BI.Macros.Apply(7808148) == "noPopup", "estado noPopup")
    popup.shown = True
    popup.IconSelector = None
    check(BI.Macros.Apply(7808148) == "unavailable", "estado unavailable sin IconSelector")

    broken = lua.eval("TestPopup()")
    lua.globals().MacroPopupFrame = broken
    lua.execute('MacroPopupFrame.IconSelector.SetSelectedIndex = function() error("boom") end')
    check(BI.Macros.Apply(7808148) == "unavailable", "estado unavailable con error")
    check(broken.confirmCalls == 0, "ConfirmIcon sigue sin llamarse")

    lua.execute("function InCombatLockdown() return true end")
    check(BI.Macros.Apply(42) == "unavailable", "estado unavailable en combate")
    lua.execute("function InCombatLockdown() return false end")
    lua.globals().MacroPopupFrame = None
    check(BI.Macros.Apply(7808148) == "noPopup", "estado noPopup sin popup")
    lua.globals().InCombatLockdown = None

    print("(k) favoritos, historial y pestañas")
    for relative in ("Features/Favorites.lua", "Features/History.lua", "Features/Results.lua"):
        try:
            loader((ADDON / relative).read_text(encoding="utf-8"), relative)
            check(True, "compila " + relative)
        except Exception as error:
            check(False, "%s: %s" % (relative, error))
    check("Features/Favorites.lua" in toc and "Features/History.lua" in toc
          and "Features/Results.lua" in toc, "TOC incluye Features")
    if "Features/Results.lua" in toc and "UI/Main.lua" in toc:
        check(toc.index("Features/Results.lua") < toc.index("UI/Main.lua"),
              "Features antes de UI/Main")

    lua.execute("BestIconDB = {}")
    BI.Config.Init()
    saved = lua.globals().BestIconDB
    check(BI.Config.Get("activeTab") == 1, "activeTab por defecto")

    lua.execute('BestIconDB.favorites = {7808148, "basura", 7808148, 42}')
    check(to_list(BI.Favorites.List()) == [7808148, 42], "favoritos ignora basura y duplicados")
    lua.execute("BestIconDB.favorites = {}")
    BI.Favorites.Add(7808147)
    BI.Favorites.Add(7808148)
    check(to_list(BI.Favorites.List()) == [7808148, 7808147], "favoritos mas reciente primero")
    check(BI.Favorites.IsFavorite(7808148), "IsFavorite")
    check(not BI.Favorites.IsFavorite(999999), "IsFavorite falso")
    BI.Favorites.Remove(7808148)
    check(to_list(BI.Favorites.List()) == [7808147], "Remove")
    check(BI.Favorites.Toggle(7808147) == False, "Toggle quita")
    check(BI.Favorites.Toggle(7808147) == True, "Toggle anade")
    check(to_list(BI.Favorites.List()) == [7808147], "Toggle estado final")
    check(len(saved.favorites) == 1 and saved.favorites[1] == 7808147,
          "favoritos persistidos al cambiar")

    lua.execute("BestIconDB.history = {}")
    for value in range(1, 46):
        BI.History.Add(value)
    history = to_list(BI.History.List())
    check(len(history) == 40, "historial maximo 40")
    check(history[0] == 45 and history[-1] == 6, "historial mas reciente primero")
    BI.History.Add(45)
    check(to_list(BI.History.List())[0] == 45 and len(to_list(BI.History.List())) == 40,
          "historial sin duplicados")
    BI.History.Clear()
    check(to_list(BI.History.List()) == [], "historial Clear")
    check(len(saved.history) == 0, "historial persistido al limpiar")

    BI.Favorites.Add(7808148)
    BI.Favorites.Add(7808147)
    favorites_order = [id_of(p) for p in to_list(BI.UI.BuildResults(2, "", None))]
    check(favorites_order == [7808147, 7808148], "favoritos vacio respeta orden")
    favorites_search = to_list(BI.UI.BuildResults(2, "campfire", None))
    check({id_of(p) for p in favorites_search} == {7808147, 7808148},
          "favoritos con consulta solo devuelve favoritos")
    check(len(BI.UI.BuildResults(1, "", None)) == BI.DB.Count(), "Todos devuelve catalogo")
    BI.Favorites.Remove(7808148)
    BI.Favorites.Remove(7808147)
    check(to_list(BI.UI.BuildResults(2, "", None)) == [], "favoritos vacio sin datos")

    BI.History.Add(7808148)
    BI.History.Add(7808147)
    check([id_of(p) for p in to_list(BI.UI.BuildResults(3, "", None))] == [7808147, 7808148],
          "historial vacio respeta orden")
    history_search = to_list(BI.UI.BuildResults(3, "campfire", None))
    check({id_of(p) for p in history_search} == {7808147, 7808148},
          "historial con consulta solo devuelve historial")

    print("(l) clases y habilidades")
    order = to_list(BI.Classes.Order)
    check(order == ["WARRIOR", "PALADIN", "HUNTER", "ROGUE", "PRIEST",
                    "SHAMAN", "MAGE", "WARLOCK", "DRUID"],
          "orden de las 9 clases")
    icon_set = lua.eval("function(key) local out = {}; for id in pairs(BI.Classes.IconSet(key)) do out[#out + 1] = id end; return out end")
    rogue_ids = set(to_list(icon_set("ROGUE")))
    check(len(rogue_ids) > 0 and 136189 in rogue_ids, "conjunto de iconos de ROGUE incluye 136189")
    check(lua.eval("BI.Classes.IconSet('ROGUE') == BI.Classes.IconSet('ROGUE')"),
          "conjunto de iconos cacheado")

    lua.execute('CURRENT_LOCALE = "esES"')
    loader((ADDON / "Data" / "SpellNames_esES.lua").read_text(encoding="utf-8"),
           "Data/SpellNames_esES.lua")("BestIcon", BI)
    lua.execute("CURRENT_LOCALE = %r" % LOCALE)
    saved_locale = BI.locale
    BI.locale = "enUS"
    en_abilities = to_list(BI.Classes.AbilitiesFor(136189, "ROGUE"))
    check("Sinister Strike (Rogue)" in en_abilities,
          "enUS: habilidad de 136189 incluye Sinister Strike (Rogue)")
    check(all("(Priest)" not in text for text in en_abilities),
          "AbilitiesFor con clase solo devuelve esa clase")
    check(en_abilities.index("Efficient Strikes (Rogue)") < en_abilities.index("Main Gauche (Rogue)"),
          "habilidades antes que runas")
    all_abilities = to_list(BI.Classes.AbilitiesFor(136189))
    check("Feedback (Priest)" in all_abilities
          and all_abilities.index("Feedback (Priest)") < all_abilities.index("Main Gauche (Rogue)"),
          "sin clase incluye otras clases y habilidades antes que runas")

    BI.locale = "esES"
    es_abilities = to_list(BI.Classes.AbilitiesFor(136189, "ROGUE"))
    check("Golpe siniestro (Pícaro)" in es_abilities,
          "esES: habilidad de 136189 incluye Golpe siniestro (Pícaro)")
    BI.locale = "esMX"
    check(BI.L["classAll"] == "Todas las clases" and BI.L["class_ROGUE"] == "Pícaro"
          and BI.L["infoAbilities"] == "Habilidades",
          "esES registra también la tabla como esMX")
    BI.locale = saved_locale

    print("(m) filtro de clase")
    rogue_results = to_list(BI.UI.BuildResults(1, "", None, "ROGUE"))
    rogue_result_ids = [id_of(p) for p in rogue_results]
    check(len(rogue_results) > 0 and all(i in rogue_ids for i in rogue_result_ids),
          "ROGUE con consulta vacia solo devuelve iconos de ROGUE")
    check(136189 in rogue_result_ids, "ROGUE con consulta vacia incluye 136189")

    base_text = to_list(BI.UI.BuildResults(1, "rogue", None, None))
    expected_text = [p for p in base_text if id_of(p) in rogue_ids]
    actual_text = to_list(BI.UI.BuildResults(1, "rogue", None, "ROGUE"))
    check(len(actual_text) > 0 and actual_text == expected_text,
          "texto + clase se combinan")
    base_all = to_list(BI.UI.BuildResults(1, "shadow", "magic", None))
    check(base_all == to_list(BI.Search.Run("shadow", "magic")),
          "sin clase el resultado es identico al anterior")
    expected_triple = [p for p in base_all if id_of(p) in rogue_ids]
    actual_triple = to_list(BI.UI.BuildResults(1, "shadow", "magic", "ROGUE"))
    check(len(actual_triple) > 0 and actual_triple == expected_triple,
          "categoria + texto + clase se combinan conservando el orden")

    lua.execute("BestIconDB.favorites = {}")
    BI.Favorites.Add(136189)
    BI.Favorites.Add(7808148)
    fav_rogue = [id_of(p) for p in to_list(BI.UI.BuildResults(2, "", None, "ROGUE"))]
    check(fav_rogue == [136189], "pestana Favoritos aplica el filtro de clase")
    BI.History.Clear()
    BI.History.Add(7808148)
    BI.History.Add(136189)
    hist_rogue = [id_of(p) for p in to_list(BI.UI.BuildResults(3, "", None, "ROGUE"))]
    check(hist_rogue == [136189], "pestana Historial aplica el filtro de clase")

    print("(m2) especializaciones")
    spec_set_fn = lua.eval("function(key, line) local out = {}; for id in pairs(BI.Classes.IconSet(key, line)) do out[#out + 1] = id end; return out end")
    combat_ids = set(to_list(spec_set_fn("ROGUE", 38)))
    check(len(combat_ids) > 0 and 136189 in combat_ids and len(combat_ids) < len(rogue_ids),
          "IconSet(ROGUE, 38) es subconjunto de ROGUE e incluye 136189")
    invalid = lua.eval("""(function()
        local set = BI.Classes.IconSet("ROGUE", 38)
        local valid = {}
        for _, entry in ipairs(BI.ClassSpells.ROGUE) do
            if entry[3] == 38 then valid[entry[2]] = true end
        end
        local n = 0
        for id in pairs(set) do
            if not valid[id] then n = n + 1 end
        end
        return n
    end)()""")
    check(invalid == 0, "IconSet(ROGUE, 38) solo contiene lineID 38")
    check(lua.eval("BI.Classes.IconSet('ROGUE', 38) == BI.Classes.IconSet('ROGUE', 38)"),
          "conjunto de especializacion cacheado")
    check(lua.eval("BI.Classes.IconSet('ROGUE', 38) ~= BI.Classes.IconSet('ROGUE')"),
          "cache separada por clase y especializacion")
    combat_results = to_list(BI.UI.BuildResults(1, "", None, "ROGUE", 38))
    combat_result_ids = [id_of(p) for p in combat_results]
    check(len(combat_results) > 0 and all(i in combat_ids for i in combat_result_ids),
          "ROGUE + 38 solo devuelve iconos de la especializacion")
    check(136189 in combat_result_ids, "ROGUE + 38 incluye 136189")
    check(to_list(BI.UI.BuildResults(1, "", None, "ROGUE"))
          == to_list(BI.UI.BuildResults(1, "", None, "ROGUE", None)),
          "sin especializacion el resultado es el de la clase entera")
    expected_spec = "Combate" if LOCALE in ("esES", "esMX") else "Combat"
    expected_whole = "Toda la clase" if LOCALE in ("esES", "esMX") else "Whole class"
    check(BI.Classes.SpecName(38) == expected_spec, "%s: nombre de especializacion 38" % LOCALE)
    check(BI.L["classWhole"] == expected_whole, "%s: classWhole localizado" % LOCALE)

    toc_entries = [line.strip() for line in (ADDON / "BestIcon.toc").read_text(encoding="utf-8").splitlines()]
    check(all(path in toc_entries for path in (
        "Data/SpellNames_enUS.lua", "Data/SpellNames_esES.lua",
        "Data/SpellNames_esMX.lua", "Data/Spells.lua", "Features/Classes.lua")),
        "TOC incluye nombres de hechizo, habilidades y Features/Classes.lua")
    check(toc_entries.index("Data/Categories.lua") < toc_entries.index("Data/Spells.lua"),
          "datos de hechizos despues de Categories")
    check(toc_entries.index("Features/Classes.lua") < toc_entries.index("Features/Results.lua"),
          "Features/Classes antes de Features/Results")

    print("(n) busqueda por habilidad y clase")
    def ids_for(query):
        return [id_of(p) for p in to_list(BI.Search.Run(query))]

    sinister = ids_for("sinister strike")
    check(bool(sinister) and sinister[0] == 136189,
          "enUS 'sinister strike' devuelve 136189 primero")
    check(rogue_ids <= set(ids_for("rogue")), "enUS 'rogue' incluye todos los iconos de ROGUE")
    check(136189 in set(ids_for("rogue sinister")), "enUS 'rogue sinister' incluye 136189")

    BI.locale = "esES"
    BI.Index.BuildSync()
    for query in ("golpe siniestro", "sinister strike"):
        found = ids_for(query)
        check(bool(found) and found[0] == 136189, "esES %r devuelve 136189 primero" % query)
    for query in ("rogue", "picaro", "pícaro"):
        check(rogue_ids <= set(ids_for(query)),
              "esES %r incluye todos los iconos de ROGUE" % query)
    check(136189 in set(ids_for("rogue sinister")), "esES 'rogue sinister' incluye 136189")
    BI.locale = saved_locale
    BI.Index.BuildSync()

    print("(n2) alemán")
    check(BI.Normalize("Rüstung Fuß") == "rustung fuss", "Normalize diéresis y eszett")
    if LOCALE != "deDE":
        check(lua.eval("BI.AliasLoaders.deDE ~= nil and next(BI.Aliases.deDE or {}) == nil"),
              "las palabras alemanas no se cargan en otro idioma")
    BI.locale = "deDE"
    BI.Index.Refresh()
    BI.Index.BuildSync()
    check(lua.eval("BI.AliasLoaders.deDE == nil and next(BI.Aliases.deDE) ~= nil"),
          "al elegir alemán se cargan sus palabras")
    for query, word in (("Schwert", "sword"), ("Lagerfeuer", "campfire"), ("Rüstung", "")):
        found = to_list(BI.Search.Run(query))
        check(bool(found) and any(word in name.lower() for name in names_of(found)),
              "deDE %r devuelve iconos" % query)
    check(BI.L["classAll"] != "classAll" and BI.L["classAll"] != "All classes", "textos en alemán")
    BI.locale = saved_locale
    BI.Index.BuildSync()

    print("(o) runas, raciales y profesiones")
    set_ids = lua.eval("""function(key, line)
        local out = {}
        for id in pairs(BI.Classes.IconSet(key, line)) do out[#out + 1] = id end
        return out
    end""")
    def result_ids(*args):
        return [id_of(p) for p in to_list(BI.UI.BuildResults(*args))]

    rogue_runes_ok = lua.eval("""(function()
        local valid = {}
        for _, entry in ipairs(BI.ClassSpells.ROGUE) do
            if entry[2] and tonumber(entry[4]) == 1 then valid[entry[2]] = true end
        end
        local set = BI.Classes.IconSet("ROGUE", "RUNES")
        for id in pairs(set) do
            if not valid[id] then return false end
        end
        for id in pairs(valid) do
            if not set[id] then return false end
        end
        return next(set) ~= nil
    end)()""")
    check(rogue_runes_ok, "ROGUE + RUNES contiene solo entradas kind 1 de ROGUE")
    all_runes_ok = lua.eval("""(function()
        local valid = {}
        for _, token in ipairs(BI.Classes.Order) do
            for _, entry in ipairs(BI.ClassSpells[token]) do
                if entry[2] and tonumber(entry[4]) == 1 then valid[entry[2]] = true end
            end
        end
        local set = BI.Classes.IconSet("RUNES")
        for id in pairs(set) do
            if not valid[id] then return false end
        end
        for id in pairs(valid) do
            if not set[id] then return false end
        end
        return next(set) ~= nil
    end)()""")
    check(all_runes_ok, "RUNES contiene las runas de todas las clases")

    rogue_rune_ids = set(to_list(set_ids("ROGUE", "RUNES")))
    rogue_rune_results = result_ids(1, "", None, "ROGUE", "RUNES")
    check(len(rogue_rune_results) > 0 and set(rogue_rune_results) == rogue_rune_ids,
          "ROGUE + RUNES muestra solo sus runas")
    rune_ids = set(to_list(set_ids("RUNES")))
    rune_results = result_ids(1, "", None, "RUNES")
    check(len(rune_results) > 0 and set(rune_results) == rune_ids,
          "RUNES muestra todas las runas")

    group_ok = lua.eval("""function(groupKey, classKey, line)
        local valid = {}
        for _, entry in ipairs(BI.SkillGroups[groupKey]) do
            if entry[2] and (line == nil or entry[3] == line) then valid[entry[2]] = true end
        end
        local set = BI.Classes.IconSet(classKey, line)
        for id in pairs(set) do
            if not valid[id] then return false end
        end
        for id in pairs(valid) do
            if not set[id] then return false end
        end
        return next(set) ~= nil
    end""")
    racial_lines = to_list(BI.GroupLines.racials)
    racial_line = racial_lines[0]
    check(group_ok("racials", "RACIALS"), "RACIALS contiene todas las raciales")
    check(group_ok("racials", "RACIALS", racial_line), "RACIALS por linea contiene solo esa linea")
    racial_ids = set(to_list(set_ids("RACIALS")))
    racial_line_ids = set(to_list(set_ids("RACIALS", racial_line)))
    check(len(racial_line_ids) > 0 and len(racial_line_ids) < len(racial_ids)
          and set(result_ids(1, "", None, "RACIALS")) == racial_ids
          and set(result_ids(1, "", None, "RACIALS", racial_line)) == racial_line_ids,
          "RACIALS completo y por linea muestran solo sus iconos")
    profession_lines = to_list(BI.GroupLines.professions)
    profession_line = profession_lines[0]
    check(group_ok("professions", "PROFESSIONS"), "PROFESSIONS contiene todas las profesiones")
    check(group_ok("professions", "PROFESSIONS", profession_line),
          "PROFESSIONS por linea contiene solo esa linea")
    profession_ids = set(to_list(set_ids("PROFESSIONS")))
    profession_line_ids = set(to_list(set_ids("PROFESSIONS", profession_line)))
    check(len(profession_line_ids) > 0 and len(profession_line_ids) < len(profession_ids)
          and set(result_ids(1, "", None, "PROFESSIONS")) == profession_ids
          and set(result_ids(1, "", None, "PROFESSIONS", profession_line)) == profession_line_ids,
          "PROFESSIONS completo y por linea muestran solo sus iconos")

    abilities_fn = lua.eval("""function(icon, classKey)
        local out = {}
        for i, text in ipairs(BI.Classes.AbilitiesFor(icon, classKey)) do out[i] = text end
        return out
    end""")
    racial_ability = lua.eval("""(function()
        local entry = BI.SkillGroups.racials[1]
        local names = BI.SpellNames
        local cur = names[BI.locale or "enUS"]
        local fallback = names[BI.fallbackLocale or "enUS"]
        local name = (type(cur) == "table" and cur[entry[1]]) or (type(fallback) == "table" and fallback[entry[1]])
        local line = BI.Classes.SpecName(entry[3])
        local expected = name
        if line and line ~= name then expected = name .. " (" .. line .. ")" end
        return { entry[2], expected }
    end)()""")
    racial_icon, racial_text = to_list(racial_ability)
    check(racial_text in to_list(abilities_fn(racial_icon, None)),
          "AbilitiesFor incluye raciales como Nombre (linea)")
    profession_ability = lua.eval("""(function()
        local names = BI.SpellNames
        local cur = names[BI.locale or "enUS"]
        local fallback = names[BI.fallbackLocale or "enUS"]
        for _, entry in ipairs(BI.SkillGroups.professions) do
            local name = (type(cur) == "table" and cur[entry[1]]) or (type(fallback) == "table" and fallback[entry[1]])
            local line = BI.Classes.SpecName(entry[3])
            if name and line and name == line then return { entry[2], name } end
        end
        return {}
    end)()""")
    profession_values = to_list(profession_ability)
    if len(profession_values) == 2:
        profession_icon, profession_text = profession_values
        profession_abilities = to_list(abilities_fn(profession_icon, None))
        check(profession_text in profession_abilities
              and (profession_text + " (" + profession_text + ")") not in profession_abilities,
              "AbilitiesFor no repite Nombre (Nombre)")
    else:
        check(False, "datos de profesion con nombre igual a la linea")
    no_doubled = lua.eval("""(function()
        for _, groupKey in ipairs({ "racials", "professions" }) do
            for _, entry in ipairs(BI.SkillGroups[groupKey]) do
                for _, text in ipairs(BI.Classes.AbilitiesFor(entry[2])) do
                    local base, inner = text:match("^(.-) %((.+)%)$")
                    if base and inner == base then return false end
                end
            end
        end
        return true
    end)()""")
    check(no_doubled, "AbilitiesFor nunca repite Nombre (Nombre)")
    no_duplicates = lua.eval("""(function()
        for _, groupKey in ipairs({ "racials", "professions" }) do
            for _, entry in ipairs(BI.SkillGroups[groupKey]) do
                local seen = {}
                for _, text in ipairs(BI.Classes.AbilitiesFor(entry[2])) do
                    if seen[text] then return false end
                    seen[text] = true
                end
            end
        end
        return true
    end)()""")
    check(no_duplicates, "AbilitiesFor sin duplicados")
    skill_after_class = lua.eval("""(function()
        local classLabels = {}
        for _, token in ipairs(BI.Classes.Order) do classLabels[BI.L["class_" .. token]] = true end
        local classByIcon = {}
        for _, spells in pairs(BI.ClassSpells) do
            for _, entry in ipairs(spells) do
                if entry[2] then classByIcon[entry[2]] = true end
            end
        end
        for _, groupKey in ipairs({ "racials", "professions" }) do
            for _, entry in ipairs(BI.SkillGroups[groupKey]) do
                if classByIcon[entry[2]] then
                    local seenSkill = false
                    for _, text in ipairs(BI.Classes.AbilitiesFor(entry[2])) do
                        local label = text:match("^.+ %((.+)%)$")
                        local isClass = label ~= nil and classLabels[label] ~= nil
                        if isClass and seenSkill then return false end
                        if not isClass then seenSkill = true end
                    end
                    return true
                end
            end
        end
        return true
    end)()""")
    check(skill_after_class, "AbilitiesFor pone raciales y profesiones despues de las de clase")

    search_racial = lua.eval("""(function()
        local entry
        for _, value in ipairs(BI.SkillGroups.racials) do
            if value[1] == 20594 then entry = value end
        end
        local names = BI.SpellNames
        local cur = names[BI.locale or "enUS"]
        local fallback = names[BI.fallbackLocale or "enUS"]
        local name = (type(cur) == "table" and cur[entry[1]]) or (type(fallback) == "table" and fallback[entry[1]])
        return { entry[2], name }
    end)()""")
    search_icon, search_name = to_list(search_racial)
    check(search_icon in ids_for(search_name),
          "%s: la racial se encuentra escribiendo su nombre (%s)" % (LOCALE, search_name))

    total = time.perf_counter() - started
    print("Tiempo total: %.3f s" % total)
    if failures:
        print("FALLOS: %d" % len(failures))
        return 1
    print("TODO OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
