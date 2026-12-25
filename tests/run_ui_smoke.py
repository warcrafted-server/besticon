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
function overrides:SetDataProvider(p) self._provider = p end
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
    if template == "WowScrollBoxList" then f._scrollBox = true end
    return f
end

UIParent = NewFrame("Frame", "UIParent")
GameTooltip = NewFrame("GameTooltip", "GameTooltip")
function PanelTemplates_SetNumTabs() end
function PanelTemplates_SetTab() end
function PanelTemplates_TabResize() end
function SearchBoxTemplate_OnTextChanged() end
function CreateDataProvider(tbl) return { data = tbl } end
ScrollUtil = { InitScrollBoxListWithScrollBar = function(box, bar, view) box._view = view end }
function CreateScrollBoxListGridView()
    local view = {}
    function view:SetElementFactory(fn) self.factory = fn end
    function view:SetElementExtent() end
    function view:SetStride(n) self.stride = n end
    return view
end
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
BI.UI.GetGrid().slider._scripts.OnValueChanged(BI.UI.GetGrid().slider, 3)
check(render()[1].position > 1, "el scroll desplaza las filas")
BI.UI.GetGrid().slider._scripts.OnValueChanged(BI.UI.GetGrid().slider, 0)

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
BestIconFrameTab4._scripts.OnClick(BestIconFrameTab4)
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

print("(9) desplegable de clase")
local classButton = find_frame(function(f)
    return f._type == "Button" and f._template == "UIPanelButtonTemplate" and f._text == BI.L["classAll"]
end)
local categoryButton = find_frame(function(f)
    return f._type == "Button" and f._template == "UIPanelButtonTemplate" and f._text == BI.L["categoryAll"]
end)
check(classButton ~= nil and classButton._w == 180 and classButton._h == 24,
      "boton de clase en fila nueva con ancho 180")
check(categoryButton ~= nil and categoryButton._w == 120, "boton de categorias sin cambios")
local function classCount(key)
    local n = 0
    for _ in pairs(BI.Classes.IconSet(key)) do n = n + 1 end
    return n
end
local function setCount(set)
    local n = 0
    for _ in pairs(set) do n = n + 1 end
    return n
end
local function resultsInSet(set)
    local results = BI.UI.GetGrid().results
    for i = 1, #results do
        local id = BI.DB.Get(results[i])
        if not id or not set[id] then return false end
    end
    return true
end
local function resultsInClass(key)
    return resultsInSet(BI.Classes.IconSet(key))
end
local function resultsIncludeID(target)
    local results = BI.UI.GetGrid().results
    for i = 1, #results do
        if BI.DB.Get(results[i]) == target then return true end
    end
    return false
end
classButton._scripts.OnClick(classButton)
check(classButton._text == BI.L["class_WARRIOR"], "respaldo ciclico: pasa a WARRIOR")
check(total() == classCount("WARRIOR") and resultsInClass("WARRIOR"), "cuadricula filtrada por WARRIOR")
for _ = 2, 10 do classButton._scripts.OnClick(classButton) end
check(classButton._text == BI.L["classAll"] and total() == 27714, "tras ciclar las 9 clases vuelve a Todas las clases")

local radioLabels, radioFns = {}, {}
MenuUtil = {
    CreateContextMenu = function(_, build)
        local root = {
            CreateRadio = function(_, text, isSelected, onClick)
                radioLabels[#radioLabels + 1] = text
                radioFns[#radioFns + 1] = onClick
                return true
            end,
        }
        build(nil, root)
    end,
}
classButton._scripts.OnClick(classButton)
check(#radioLabels == 13 and radioLabels[1] == BI.L["classAll"]
      and radioLabels[2] == BI.L["class_WARRIOR"] and radioLabels[5] == BI.L["class_ROGUE"]
      and radioLabels[11] == BI.L["menuRunesAll"]
      and radioLabels[12] == BI.L["menuRacials"]
      and radioLabels[13] == BI.L["menuProfessions"],
      "menu plano con Todas las clases, las 9 clases y los tres grupos completos")
radioFns[5]()
check(classButton._text == BI.L["class_ROGUE"], "menu de clases selecciona ROGUE")
check(total() == classCount("ROGUE") and resultsInClass("ROGUE"), "cuadricula filtrada por ROGUE")
check(resultsIncludeID(136189), "filtro ROGUE incluye 136189")
radioFns[1]()
check(classButton._text == BI.L["classAll"] and total() == 27714, "menu de clases vuelve a Todas las clases")
MenuUtil = nil

print("(10) submenus de especializacion")
local rootRadios, submenus = {}, {}
local function openClassMenu()
    rootRadios, submenus = {}, {}
    MenuUtil = {
        CreateContextMenu = function(_, build)
            local root = {
                CreateRadio = function(_, text, isSelected, onClick)
                    rootRadios[#rootRadios + 1] = { text = text, onClick = onClick }
                    return true
                end,
                CreateButton = function(_, text)
                    local sub = { _text = text, radios = {} }
                    function sub:CreateRadio(radioText, radioSelected, onClick)
                        self.radios[#self.radios + 1] = { text = radioText, onClick = onClick }
                        return true
                    end
                    submenus[#submenus + 1] = sub
                    return sub
                end,
            }
            build(nil, root)
        end,
    }
    classButton._scripts.OnClick(classButton)
    return submenus[4]
end
local function resultsInClassSpec(key, line)
    local set = BI.Classes.IconSet(key, line)
    local results = BI.UI.GetGrid().results
    for i = 1, #results do
        local id = BI.DB.Get(results[i])
        if not id or not set[id] then return false end
    end
    return true
end
local rogueSub = openClassMenu()
check(#rootRadios == 2 and rootRadios[1].text == BI.L["classAll"]
      and rootRadios[2].text == BI.L["menuRunesAll"],
      "submenus: Todas las clases y Todas las runas en la raiz")
check(#submenus == 11 and submenus[4]._text == BI.L["class_ROGUE"]
      and submenus[10]._text == BI.L["menuRacials"]
      and submenus[11]._text == BI.L["menuProfessions"],
      "submenus: una entrada por clase, Raciales y Profesiones")
check(#rogueSub.radios == 5 and rogueSub.radios[1].text == BI.L["classWhole"]
      and rogueSub.radios[5].text == BI.L["menuRunes"],
      "submenu ROGUE: Toda la clase, 3 especializaciones y Runas")
check(rogueSub.radios[2].text == BI.Classes.SpecName(253)
      and rogueSub.radios[3].text == BI.Classes.SpecName(38)
      and rogueSub.radios[4].text == BI.Classes.SpecName(39),
      "especializaciones con su nombre en el idioma del cliente")
rogueSub.radios[3].onClick()
check(classButton._text == BI.L["class_ROGUE"] .. ": " .. BI.Classes.SpecName(38)
      and classButton._w == 230, "boton muestra Clase: Especializacion con ancho 230")
check(total() > 0 and resultsInClassSpec("ROGUE", 38) and resultsIncludeID(136189),
      "submenu ROGUE: Combate filtra la cuadricula e incluye 136189")
check(total() < classCount("ROGUE"), "la especializacion filtra menos que la clase entera")
rogueSub = openClassMenu()
rogueSub.radios[5].onClick()
check(classButton._text == BI.L["class_ROGUE"] .. ": " .. BI.L["menuRunes"] and classButton._w == 230,
      "boton muestra Clase: Runas con ancho 230")
check(total() > 0 and resultsInClassSpec("ROGUE", "RUNES") and total() < classCount("ROGUE"),
      "submenu ROGUE: Runas filtra solo las runas de ROGUE")
rogueSub = openClassMenu()
rogueSub.radios[1].onClick()
check(classButton._text == BI.L["class_ROGUE"] and classButton._w == 180
      and total() == classCount("ROGUE") and resultsInClass("ROGUE"),
      "elegir Toda la clase borra la especializacion")
rogueSub = openClassMenu()
rogueSub.radios[3].onClick()
rogueSub = openClassMenu()
rootRadios[1].onClick()
check(classButton._text == BI.L["classAll"] and classButton._w == 180 and total() == 27714,
      "elegir Todas las clases borra la especializacion")
openClassMenu()
rootRadios[2].onClick()
local allRunes = BI.Classes.IconSet("RUNES")
check(classButton._text == BI.L["menuRunesAll"] and classButton._w == 180
      and total() == setCount(allRunes) and resultsInSet(allRunes),
      "Todas las runas filtra las runas de todas las clases")

openClassMenu()
local racialSub = submenus[10]
local racialLines = BI.GroupLines.racials
check(#racialSub.radios == 1 + #racialLines and racialSub.radios[1].text == BI.L["menuAll"],
      "submenu Raciales: Todo primero y sus lineas")
check(racialSub.radios[2].text == BI.Classes.SpecName(racialLines[1]),
      "submenu Raciales: nombre de linea en el idioma del cliente")
racialSub.radios[2].onClick()
local racialLineSet = BI.Classes.IconSet("RACIALS", racialLines[1])
check(classButton._text == BI.L["menuRacials"] .. ": " .. BI.Classes.SpecName(racialLines[1])
      and classButton._w == 230 and total() == setCount(racialLineSet) and resultsInSet(racialLineSet),
      "submenu Raciales: una linea filtra solo sus iconos")
openClassMenu()
submenus[10].radios[1].onClick()
local racialSet = BI.Classes.IconSet("RACIALS")
check(classButton._text == BI.L["menuRacials"] and classButton._w == 180
      and total() == setCount(racialSet) and resultsInSet(racialSet),
      "submenu Raciales: Todo muestra el grupo completo")

openClassMenu()
local profSub = submenus[11]
local profLines = BI.GroupLines.professions
check(#profSub.radios == 1 + #profLines and profSub.radios[1].text == BI.L["menuAll"]
      and profSub.radios[2].text == BI.Classes.SpecName(profLines[1]),
      "submenu Profesiones: Todo primero y sus lineas")
profSub.radios[2].onClick()
local profLineSet = BI.Classes.IconSet("PROFESSIONS", profLines[1])
check(classButton._text == BI.L["menuProfessions"] .. ": " .. BI.Classes.SpecName(profLines[1])
      and classButton._w == 230 and total() == setCount(profLineSet) and resultsInSet(profLineSet),
      "submenu Profesiones: una linea filtra solo sus iconos")
openClassMenu()
submenus[11].radios[1].onClick()
local profSet = BI.Classes.IconSet("PROFESSIONS")
check(classButton._text == BI.L["menuProfessions"] and classButton._w == 180
      and total() == setCount(profSet) and resultsInSet(profSet),
      "submenu Profesiones: Todo muestra el grupo completo")
local fallbackLabels, fallbackFns = {}, {}
MenuUtil = {
    CreateContextMenu = function(_, build)
        local root = {
            CreateRadio = function(_, text, isSelected, onClick)
                fallbackLabels[#fallbackLabels + 1] = text
                fallbackFns[#fallbackFns + 1] = onClick
                return true
            end,
            CreateButton = function() error("sin submenus") end,
        }
        build(nil, root)
    end,
}
classButton._scripts.OnClick(classButton)
check(#fallbackLabels == 13 and fallbackLabels[1] == BI.L["classAll"]
      and fallbackLabels[5] == BI.L["class_ROGUE"]
      and fallbackLabels[11] == BI.L["menuRunesAll"]
      and fallbackLabels[12] == BI.L["menuRacials"]
      and fallbackLabels[13] == BI.L["menuProfessions"],
      "si CreateButton falla se mantiene el menu plano con los tres grupos")
fallbackFns[5]()
check(classButton._text == BI.L["class_ROGUE"] and resultsInClass("ROGUE") and total() == classCount("ROGUE"),
      "menu plano de respaldo selecciona ROGUE")
fallbackFns[12]()
check(classButton._text == BI.L["menuRacials"] and resultsInSet(racialSet) and total() == setCount(racialSet),
      "menu plano de respaldo selecciona Raciales")
fallbackFns[1]()
MenuUtil = nil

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
