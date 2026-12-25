local ADDON, BI = ...

BI.Grid = BI.Grid or {}

local Grid = {}
Grid.__index = Grid

function Grid.ClampIconSize(value)
    value = tonumber(value) or 40
    value = math.floor((value - 24) / 4 + 0.5) * 4 + 24
    if value < 24 then
        return 24
    end
    if value > 64 then
        return 64
    end
    return value
end

BI.Grid.ClampIconSize = Grid.ClampIconSize

local FRAME_ATLAS = "UI-HUD-ActionBar-IconFrame"

local function hasAtlas(name)
    return type(C_Texture) == "table" and type(C_Texture.GetAtlasInfo) == "function"
        and C_Texture.GetAtlasInfo(name) ~= nil
end

local function markSelected(button, on)
    if on then
        button.selected:Show()
        button.frame:SetVertexColor(1, 0.82, 0.1)
    else
        button.selected:Hide()
        button.frame:SetVertexColor(1, 1, 1)
    end
end

local function initButton(button, buttons)
    if not button.bestIconInitialized then
        button.bestIconInitialized = true

        local slot = button:CreateTexture(nil, "BACKGROUND")
        slot:SetAllPoints()
        slot:SetColorTexture(0.05, 0.035, 0.02, 0.85)
        button.slot = slot

        local icon = button:CreateTexture(nil, "ARTWORK")
        icon:SetPoint("TOPLEFT", 3, -3)
        icon:SetPoint("BOTTOMRIGHT", -3, 3)
        icon:SetTexCoord(0.08, 0.92, 0.08, 0.92)
        button.icon = icon

        -- Marco del icono como en los botones del juego: atlas moderno si existe;
        -- si no, la ranura clásica con su geometría original (66 sobre 36).
        local frame = button:CreateTexture(nil, "OVERLAY")
        if hasAtlas(FRAME_ATLAS) then
            frame:SetAtlas(FRAME_ATLAS)
            frame:SetAllPoints()
        else
            frame:SetTexture("Interface\\Buttons\\UI-Quickslot2")
            frame:SetPoint("CENTER")
            button.classicFrame = frame
        end
        button.frame = frame

        local selected = button:CreateTexture(nil, "OVERLAY", nil, 1)
        selected:SetTexture("Interface\\Buttons\\UI-ActionButton-Border")
        selected:SetBlendMode("ADD")
        selected:SetPoint("CENTER")
        selected:Hide()
        button.selected = selected

        local favorite = button:CreateTexture(nil, "OVERLAY")
        favorite:SetSize(14, 14)
        favorite:SetPoint("TOPRIGHT", button, "TOPRIGHT", 0, 0)
        favorite:SetTexture("Interface\\TargetingFrame\\UI-RaidTargetingIcon_1")
        favorite:Hide()
        button.favorite = favorite

        button:SetHighlightTexture("Interface\\Buttons\\ButtonHilight-Square", "ADD")
        button:RegisterForClicks("LeftButtonUp", "RightButtonUp")
        button:SetScript("OnClick", function(self, mouseButton)
            if not self.position then
                return
            end
            if mouseButton == "RightButton" then
                BI.UI.ToggleFavorite(self.position)
            elseif self.onSelect then
                self.onSelect(self.position)
            end
        end)
        button:SetScript("OnDoubleClick", function(self)
            if self.position then
                BI.UI.SelectIcon(self.position)
                BI.UI.UsePosition(self.position)
            end
        end)
        button:SetScript("OnEnter", function(self)
            if type(GameTooltip) ~= "table" or not self.position then
                return
            end
            local id = BI.DB.Get(self.position)
            if not id then
                return
            end
            GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
            GameTooltip:SetText(BI.UI.DisplayName(self.position))
            if BI.Classes and type(BI.Classes.AbilitiesFor) == "function" then
                local abilities = BI.Classes.AbilitiesFor(id)
                for i = 1, math.min(#abilities, 4) do
                    GameTooltip:AddLine(abilities[i], 1, 1, 1, true)
                end
            end
            GameTooltip:AddLine(string.format(BI.L["tooltipId"], id))
            GameTooltip:AddLine(string.format(BI.L["tooltipPath"], BI.DB.Path(id) or ""))
            GameTooltip:Show()
        end)
        button:SetScript("OnLeave", function()
            if type(GameTooltip) == "table" then
                GameTooltip:Hide()
            end
        end)

        buttons[#buttons + 1] = button
    end
end

local function setButton(button, position, onSelect, iconSize)
    button.position = position
    button.onSelect = onSelect
    button:SetSize(iconSize, iconSize)
    if button.classicFrame then
        button.classicFrame:SetSize(iconSize * 66 / 36, iconSize * 66 / 36)
    end
    button.selected:SetSize(iconSize * 62 / 37, iconSize * 62 / 37)
    local id = BI.DB.Get(position)
    button.icon:SetTexture(id)
    if id and BI.Favorites and BI.Favorites.IsFavorite(id) then
        button.favorite:Show()
    else
        button.favorite:Hide()
    end
    markSelected(button, BI.UI.selected == position)
end

local GAP = 4

function BI.Grid.Create(parent, onSelect)
    local grid = setmetatable({
        iconSize = Grid.ClampIconSize(BI.Config.Get("iconSize")),
        parent = parent,
        onSelect = onSelect,
        buttons = {},
        results = {},
        row = 0,
    }, Grid)

    local viewport = CreateFrame("Frame", nil, parent)
    viewport:SetPoint("TOPLEFT", parent, "TOPLEFT", 6, -6)
    viewport:SetPoint("BOTTOMRIGHT", parent, "BOTTOMRIGHT", -26, 6)
    if viewport.SetClipsChildren then
        viewport:SetClipsChildren(true)
    end
    grid.viewport = viewport
    viewport:SetScript("OnSizeChanged", function()
        grid:Resize()
    end)

    -- La barra del juego: la misma de la casa de subastas y las profesiones.
    local bar = CreateFrame("EventFrame", nil, parent, "MinimalScrollBar")
    bar:SetPoint("TOPRIGHT", parent, "TOPRIGHT", -10, -6)
    bar:SetPoint("BOTTOMRIGHT", parent, "BOTTOMRIGHT", -10, 6)
    bar:SetHideIfUnscrollable(true)
    bar:RegisterCallback(BaseScrollBoxEvents.OnScroll, function(_, percentage)
        local row = math.floor((percentage or 0) * (grid.maxRow or 0) + 0.5)
        if row ~= grid.row then
            grid.row = row
            grid:Render()
        end
    end, grid)
    grid.bar = bar

    local function wheel(_, delta)
        grid:ScrollTo(grid.row - delta * 3)
    end
    viewport:EnableMouseWheel(true)
    viewport:SetScript("OnMouseWheel", wheel)
    parent:EnableMouseWheel(true)
    parent:SetScript("OnMouseWheel", wheel)

    return grid
end

function Grid:Layout()
    local width = self.viewport:GetWidth() or 0
    local height = self.viewport:GetHeight() or 0
    local cell = self.iconSize + GAP
    local stride = math.max(1, math.floor((width + GAP) / cell))
    local visibleRows = math.max(1, math.floor((height + GAP) / cell))
    self.stride = stride
    self.visibleRows = visibleRows
    local totalRows = math.ceil(#self.results / stride)
    local maxRow = math.max(0, totalRows - visibleRows)
    self.maxRow = maxRow
    -- Lo que sobra a lo ancho se reparte a los dos lados.
    self.left = math.max(0, math.floor((width - (stride * cell - GAP)) / 2))
    self.row = math.min(self.row, maxRow)
    self.bar:SetVisibleExtentPercentage(visibleRows / math.max(totalRows, 1))
    self.bar:SetPanExtentPercentage(maxRow > 0 and 1 / maxRow or 0)
    self.bar:SetScrollPercentage(maxRow > 0 and self.row / maxRow or 0, true)
end

function Grid:ScrollTo(row)
    local maxRow = self.maxRow or 0
    if maxRow > 0 then
        self.bar:SetScrollPercentage(math.max(0, math.min(row, maxRow)) / maxRow, true)
    end
end

function Grid:Render()
    local stride, visibleRows = self.stride or 1, self.visibleRows or 1
    local cell = self.iconSize + GAP
    local slots = stride * (visibleRows + 1)
    for i = 1, slots do
        local button = self.buttons[i]
        if not button then
            button = CreateFrame("Button", nil, self.viewport)
            initButton(button, self.buttons)
        end
        local position = self.results[self.row * stride + i]
        if position then
            local col = (i - 1) % stride
            local r = math.floor((i - 1) / stride)
            button:ClearAllPoints()
            button:SetPoint("TOPLEFT", self.viewport, "TOPLEFT", self.left + col * cell, -r * cell)
            setButton(button, position, self.onSelect, self.iconSize)
            button:Show()
        else
            button.position = nil
            button:Hide()
        end
    end
    for i = slots + 1, #self.buttons do
        self.buttons[i].position = nil
        self.buttons[i]:Hide()
    end
end

function Grid:SetResults(results)
    self.results = results or {}
    self.row = 0
    self:Layout()
    self:Render()
end

function Grid:Update(results)
    self:SetResults(results)
end

function Grid:Resize()
    self:Layout()
    self:Render()
end

function Grid:SetIconSize(size)
    self.iconSize = Grid.ClampIconSize(size)
    self:Resize()
end

function Grid:RefreshFavorites()
    for i = 1, #self.buttons do
        local button = self.buttons[i]
        local id = button.position and BI.DB.Get(button.position)
        if id and BI.Favorites and BI.Favorites.IsFavorite(id) then
            button.favorite:Show()
        else
            button.favorite:Hide()
        end
    end
end

function Grid:RefreshSelection(position)
    for i = 1, #self.buttons do
        local button = self.buttons[i]
        markSelected(button, button.position == position)
    end
end
