"""Prueba de humo de la interfaz de BestIcon con un cliente de WoW simulado.

No sustituye la prueba en el juego: solo detecta errores de Lua (nil, firmas) en el flujo
abrir -> buscar -> seleccionar -> favoritos -> pestañas -> tamaño.
Uso: python tests/run_ui_smoke.py
"""

import sys
from pathlib import Path

from lupa.lua51 import LuaRuntime

ROOT = Path(__file__).resolve().parent.parent
ADDON = ROOT

lua = LuaRuntime(unpack_returned_tuples=True)


def read_file(relative):
    return (ADDON / relative).read_text(encoding="utf-8")


def toc_files():
    files = []
    for line in (ADDON / "BestIcon.toc").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("##"):
            files.append(line)
    return files


lua.globals().read_file = read_file
lua.globals().toc_files = lambda: lua.table_from(toc_files())

MOCK = r"""
ALL_FRAMES = {}
CURRENT_LOCALE = CURRENT_LOCALE or "enUS"
UISpecialFrames = {}
SlashCmdList = {}
BestIconDB = nil
function GetLocale() return CURRENT_LOCALE end
function InCombatLockdown() return false end

local overrides = {}
function overrides:SetScript(name, fn) self._scripts[name] = fn end
function overrides:GetScript(name) return self._scripts[name] end
function overrides:HookScript(name, fn) self._scripts[name] = self._scripts[name] or fn end
function overrides:RegisterEvent(name) self._events[name] = true end
function overrides:SetText(text)
    self._text = text
    if self._type == "GameTooltip" then self._lines = { text } end
end
function overrides:AddLine(text)
    self._lines = self._lines or {}
    self._lines[#self._lines + 1] = text
end
function overrides:GetText() return self._text end
function overrides:GetWidth() return 440 end
function overrides:GetHeight() return 540 end
function overrides:GetPoint() return "CENTER", nil, "CENTER", 0, 0 end
function overrides:IsShown() return self._shown end
function overrides:Show() self._shown = true; if self._scripts.OnShow then self._scripts.OnShow(self) end end
function overrides:Hide() self._shown = false; if self._scripts.OnHide then self._scripts.OnHide(self) end end
function overrides:SetEnabled(v) self._enabled = v end
function overrides:SetValue(v) self._value = v end
function overrides:GetValue() return self._value or 0 end
function overrides:SetTexture(v) self._texture = v end
function overrides:SetSize(w, h) self._w = w; self._h = h end
function overrides:GetChildren() return end
function overrides:CreateTexture() return NewFrame("Texture") end
function overrides:CreateFontString() return NewFrame("FontString") end
function overrides:SetShown(v) if v then self:Show() else self:Hide() end end
-- Desplegable del juego: guarda la función del menú y la rehace en cada consulta, como al abrirlo.
function overrides:SetupMenu(fn) self._menu = fn end
function overrides:OverrideText(text) self._text = text end
-- Barra del juego: al moverla avisa con el porcentaje.
function overrides:RegisterCallback(event, fn, owner) self._callbacks = self._callbacks or {}; self._callbacks[event] = { fn, owner } end
function overrides:SetScrollPercentage(value)
    self._scroll = value
    local call = self._callbacks and self._callbacks.OnScroll
    if call then call[1](call[2], value) end
end
function overrides:GetObjectType() return self._type end

local meta = {}
meta.__index = function(self, key)
    if overrides[key] then return overrides[key] end
    if type(key) == "string" and key:match("^[A-Z]") then
        return function(obj) return obj end
    end
    return nil
end

function NewFrame(frameType, name, parent, template)
    local f = setmetatable({ _type = frameType, _name = name, _parent = parent, _template = template,
        _scripts = {}, _events = {}, _text = "", _shown = false }, meta)
    f.Inset = f
    ALL_FRAMES[#ALL_FRAMES + 1] = f
    if name then _G[name] = f end
    return f
end

function CreateFrame(frameType, name, parent, template)
    local f = NewFrame(frameType, name, parent, template)
    if template == "SearchBoxTemplate" then f.Instructions = NewFrame("FontString") end
    return f
end

UIParent = NewFrame("Frame", "UIParent")
GameTooltip = NewFrame("GameTooltip", "GameTooltip")
function PanelTemplates_SetNumTabs() end
function PanelTemplates_SetTab() end
function PanelTemplates_TabResize() end
function SearchBoxTemplate_OnTextChanged() end
BaseScrollBoxEvents = { OnScroll = "OnScroll" }
MinimalSliderWithSteppersMixin = { Label = { Right = 1 } }
PAGE = { settings = {}, buttons = {}, opened = 0 }
local function newMenu()
    local menu = { radios = {}, subs = {} }
    function menu:CreateRadio(text, isSelected, onClick)
        self.radios[#self.radios + 1] = { text = text, isSelected = isSelected, onClick = onClick }
    end
    function menu:CreateButton(text)
        local child = newMenu()
        child.text = text
        self.subs[#self.subs + 1] = child
        return child
    end
    return menu
end
function open_menu(dropdown)
    local root = newMenu()
    dropdown._menu(dropdown, root)
    return root
end
function CreateSettingsListSectionHeaderInitializer(text) return { header = text } end
function CreateSettingsButtonInitializer(label, text, click) return { label = label, click = click } end
Settings = {
    RegisterVerticalLayoutCategory = function(name)
        return { GetID = function() return name end },
            { AddInitializer = function(_, item) if item.click then PAGE.buttons[item.label] = item.click end end }
    end,
    RegisterProxySetting = function(_, _, kind, label, default, get, set)
        assert(type(label) == "string" and type(default) == kind and type(get()) == kind and set)
        return { get = get, set = set }
    end,
    RegisterAddOnSetting = function(_, _, key, tbl, kind, label, default)
        assert(type(tbl) == "table" and type(label) == "string" and kind == type(default), "ajuste mal registrado: " .. key)
        assert(type(tbl[key]) == kind, "sin valor guardado: " .. key)
        local setting = { SetValueChangedCallback = function(self, fn) self.changed = fn end }
        PAGE.settings[key] = function(value) tbl[key] = value; setting.changed() end
        return setting
    end,
    CreateControlTextContainer = function()
        local data = {}
        return { Add = function(_, value, text) data[#data + 1] = { value, text } end, GetData = function() return data end }
    end,
    CreateDropdown = function(_, _, options) PAGE.languages = options() end,
    CreateSliderOptions = function() return { SetLabelFormatter = function() end } end,
    CreateSlider = function() end,
    CreateCheckbox = function() end,
    RegisterAddOnCategory = function() PAGE.registered = true end,
    OpenToCategory = function(id) PAGE.opened = id end,
}
C_Timer = { After = function(_, fn) fn() end }

local failures = {}
function check(cond, label)
    if cond then print("  OK   " .. label) else print("  FAIL " .. label); failures[#failures + 1] = label end
end

function find_frame(predicate)
    for _, f in ipairs(ALL_FRAMES) do if predicate(f) then return f end end
end

-- Botones visibles de la cuadricula propia (marcos Button con posicion asignada).
function render()
    local buttons = {}
    for _, f in ipairs(ALL_FRAMES) do
        if f._type == "Button" and f.position and f._shown then buttons[#buttons + 1] = f end
    end
    table.sort(buttons, function(x, y) return x.position < y.position end)
    return buttons
end

function total() return #BI.UI.GetGrid().results end

for _, relative in ipairs(toc_files()) do
    local chunk, err = loadstring(read_file(relative), relative)
    if not chunk then error(err) end
    chunk("BestIcon", BI)
end

print("(1) carga y apertura")
local loader = find_frame(function(f) return f._events.ADDON_LOADED and f._scripts.OnEvent end)
loader._scripts.OnEvent(loader, "ADDON_LOADED", "BestIcon")
check(type(BestIconDB) == "table", "BestIconDB inicializada")
check(BestIconDB.activeTab == 1, "activeTab por defecto")
SlashCmdList.BESTICON("")
local frame = BestIconFrame
check(frame and frame._shown, "ventana abierta con /besticon")
check(BI.Index.IsReady(), "indice listo")

check(BI.UI.GetGrid() and total() == 27714, "cuadricula con todo el catalogo")
local buttons = render()
check(#buttons > 30 and buttons[1].icon._texture ~= nil, "botones visibles con icono")
check(buttons[1]._h == 40, "botones con tamano de icono")
local grid = BI.UI.GetGrid()
grid.bar:SetScrollPercentage(0.5)
check(render()[1].position > 1 and grid.row > 0, "la barra desplaza las filas")
grid.bar:SetScrollPercentage(1)
local last = render()
check(last[#last].position == total(), "la barra llega hasta el ultimo icono")
grid.bar:SetScrollPercentage(0)
grid.viewport._scripts.OnMouseWheel(grid.viewport, -1)
check(grid.row == 3, "la rueda baja tres filas")
grid.viewport._scripts.OnMouseWheel(grid.viewport, 1)
check(grid.row == 0 and render()[1].position == 1, "la rueda vuelve arriba")

print("(2) busqueda")
local search = find_frame(function(f) return f._template == "SearchBoxTemplate" end)
search._text = "hoguera"
search._scripts.OnTextChanged(search, true)
check(total() >= 2, "'hoguera' incluye los campfire")
search._text = "campfire"
search._scripts.OnTextChanged(search, true)
check(total() >= 2, "'campfire' incluye los campfire")
buttons = render()

print("(3) seleccion, historial y favoritos")
buttons[1]._scripts.OnClick(buttons[1], "LeftButton")
check(BI.UI.selected == buttons[1].position, "clic izquierdo selecciona")
check(#BI.History.List() == 1, "historial registra la seleccion")
buttons[1]._scripts.OnClick(buttons[1], "RightButton")
check(#BI.Favorites.List() == 1, "clic derecho anade favorito")
check(buttons[1].favorite._shown, "marca de favorito visible")
check(#BestIconDB.favorites == 1 and #BestIconDB.history == 1, "persistencia en BestIconDB")

print("(4) pestanas")
search._text = ""
BI.UI.SelectTab(2)
check(total() == 1, "pestana Favoritos: 1 icono")
BI.UI.SelectTab(3)
check(total() == 1, "pestana Historial: 1 icono")
check(BestIconDB.activeTab == 3, "pestana activa guardada")
check(BestIconFrameTab3.selectedTexture._shown and not BestIconFrameTab1.selectedTexture._shown, "pestana lateral marcada")
check(BestIconFrameTab1._template == nil and BestIconFrameTab1.label ~= nil, "pestanas laterales sin plantilla inferior")
local webPage; local openWeb = BI.OpenWeb; BI.OpenWeb = function(_, page) webPage = page; return openWeb(_, page) end
BestIconFrameTab5._scripts.OnClick(BestIconFrameTab5)
check(webPage == "besticon" and BestIconFrameTab3.selectedTexture._shown, "la ayuda abre la guia y no cambia de pestana")
BI.OpenWeb = openWeb
BI.UI.SelectTab(1)
check(total() == 27714, "pestana Todos: catalogo completo")

print("(5) macros y tamano")
buttons = render()
buttons[1]._scripts.OnDoubleClick(buttons[1])
check(BI.Macros.Apply(7808148) == "noPopup", "sin selector de macros abierto: noPopup")
local slider = find_frame(function(f) return f._template == "MinimalSliderTemplate" end)
slider._scripts.OnValueChanged(slider, 48)
check(BestIconDB.iconSize == 48, "tamano de icono guardado")
check(buttons[1]._w == 48, "botones reciclados con el nuevo tamano")

print("(6) cierre y reapertura")
SlashCmdList.BESTICON("")
check(not frame._shown, "se cierra con /besticon")
SlashCmdList.BESTICON("")
check(frame._shown, "se vuelve a abrir")
SlashCmdList.BESTICON("help")

print("(7) API para otros addons")
frame:Hide()
check(type(BestIconAPI) == "table" and BestIconAPI.version == 1, "BestIconAPI global, version 1")
local macroCalls = 0
local realUse = BI.Macros.UsePosition
BI.Macros.UsePosition = function(...) macroCalls = macroCalls + 1; return realUse(...) end
local log = {}
local function client(tag)
    return {
        title = "Cliente " .. tag,
        onSelect = function(id, path) log[#log + 1] = { tag = tag, kind = "select", id = id, path = path } end,
        onCancel = function() log[#log + 1] = { tag = tag, kind = "cancel" } end,
    }
end

InCombatLockdown = function() return true end
local ok, err = BestIconAPI.OpenPicker(client("A"))
check(ok == false and err == "combat", "en combate: false, 'combat'")
check(not frame._shown and not BI.UI.IsExternal(), "en combate no abre nada")
InCombatLockdown = function() return false end
ok, err = BestIconAPI.OpenPicker({})
check(ok == false and err == "invalid", "sin onSelect: false, 'invalid'")

ok = BestIconAPI.OpenPicker(client("A"))
check(ok == true and frame._shown and BI.UI.IsExternal(), "fuera de combate abre la ventana")
buttons = render()
local pos = buttons[1].position
local id, raw = BI.DB.Get(pos)
buttons[1]._scripts.OnDoubleClick(buttons[1])
check(#log == 1 and log[1].kind == "select" and log[1].id == id, "onSelect recibe el fileDataID")
check(log[1].path == "Interface\\ICONS\\" .. raw, "onSelect recibe la ruta de textura")
check(not frame._shown and not BI.UI.IsExternal(), "tras elegir se cierra y sale del modo externo")
check(macroCalls == 0, "el modo externo no pasa por las macros")
frame:Show()
frame:Hide()
check(#log == 1, "onSelect una sola vez y sin onCancel posterior")

log = {}
BestIconAPI.OpenPicker(client("B"))
frame:Hide()
check(#log == 1 and log[1].tag == "B" and log[1].kind == "cancel", "cerrar la ventana llama a onCancel")

log = {}
BestIconAPI.OpenPicker(client("C"))
BestIconAPI.OpenPicker(client("D"))
check(#log == 1 and log[1].tag == "C" and log[1].kind == "cancel", "sustituir llama al onCancel anterior")
check(frame._shown and BI.UI.IsExternal(), "la nueva seleccion queda abierta")
BestIconAPI.ClosePicker()
check(#log == 2 and log[2].tag == "D" and log[2].kind == "cancel", "ClosePicker llama a onCancel")
check(not frame._shown and not BI.UI.IsExternal(), "ClosePicker cierra la ventana")
BestIconAPI.ClosePicker()
check(#log == 2, "ClosePicker sin seleccion abierta no hace nada")

local raised = false
local failing = { onSelect = function() raised = true; error("fallo del cliente") end }
BestIconAPI.OpenPicker(failing)
buttons = render()
local okUse = pcall(BI.UI.UsePosition, buttons[1].position)
check(raised and okUse, "un error en onSelect no se propaga")
check(not frame._shown and not BI.UI.IsExternal(), "tras el error Best Icon sigue en estado limpio")
BestIconAPI.OpenPicker({ onSelect = function() end, onCancel = function() error("x") end })
check(pcall(BestIconAPI.ClosePicker), "un error en onCancel no se propaga")

buttons = render()
buttons[1]._scripts.OnDoubleClick(buttons[1])
check(macroCalls == 1, "sin seleccion externa el doble clic vuelve a ir a macros")
BI.Macros.UsePosition = realUse

print("(8) habilidades, tooltip y panel de informacion")
local search = find_frame(function(f) return f._template == "SearchBoxTemplate" end)
search._text = "136189"
search._scripts.OnTextChanged(search, true)
buttons = render()
check(#buttons == 1 and buttons[1].icon._texture == 136189, "busqueda exacta de 136189")
buttons[1]._scripts.OnClick(buttons[1], "LeftButton")
local tooltipHas = function(text)
    for _, line in ipairs(GameTooltip._lines or {}) do
        if line == text then return true end
    end
    return false
end
buttons[1]._scripts.OnEnter(buttons[1])
local expected = CURRENT_LOCALE:sub(1, 2) == "es" and "Golpe siniestro (Pícaro)" or "Sinister Strike (Rogue)"
check(tooltipHas(expected), "tooltip muestra la habilidad del icono")
check(#GameTooltip._lines <= 7, "tooltip limita las lineas de habilidades")
buttons[1]._scripts.OnLeave(buttons[1])
local infoAbility = find_frame(function(f)
    return f._type == "FontString" and f._text
        and f._text:find(BI.L["infoAbilities"] .. ":", 1, true)
        and f._text:find(expected, 1, true)
end)
check(infoAbility ~= nil, "panel de informacion muestra la habilidad")
search._text = ""
search._scripts.OnTextChanged(search, true)
BI.UI.SelectTab(1)

print("(9) filtros de clase y categoria")
local dropdowns = {}
for _, f in ipairs(ALL_FRAMES) do
    if f._template == "WowStyle1DropdownTemplate" then dropdowns[#dropdowns + 1] = f end
end
local classFilter, categoryFilter = dropdowns[1], dropdowns[2]
check(#dropdowns == 2 and classFilter._text == BI.L["classAll"] and categoryFilter._text == BI.L["categoryAll"],
      "dos desplegables del juego: clase y categoria")

local function setCount(set)
    local n = 0
    for _ in pairs(set) do n = n + 1 end
    return n
end
local function resultsInSet(set)
    local results = BI.UI.GetGrid().results
    for i = 1, #results do
        if not set[BI.DB.Get(results[i])] then return false end
    end
    return #results == setCount(set)
end
local function resultsIncludeID(target)
    for _, position in ipairs(BI.UI.GetGrid().results) do
        if BI.DB.Get(position) == target then return true end
    end
    return false
end
-- Elige una entrada, comprueba el texto del desplegable, los iconos y que quede marcada solo ella.
local function choose(find, label, set)
    local entry = find(open_menu(classFilter))
    entry.onClick()
    local marked, root = 0, open_menu(classFilter)
    for _, menu in ipairs({ root, unpack(root.subs) }) do
        for _, radio in ipairs(menu.radios) do if radio.isSelected() then marked = marked + 1 end end
    end
    check(classFilter._text == label and marked == 1 and find(root).isSelected(), "filtro «" .. label .. "»: texto y marca")
    if set then check(resultsInSet(set), "filtro «" .. label .. "»: solo sus iconos") else check(total() == 27714, "filtro «" .. label .. "»: todo") end
end

local root = open_menu(classFilter)
check(#root.radios == 2 and root.radios[1].text == BI.L["classAll"] and root.radios[2].text == BI.L["menuRunesAll"],
      "menu de clase: Todas las clases y Todas las runas en la raiz")
check(#root.subs == 11 and root.subs[4].text == BI.L["class_ROGUE"]
      and root.subs[10].text == BI.L["menuRacials"] and root.subs[11].text == BI.L["menuProfessions"],
      "menu de clase: una entrada por clase, Raciales y Profesiones")
local rogue = root.subs[4].radios
check(#rogue == 5 and rogue[1].text == BI.L["classWhole"] and rogue[2].text == BI.Classes.SpecName(253)
      and rogue[3].text == BI.Classes.SpecName(38) and rogue[4].text == BI.Classes.SpecName(39) and rogue[5].text == BI.L["menuRunes"],
      "submenu ROGUE: Toda la clase, 3 especializaciones y Runas")
local racials, professions = BI.GroupLines.racials, BI.GroupLines.professions
check(#root.subs[10].radios == 1 + #racials and #root.subs[11].radios == 1 + #professions, "submenus de Raciales y Profesiones completos")

local function sub(i, j) return function(menu) return menu.subs[i].radios[j] end end
local function top(i) return function(menu) return menu.radios[i] end end
local ROGUE = BI.L["class_ROGUE"]
choose(sub(4, 1), ROGUE, BI.Classes.IconSet("ROGUE"))
check(resultsIncludeID(136189), "filtro ROGUE incluye 136189")
choose(sub(4, 3), ROGUE .. ": " .. BI.Classes.SpecName(38), BI.Classes.IconSet("ROGUE", 38))
check(resultsIncludeID(136189) and total() < setCount(BI.Classes.IconSet("ROGUE")), "Combate filtra menos que la clase entera e incluye 136189")
choose(sub(4, 5), ROGUE .. ": " .. BI.L["menuRunes"], BI.Classes.IconSet("ROGUE", "RUNES"))
choose(sub(4, 1), ROGUE, BI.Classes.IconSet("ROGUE"))
choose(top(2), BI.L["menuRunesAll"], BI.Classes.IconSet("RUNES"))
choose(sub(10, 2), BI.L["menuRacials"] .. ": " .. BI.Classes.SpecName(racials[1]), BI.Classes.IconSet("RACIALS", racials[1]))
choose(sub(10, 1), BI.L["menuRacials"], BI.Classes.IconSet("RACIALS"))
choose(sub(11, 2), BI.L["menuProfessions"] .. ": " .. BI.Classes.SpecName(professions[1]), BI.Classes.IconSet("PROFESSIONS", professions[1]))
choose(sub(11, 1), BI.L["menuProfessions"], BI.Classes.IconSet("PROFESSIONS"))
choose(top(1), BI.L["classAll"])

local categories = open_menu(categoryFilter)
check(#categories.radios == 1 + #BI.Categories, "menu de categoria: todas y cada una")
categories.radios[2].onClick()
check(categoryFilter._text == BI.L["cat_" .. BI.Categories[1].key] and total() > 0 and total() < 27714, "elegir una categoria filtra")
open_menu(categoryFilter).radios[1].onClick()
check(categoryFilter._text == BI.L["categoryAll"] and total() == 27714, "Todas las categorias quita el filtro")

print("(10) opciones e idioma")
check(PAGE.registered and #PAGE.languages == 4, "pagina en las opciones del juego con cuatro idiomas")
frame:Show()
BestIconFrameTab4._scripts.OnClick(BestIconFrameTab4)
check(PAGE.opened == "Best Icon" and BestIconFrameTab1.selectedTexture._shown, "la pestana Opciones abre la pagina y no cambia de pestana")
PAGE.opened = 0
SlashCmdList.BESTICON("opciones")
check(PAGE.opened == "Best Icon", "/besticon opciones abre la pagina")
PAGE.opened = 0
InCombatLockdown = function() return true end
SlashCmdList.BESTICON("options")
check(PAGE.opened == 0, "en combate no se abren")
InCombatLockdown = function() return false end

sub(4, 3)(open_menu(classFilter)).onClick()
local function language(choice, class, spec, all, tab)
    PAGE.settings.language(choice)
    check(classFilter._text == class .. ": " .. spec and categoryFilter._text == all and BestIconFrameTab4.label == tab,
          "idioma " .. choice .. ": textos de la ventana al momento")
    for _, query in ipairs({ "golpe siniestro", "sinister strike" }) do
        search._text = query
        search._scripts.OnTextChanged(search, true)
        check(resultsIncludeID(136189), "idioma " .. choice .. ": encuentra «" .. query .. "»")
    end
end
language("en", "Rogue", "Combat", "All categories", "Options")
language("es", "Pícaro", "Combate", "Todas las categorías", "Opciones")
PAGE.settings.language("auto")
check(BI.locale == CURRENT_LOCALE, "idioma auto: el del juego")
search._text = ""
search._scripts.OnTextChanged(search, true)
open_menu(classFilter).radios[1].onClick()

PAGE.settings.iconSize(56)
check(render()[1]._h == 56, "tamano de icono desde las opciones")
BestIconDB.width = 700
PAGE.buttons[BI.L["optReset"]]()
check(BestIconDB.width == 440 and BestIconDB.height == 620 and BestIconDB.point == "CENTER", "restablecer la ventana")
BI.Macros.mainButton = NewFrame("Button")
PAGE.settings.macroButton(false)
check(not BI.Macros.mainButton._shown, "quitar el boton de la ventana de macros")
PAGE.settings.macroButton(true)
check(BI.Macros.mainButton._shown, "volver a ponerlo")

if #failures > 0 then error("fallos: " .. table.concat(failures, "; ")) end
print("SMOKE OK")
"""


def main():
    lua.globals().BI = lua.table()
    lua.globals().CURRENT_LOCALE = sys.argv[1] if len(sys.argv) > 1 else "enUS"
    try:
        lua.execute(MOCK)
    except Exception as error:
        print("ERROR:", error)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
