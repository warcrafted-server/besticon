local ADDON, BI = ...

BI.UI = BI.UI or {}

local frame
local searchBox
local categoryButton
local categoryKey
local classButton
local classKey
local specLine
local statusText
local windowGrid
local info
local warned = {}
local activeTab = 1
local slider
local sizeLabel
-- Selection requested by another addon through BestIconAPI: { onSelect, onCancel, title }.
local external

local function setTitle(text)
    if frame and type(frame.SetTitle) == "function" then
        return pcall(frame.SetTitle, frame, text)
    end
    if frame and frame.title then
        frame.title:SetText(text)
        return true
    end
    return false
end

local function updateUseButton()
    if info and info.useButton then
        info.useButton:SetText(BI.L[external and "externalUse" or "macroUse"])
    end
end

local function restoreMode()
    setTitle(BI.L["frameTitle"])
    updateUseButton()
end

-- A client's error is reported but never propagates into Best Icon.
local function safeCall(fn, ...)
    if type(fn) ~= "function" then
        return
    end
    local ok, err = pcall(fn, ...)
    if not ok then
        local handler = type(geterrorhandler) == "function" and geterrorhandler()
        if type(handler) == "function" then
            pcall(handler, err)
        else
            print("Best Icon: " .. tostring(err))
        end
    end
end

function BI.UI.NotifyOnce(key, api)
    if warned[key] then
        return
    end
    warned[key] = true
    local format = BI.L["uiApiMissing"]
    if format then
        print(string.format(format, api or key))
    end
end

function BI.UI.DisplayName(pos)
    local name = BI.DB.Name(pos)
    if name then
        return name
    end
    local _, raw = BI.DB.Get(pos)
    return raw and raw:gsub("_", " ") or ""
end

local function createFrame()
    local template = "PortraitFrameTemplate"
    local ok, created = pcall(CreateFrame, "Frame", "BestIconFrame", UIParent, template)
    if not ok or not created then
        template = "BackdropTemplate"
        ok, created = pcall(CreateFrame, "Frame", "BestIconFrame", UIParent, template)
    end
    if not ok then
        return nil
    end
    if template == "PortraitFrameTemplate" and BI.UI.Skin and type(BI.UI.Skin.Background) == "function" then
        pcall(BI.UI.Skin.Background, created)
    end
    return created
end

local function createInset(parent)
    local skin = BI.UI.Skin
    if skin and type(skin.Panel) == "function" then
        local ok, inset = pcall(CreateFrame, "Frame", nil, parent, "BackdropTemplate")
        if not ok or not inset then
            inset = CreateFrame("Frame", nil, parent)
        end
        local paintedOk, painted = pcall(skin.Panel, inset)
        if paintedOk and painted then
            return inset
        end
        -- Skin.Panel ya pintó su respaldo: se descarta este marco para no tapar el recuadro del juego.
        inset:Hide()
    end
    local ok, inset = pcall(CreateFrame, "Frame", nil, parent, "InsetFrameTemplate3")
    if not ok or not inset then
        ok, inset = pcall(CreateFrame, "Frame", nil, parent, "InsetFrameTemplate")
    end
    if not ok or not inset then
        inset = CreateFrame("Frame", nil, parent)
    end
    return inset
end

local function savePosition(self)
    local point, _, _, x, y = self:GetPoint(1)
    BI.Config.Set("point", point)
    BI.Config.Set("x", x)
    BI.Config.Set("y", y)
end

local function saveSize(self)
    BI.Config.Set("width", self:GetWidth())
    BI.Config.Set("height", self:GetHeight())
end

local function restorePosition(self)
    local point = BI.Config.Get("point") or "CENTER"
    local x = BI.Config.Get("x") or 0
    local y = BI.Config.Get("y") or 0
    self:ClearAllPoints()
    self:SetPoint(point, UIParent, point, x, y)
end

local function initialSize()
    local width = BI.Config.Get("width")
    local height = BI.Config.Get("height")
    if not width or (width == 400 and height == 500) or (width == 440 and height == 540) then
        BI.Config.Set("width", 440)
        BI.Config.Set("height", 620)
        return 440, 620
    end
    return width, height
end

local function categoryLabel(key)
    if key then
        return BI.L["cat_" .. key]
    end
    return BI.L["categoryAll"]
end

local function setCategory(key)
    categoryKey = key
    if categoryButton then
        categoryButton:SetText(categoryLabel(key))
    end
    BI.UI.RunSearch()
end

local function cycleCategory()
    local entries = {}
    for _, category in ipairs(BI.Categories or {}) do
        entries[#entries + 1] = category.key
    end
    local index = 0
    for i = 1, #entries do
        if entries[i] == categoryKey then
            index = i
            break
        end
    end
    local nextIndex = (index % (#entries + 1)) + 1
    if nextIndex == 1 then
        setCategory(nil)
    else
        setCategory(entries[nextIndex - 1])
    end
end

local function showCategoryMenu()
    local menuBroken = false
    if type(MenuUtil) == "table" and type(MenuUtil.CreateContextMenu) == "function" then
        local ok = pcall(MenuUtil.CreateContextMenu, categoryButton, function(_, root)
            local function radio(text, isSelected, onClick)
                local added = pcall(root.CreateRadio, root, text, isSelected, onClick)
                if not added then
                    added = pcall(root.CreateRadio, root, text, isSelected, false, onClick)
                end
                if not added then
                    menuBroken = true
                end
            end
            radio(BI.L["categoryAll"], function() return categoryKey == nil end,
                function() setCategory(nil) end)
            for _, category in ipairs(BI.Categories or {}) do
                local key = category.key
                radio(BI.L["cat_" .. key], function() return categoryKey == key end,
                    function() setCategory(key) end)
            end
        end)
        if ok and not menuBroken then
            return
        end
        BI.UI.NotifyOnce("MenuUtil", "MenuUtil")
    end
    cycleCategory()
end

local function classLabel(key, line)
    if key == "RUNES" then
        return BI.L["menuRunesAll"]
    end
    if key == "RACIALS" or key == "PROFESSIONS" then
        local label = BI.L[key == "RACIALS" and "menuRacials" or "menuProfessions"]
        if line then
            local name = BI.Classes and BI.Classes.SpecName and BI.Classes.SpecName(line)
            if name then
                label = label .. ": " .. name
            end
        end
        return label
    end
    if key then
        local label = BI.L["class_" .. key]
        if line == "RUNES" then
            return label .. ": " .. BI.L["menuRunes"]
        end
        if line then
            local name = BI.Classes and BI.Classes.SpecName and BI.Classes.SpecName(line)
            if name then
                label = label .. ": " .. name
            end
        end
        return label
    end
    return BI.L["classAll"]
end

local function refreshClassButton()
    if not classButton then
        return
    end
    local text = classLabel(classKey, specLine)
    if classButton.SetText then
        classButton:SetText(text)
    elseif classButton.label then
        classButton.label:SetText(text)
    end
    classButton:SetSize(specLine and 230 or 180, 24)
end

local function setClass(key, line)
    classKey = key
    specLine = key and line or nil
    refreshClassButton()
    BI.UI.RunSearch()
end

local function cycleClass()
    local entries = {}
    for _, token in ipairs(BI.Classes and BI.Classes.Order or {}) do
        entries[#entries + 1] = token
    end
    local index = 0
    for i = 1, #entries do
        if entries[i] == classKey then
            index = i
            break
        end
    end
    local nextIndex = (index % (#entries + 1)) + 1
    if #entries == 0 or nextIndex > #entries then
        setClass(nil)
    else
        setClass(entries[nextIndex])
    end
end

local function showClassMenu()
    local menuBroken = false
    if type(MenuUtil) == "table" and type(MenuUtil.CreateContextMenu) == "function" then
        local ok = pcall(MenuUtil.CreateContextMenu, classButton, function(_, root)
            local function radio(parent, text, isSelected, onClick)
                local added = pcall(parent.CreateRadio, parent, text, isSelected, onClick)
                if not added then
                    added = pcall(parent.CreateRadio, parent, text, isSelected, false, onClick)
                end
                if not added then
                    menuBroken = true
                end
                return added
            end
            local function addAllRadio()
                radio(root, BI.L["classAll"], function() return classKey == nil end,
                    function() setClass(nil) end)
            end
            local function addFlatClasses()
                for _, token in ipairs(BI.Classes and BI.Classes.Order or {}) do
                    radio(root, BI.L["class_" .. token], function() return classKey == token and specLine == nil end,
                        function() setClass(token, nil) end)
                end
            end
            local function addFlatGroups()
                radio(root, BI.L["menuRunesAll"], function() return classKey == "RUNES" end,
                    function() setClass("RUNES") end)
                radio(root, BI.L["menuRacials"], function() return classKey == "RACIALS" and specLine == nil end,
                    function() setClass("RACIALS") end)
                radio(root, BI.L["menuProfessions"], function() return classKey == "PROFESSIONS" and specLine == nil end,
                    function() setClass("PROFESSIONS") end)
            end
            local function addFlat()
                addAllRadio()
                addFlatClasses()
                addFlatGroups()
            end

            if type(root.CreateButton) == "function" then
                local submenuBroken = false
                local function subRadio(sub, text, isSelected, onClick)
                    local added = pcall(sub.CreateRadio, sub, text, isSelected, onClick)
                    if not added then
                        added = pcall(sub.CreateRadio, sub, text, isSelected, false, onClick)
                    end
                    if not added then
                        submenuBroken = true
                    end
                end
                addAllRadio()
                for _, token in ipairs(BI.Classes and BI.Classes.Order or {}) do
                    local created, sub = pcall(root.CreateButton, root, BI.L["class_" .. token])
                    if not created or not sub or type(sub.CreateRadio) ~= "function" then
                        submenuBroken = true
                        break
                    end
                    subRadio(sub, BI.L["classWhole"], function() return classKey == token and specLine == nil end,
                        function() setClass(token, nil) end)
                    local specs = type(BI.ClassSpecs) == "table" and BI.ClassSpecs[token] or nil
                    for _, lineID in ipairs(specs or {}) do
                        subRadio(sub, BI.Classes.SpecName(lineID) or tostring(lineID),
                            function() return classKey == token and specLine == lineID end,
                            function() setClass(token, lineID) end)
                    end
                    subRadio(sub, BI.L["menuRunes"],
                        function() return classKey == token and specLine == "RUNES" end,
                        function() setClass(token, "RUNES") end)
                    if submenuBroken then
                        break
                    end
                end
                if not submenuBroken then
                    radio(root, BI.L["menuRunesAll"], function() return classKey == "RUNES" end,
                        function() setClass("RUNES") end)
                    local function groupSubmenu(label, key, groupName)
                        local created, sub = pcall(root.CreateButton, root, label)
                        if not created or not sub or type(sub.CreateRadio) ~= "function" then
                            submenuBroken = true
                            return
                        end
                        subRadio(sub, BI.L["menuAll"], function() return classKey == key and specLine == nil end,
                            function() setClass(key) end)
                        local lines = type(BI.GroupLines) == "table" and BI.GroupLines[groupName] or nil
                        for _, lineID in ipairs(lines or {}) do
                            subRadio(sub, BI.Classes.SpecName(lineID) or tostring(lineID),
                                function() return classKey == key and specLine == lineID end,
                                function() setClass(key, lineID) end)
                        end
                    end
                    groupSubmenu(BI.L["menuRacials"], "RACIALS", "racials")
                    groupSubmenu(BI.L["menuProfessions"], "PROFESSIONS", "professions")
                end
                if not submenuBroken then
                    return
                end
                addFlatClasses()
                addFlatGroups()
                return
            end
            addFlat()
        end)
        if ok and not menuBroken then
            return
        end
        BI.UI.NotifyOnce("MenuUtil", "MenuUtil")
    end
    cycleClass()
end

local function createSearchBox(content)
    local ok, box = pcall(CreateFrame, "EditBox", nil, content, "SearchBoxTemplate")
    if not ok or not box then
        BI.UI.NotifyOnce("SearchBoxTemplate", "SearchBoxTemplate")
        ok, box = pcall(CreateFrame, "EditBox", nil, content, "InputBoxTemplate")
    end
    if not ok or not box then
        return nil
    end
    box:SetHeight(24)
    box:SetPoint("TOPLEFT", content, "TOPLEFT", 14, -46)
    box:SetPoint("TOPRIGHT", content, "TOPRIGHT", -144, -46)
    box:SetAutoFocus(false)
    box:SetScript("OnTextChanged", function(self, userInput)
        if type(SearchBoxTemplate_OnTextChanged) == "function" then
            pcall(SearchBoxTemplate_OnTextChanged, self, userInput)
        end
        BI.UI.RunSearch()
    end)
    box:SetScript("OnEscapePressed", function(self)
        self:ClearFocus()
    end)
    return box
end

local function createCategoryButton(content)
    local ok, button = pcall(CreateFrame, "Button", nil, content, "UIPanelButtonTemplate")
    if not ok or not button then
        BI.UI.NotifyOnce("UIPanelButtonTemplate", "UIPanelButtonTemplate")
        button = CreateFrame("Button", nil, content)
        local text = button:CreateFontString(nil, "OVERLAY", "GameFontHighlight")
        text:SetAllPoints()
        button.label = text
    end
    button:SetSize(120, 24)
    button:SetPoint("TOPRIGHT", content, "TOPRIGHT", -12, -44)
    if button.SetText then
        button:SetText(categoryLabel(nil))
    elseif button.label then
        button.label:SetText(categoryLabel(nil))
    end
    button:SetScript("OnClick", showCategoryMenu)
    return button
end

local function createClassButton(content)
    local ok, button = pcall(CreateFrame, "Button", nil, content, "UIPanelButtonTemplate")
    if not ok or not button then
        BI.UI.NotifyOnce("UIPanelButtonTemplate", "UIPanelButtonTemplate")
        button = CreateFrame("Button", nil, content)
        local text = button:CreateFontString(nil, "OVERLAY", "GameFontHighlight")
        text:SetAllPoints()
        button.label = text
    end
    button:SetSize(180, 24)
    button:SetPoint("TOPLEFT", content, "TOPLEFT", 14, -76)
    if button.SetText then
        button:SetText(classLabel(classKey, specLine))
    elseif button.label then
        button.label:SetText(classLabel(classKey, specLine))
    end
    button:SetScript("OnClick", showClassMenu)
    return button
end

local function createResizeGrabber()
    if not frame then
        return
    end
    if type(frame.SetResizable) == "function" then
        pcall(frame.SetResizable, frame, true)
    end
    if type(frame.SetResizeBounds) == "function" then
        pcall(frame.SetResizeBounds, frame, 380, 520, 700, 900)
    end
    local ok, grabber = pcall(CreateFrame, "Button", nil, frame)
    if not ok or not grabber then
        return
    end
    grabber:SetSize(16, 16)
    grabber:SetPoint("BOTTOMRIGHT", frame, "BOTTOMRIGHT", -4, 4)
    grabber:SetNormalTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Up")
    grabber:SetPushedTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Down")
    grabber:SetHighlightTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Highlight")
    grabber:SetScript("OnMouseDown", function()
        if type(frame.StartSizing) == "function" then
            pcall(frame.StartSizing, frame, "BOTTOMRIGHT")
        end
    end)
    grabber:SetScript("OnMouseUp", function()
        if type(frame.StopMovingOrSizing) == "function" then
            pcall(frame.StopMovingOrSizing, frame)
        end
        savePosition(frame)
        saveSize(frame)
        if windowGrid then
            windowGrid:Resize()
        end
    end)
end

local function createSlider(content)
    local ok, created = pcall(CreateFrame, "Slider", nil, content, "MinimalSliderTemplate")
    if not ok or not created then
        BI.UI.NotifyOnce("MinimalSliderTemplate", "MinimalSliderTemplate")
        return
    end
    local setup = pcall(function()
        created:SetSize(120, 16)
        created:SetPoint("BOTTOMRIGHT", content, "BOTTOMRIGHT", -12, 10)
        created:SetMinMaxValues(24, 64)
        if type(created.SetValueStep) == "function" then
            created:SetValueStep(4)
        end
        if type(created.SetObeyStepOnDrag) == "function" then
            created:SetObeyStepOnDrag(true)
        end
        local value = BI.Grid.ClampIconSize(BI.Config.Get("iconSize"))
        sizeLabel = content:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
        sizeLabel:SetPoint("RIGHT", created, "LEFT", -6, 0)
        sizeLabel:SetText(string.format(BI.L["iconSize"], value))
        created:SetValue(value)
        created:SetScript("OnValueChanged", function(_, changed)
            local size = BI.Grid.ClampIconSize(changed)
            sizeLabel:SetText(string.format(BI.L["iconSize"], size))
            if BI.Config.Get("iconSize") ~= size then
                BI.Config.Set("iconSize", size)
                if windowGrid then
                    windowGrid:SetIconSize(size)
                end
            end
        end)
    end)
    if setup then
        slider = created
    else
        BI.UI.NotifyOnce("MinimalSliderTemplate", "MinimalSliderTemplate")
        created:Hide()
    end
end

local TAB_ICONS = {
    "Interface\\Icons\\INV_Misc_Gem_Variety_01",
    "Interface\\Icons\\Spell_Nature_StarFall",
    "Interface\\Icons\\INV_Misc_PocketWatch_01",
    "Interface\\Icons\\INV_Misc_QuestionMark",
}
local tabButtons = {}

local function markTabs()
    for i, tab in ipairs(tabButtons) do
        if i == activeTab then tab.selectedTexture:Show() else tab.selectedTexture:Hide() end
    end
end

local function atlasTexture(parent, layer, atlas)
    local texture = parent:CreateTexture(nil, layer)
    texture:SetAllPoints(parent)
    if texture.SetAtlas then texture:SetAtlas(atlas) end
    return texture
end

local TAB_WIDTH, TAB_HEIGHT = 55, 60
do
    -- Medidas propias del atlas: estirarlo emborrona el filete del borde.
    local info = C_Texture and C_Texture.GetAtlasInfo and C_Texture.GetAtlasInfo("common-sidetab")
    if info and (info.width or 0) > 0 and (info.height or 0) > 0 then TAB_WIDTH, TAB_HEIGHT = info.width, info.height end
end
local TAB_STEP = TAB_HEIGHT - 3
-- Icono dentro del filete, como en las pestañas del juego.
local TAB_ICON = math.floor(TAB_WIDTH * 0.66 + 0.5)

-- La máscara del juego recorta el icono con el bisel de la pestaña.
local function sideTabMask(tab, icon)
    if not (tab.CreateMaskTexture and icon.AddMaskTexture and C_Texture and C_Texture.GetAtlasInfo
        and C_Texture.GetAtlasInfo("common-sidetab-mask")) then return end
    local mask = tab:CreateMaskTexture()
    mask:SetAllPoints(tab)
    mask:SetAtlas("common-sidetab-mask")
    icon:AddMaskTexture(mask)
end

-- Pestañas laterales como las del libro de hechizos y el diario de mazmorras.
local function createTabs()
    local labels = { BI.L["tabAll"], BI.L["tabFavorites"], BI.L["tabHistory"], BI.L["tabHelp"] }
    for i = 1, 4 do
        local tab = CreateFrame("Button", "BestIconFrameTab" .. i, frame)
        tab.label = labels[i]
        tab:SetSize(TAB_WIDTH, TAB_HEIGHT)
        tab:SetPoint("TOPLEFT", frame, "TOPRIGHT", -4, -40 - (i - 1) * TAB_STEP)
        tab.background = atlasTexture(tab, "BACKGROUND", "common-sidetab")
        tab.icon = tab:CreateTexture(nil, "ARTWORK")
        tab.icon:SetSize(TAB_ICON, TAB_ICON)
        tab.icon:SetPoint("CENTER", tab, "CENTER", 0, 0)
        tab.icon:SetTexture(TAB_ICONS[i])
        tab.icon:SetTexCoord(0.07, 0.93, 0.07, 0.93)
        sideTabMask(tab, tab.icon)
        tab.selectedTexture = atlasTexture(tab, "OVERLAY", "common-sidetab-selected")
        tab.selectedTexture:Hide()
        local highlight = atlasTexture(tab, "HIGHLIGHT", "common-sidetab-hover")
        highlight:SetBlendMode("ADD")
        tab:SetScript("OnClick", function()
            -- La ayuda abre su ventana y deja la búsqueda como estaba.
            if i == 4 then BI.OpenWeb("Best Icon", "besticon") return end
            BI.UI.SelectTab(i)
        end)
        tab:SetScript("OnEnter", function(self)
            GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
            GameTooltip:SetText(self.label or "", 1, 1, 1)
            GameTooltip:Show()
        end)
        tab:SetScript("OnLeave", function() GameTooltip:Hide() end)
        tabButtons[i] = tab
    end
    markTabs()
end

local function createContent()
    local content = frame.Inset or frame
    activeTab = tonumber(BI.Config.Get("activeTab")) or 1
    if activeTab < 1 or activeTab > 3 then
        activeTab = 1
    end
    searchBox = createSearchBox(content)
    categoryButton = createCategoryButton(content)
    classButton = createClassButton(content)

    local gridInset = createInset(content)
    gridInset:SetPoint("TOPLEFT", content, "TOPLEFT", 12, -108)
    gridInset:SetPoint("BOTTOMRIGHT", content, "BOTTOMRIGHT", -12, 232)
    windowGrid = BI.Grid.Create(gridInset, function(pos)
        BI.UI.SelectIcon(pos)
    end)

    local infoInset = createInset(content)
    infoInset:SetHeight(190)
    infoInset:SetPoint("BOTTOMLEFT", content, "BOTTOMLEFT", 12, 34)
    infoInset:SetPoint("BOTTOMRIGHT", content, "BOTTOMRIGHT", -12, 34)
    if BI.Info and BI.Info.Create then
        info = BI.Info.Create(infoInset)
    end

    statusText = content:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    statusText:SetPoint("BOTTOMLEFT", content, "BOTTOMLEFT", 12, 12)
    statusText:SetPoint("BOTTOMRIGHT", content, "BOTTOMRIGHT", -176, 12)
    statusText:SetJustifyH("LEFT")
    createSlider(content)
    createTabs()

    local last = BI.Config.Get("lastSelected")
    if last and last > 0 then
        BI.UI.selected = last
        if info then
            info:Show(last)
        end
    end
    if windowGrid then
        windowGrid:Resize()
    end
end

function BI.UI.GetGrid()
    return windowGrid
end

function BI.UI.GetFrame()
    if frame then
        return frame
    end

    frame = createFrame()
    if not frame then
        return nil
    end

    local width, height = initialSize()
    frame:SetSize(width, height)
    frame:SetClampedToScreen(true)
    frame:SetMovable(true)
    frame:EnableMouse(true)
    frame:RegisterForDrag("LeftButton")
    frame:SetScript("OnDragStart", frame.StartMoving)
    frame:SetScript("OnDragStop", function(self)
        self:StopMovingOrSizing()
        savePosition(self)
    end)
    frame:SetScript("OnSizeChanged", function(self)
        saveSize(self)
        if windowGrid then
            windowGrid:Resize()
        end
    end)

    if not setTitle(BI.L["frameTitle"]) then
        frame.title = frame:CreateFontString(nil, "OVERLAY", "GameFontNormalLarge")
        frame.title:SetPoint("TOP", frame, "TOP", 0, -12)
        frame.title:SetText(BI.L["frameTitle"])
    end
    if type(frame.SetPortraitToAsset) == "function" then
        pcall(frame.SetPortraitToAsset, frame, 7808148)
    end

    restorePosition(frame)
    createContent()
    createResizeGrabber()
    frame:SetScript("OnShow", function()
        if windowGrid then
            windowGrid:Resize()
        end
        BI.UI.RunSearch()
    end)

    pcall(frame.HookScript, frame, "OnHide", function()
        if external then
            local closed = external
            external = nil
            restoreMode()
            safeCall(closed.onCancel)
        end
    end)

    table.insert(UISpecialFrames, "BestIconFrame")
    frame:Hide()
    return frame
end

function BI.UI.RunSearch()
    if not BI.Search or not BI.Index then
        return
    end
    if not BI.Index.IsReady() then
        if statusText then
            statusText:SetText(BI.L["indexing"])
        end
        BI.Index.BuildAsync(function()
            BI.UI.RunSearch()
        end)
        return
    end
    local query = searchBox and searchBox:GetText() or ""
    local results = BI.UI.BuildResults(activeTab, query, categoryKey, classKey, specLine)
    if windowGrid then
        windowGrid:Update(results)
    end
    if statusText then
        local empty
        if activeTab == 2 and #BI.Favorites.List() == 0 then
            empty = BI.L["favoritesEmpty"]
        elseif activeTab == 3 and #BI.History.List() == 0 then
            empty = BI.L["historyEmpty"]
        end
        statusText:SetText(empty or string.format(BI.L["statusIcons"], #results))
    end
    if info and BI.UI.selected then
        info:Show(BI.UI.selected)
    end
end

function BI.UI.SelectTab(tab)
    tab = tonumber(tab) or 1
    if tab < 1 or tab > 3 then
        tab = 1
    end
    activeTab = tab
    BI.Config.Set("activeTab", tab)
    markTabs()
    BI.UI.RunSearch()
end

function BI.UI.ToggleFavorite(pos)
    local id = BI.DB.Get(pos)
    if not id then
        return
    end
    BI.Favorites.Toggle(id)
    if windowGrid then
        windowGrid:RefreshFavorites()
    end
    if activeTab == 2 then
        BI.UI.RunSearch()
    elseif info and BI.UI.selected then
        info:Show(BI.UI.selected)
    end
end

function BI.UI.SelectIcon(pos)
    BI.UI.selected = pos
    local id = BI.DB.Get(pos)
    if id then
        BI.History.Add(id)
    end
    BI.Config.Set("lastSelected", pos)
    if windowGrid then
        windowGrid:RefreshSelection(pos)
    end
    if info then
        info:Show(pos)
    end
end

function BI.UI.Toggle()
    local main = BI.UI.GetFrame()
    if not main then
        return
    end
    if main:IsShown() then
        main:Hide()
    else
        main:Show()
    end
end

function BI.UI.IsExternal()
    return external ~= nil
end

function BI.UI.OpenExternal(opts)
    local main = BI.UI.GetFrame()
    if not main then
        return false, "unavailable"
    end
    local previous = external
    external = nil
    if previous then
        safeCall(previous.onCancel)
    end
    external = opts
    setTitle(opts.title or BI.L["frameTitle"])
    updateUseButton()
    if not main:IsShown() then
        main:Show()
    end
    return true
end

function BI.UI.CloseExternal()
    if not external then
        return
    end
    local closed = external
    external = nil
    restoreMode()
    if frame and frame:IsShown() then
        frame:Hide()
    end
    safeCall(closed.onCancel)
end

-- Double click or the Use button: an external client gets the icon; otherwise, the macro selector.
function BI.UI.UsePosition(pos)
    if not external then
        return BI.Macros.UsePosition(pos)
    end
    local id, raw = BI.DB.Get(pos)
    if not id then
        return nil
    end
    BI.History.Add(id)
    local chosen = external
    external = nil
    restoreMode()
    if frame and frame:IsShown() then
        frame:Hide()
    end
    safeCall(chosen.onSelect, id, "Interface\\ICONS\\" .. raw)
    return "external"
end
