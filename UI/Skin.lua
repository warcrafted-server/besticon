local ADDON, BI = ...

BI.UI = BI.UI or {}

-- Aspecto de la ventana de profesiones del juego: fondo de página y panel de lista,
-- con los mismos atlas que usa Blizzard (leídos de su ventana con /al uidump).
local Skin = {}
BI.UI.Skin = Skin

local BACKGROUND = "Profession-Background-Template2"
-- Fondo y marco interior del panel de lista de la ventana de profesiones.
local LIST_BACKGROUND = "Professions-background-summarylist"
local INNER = {
    { "UI-Frame-InnerTopLeft", "TOPLEFT" }, { "UI-Frame-InnerTopRight", "TOPRIGHT" },
    { "UI-Frame-InnerBotLeftCorner", "BOTTOMLEFT" }, { "UI-Frame-InnerBotRight", "BOTTOMRIGHT" },
}
-- El atlas de fondo es el de dos columnas de la ventana original y trae una franja oscura en el centro:
-- se usa solo la parte izquierda, que es lisa, estirada sobre todo el marco.
local BACKGROUND_SHARE = 0.4
-- Paleta marrón de respaldo cuando el cliente no tiene los atlas del juego.
local PANEL_BG = { 0.05, 0.035, 0.02, 1 }
local PANEL_BORDER = { 0.45, 0.35, 0.22, 1 }

local function hasAtlas(name)
    if type(name) ~= "string" then return false end
    if type(C_Texture) ~= "table" or type(C_Texture.GetAtlasInfo) ~= "function" then return false end
    local ok, info = pcall(C_Texture.GetAtlasInfo, name)
    return ok and info ~= nil
end

local function atlasTexture(frame, layer, name, useSize, subLevel)
    if not hasAtlas(name) then return nil end
    local texture = frame:CreateTexture(nil, layer, nil, subLevel)
    texture:SetAtlas(name, useSize)
    return texture
end

local function cropLeft(texture)
    if type(C_Texture) ~= "table" or type(C_Texture.GetAtlasInfo) ~= "function" then return end
    local ok, info = pcall(C_Texture.GetAtlasInfo, BACKGROUND)
    if not (ok and type(info) == "table" and info.leftTexCoord and info.rightTexCoord) then return end
    local right = info.leftTexCoord + (info.rightTexCoord - info.leftTexCoord) * BACKGROUND_SHARE
    texture:SetTexCoord(info.leftTexCoord, right, info.topTexCoord, info.bottomTexCoord)
end

local function paintBackground(frame, inset)
    inset = inset or 0
    local background = atlasTexture(frame, "BACKGROUND", BACKGROUND)
    if not background then return nil end
    cropLeft(background)
    background:SetPoint("TOPLEFT", frame, "TOPLEFT", inset, -inset)
    background:SetPoint("BOTTOMRIGHT", frame, "BOTTOMRIGHT", -inset, inset)
    return background
end

-- Solo el fondo de página, estirado dentro del marco.
function Skin.Background(frame)
    if not frame or type(frame.CreateTexture) ~= "function" then return false end
    return paintBackground(frame, 0) ~= nil
end

local function innerFrame(panel)
    local corners = {}
    local created = {}
    for _, piece in ipairs(INNER) do
        local texture = atlasTexture(panel, "BORDER", piece[1], true)
        if not texture then
            for index = 1, #created do created[index]:Hide() end
            return false
        end
        texture:SetPoint(piece[2], panel, piece[2], 0, 0)
        corners[piece[2]] = texture
        created[#created + 1] = texture
    end
    local function edge(atlas, a, ap, b, bp)
        local texture = atlasTexture(panel, "BORDER", atlas, true)
        if not texture then return end
        texture:SetPoint(ap[1], corners[a], ap[2], 0, 0)
        texture:SetPoint(bp[1], corners[b], bp[2], 0, 0)
        created[#created + 1] = texture
    end
    edge("_UI-Frame-InnerTopTile", "TOPLEFT", { "TOPLEFT", "TOPRIGHT" }, "TOPRIGHT", { "TOPRIGHT", "TOPLEFT" })
    edge("_UI-Frame-InnerBotTile", "BOTTOMLEFT", { "BOTTOMLEFT", "BOTTOMRIGHT" }, "BOTTOMRIGHT", { "BOTTOMRIGHT", "BOTTOMLEFT" })
    edge("!UI-Frame-InnerLeftTile", "TOPLEFT", { "TOPLEFT", "BOTTOMLEFT" }, "BOTTOMLEFT", { "BOTTOMLEFT", "TOPLEFT" })
    edge("!UI-Frame-InnerRightTile", "TOPRIGHT", { "TOPRIGHT", "BOTTOMRIGHT" }, "BOTTOMRIGHT", { "BOTTOMRIGHT", "TOPRIGHT" })
    return true
end

-- Panel interior con el fondo de la lista de recetas y el marco interior del juego. Si faltan
-- esos atlas, queda el respaldo con la paleta marrón y devuelve false.
function Skin.Panel(frame)
    if not frame or type(frame.CreateTexture) ~= "function" then return false end
    if frame.bestIconPanel ~= nil then return frame.bestIconPanel == true end
    local background = atlasTexture(frame, "BACKGROUND", LIST_BACKGROUND)
    if background and innerFrame(frame) then
        background:SetPoint("TOPLEFT", frame, "TOPLEFT", 2, -2)
        background:SetPoint("BOTTOMRIGHT", frame, "BOTTOMRIGHT", -2, 2)
        frame.bestIconPanel = true
        frame.bestIconPanelBackground = background
        return true
    end
    if background then background:Hide() end
    if type(frame.SetBackdrop) == "function" then
        local ok = pcall(frame.SetBackdrop, frame, {
            bgFile = "Interface\\Tooltips\\UI-Tooltip-Background",
            edgeFile = "Interface\\Tooltips\\UI-Tooltip-Border",
            tile = true, tileSize = 16, edgeSize = 16,
            insets = { left = 4, right = 4, top = 4, bottom = 4 },
        })
        if ok then
            if type(frame.SetBackdropColor) == "function" then
                frame:SetBackdropColor(PANEL_BG[1], PANEL_BG[2], PANEL_BG[3], 1)
            end
            if type(frame.SetBackdropBorderColor) == "function" then
                frame:SetBackdropBorderColor(PANEL_BORDER[1], PANEL_BORDER[2], PANEL_BORDER[3], 1)
            end
        end
    else
        local fallback = frame:CreateTexture(nil, "BACKGROUND")
        fallback:SetAllPoints(frame)
        fallback:SetColorTexture(PANEL_BG[1], PANEL_BG[2], PANEL_BG[3], 0.9)
        frame.bestIconPanelBackground = fallback
    end
    frame.bestIconPanel = false
    return false
end
