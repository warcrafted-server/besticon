local ADDON, BI = ...

-- Página en las opciones del juego (Opciones > AddOns > Best Icon).
BI.Options = {}
BI.Coming = { es = { "Más idiomas" }, en = { "More languages" } }
local category

local function changed(key)
    if key == "language" then
        BI.SetLanguage(BI.Config.Get("language"))
        BI.Index.Refresh()
    elseif key == "iconSize" then
        BI.UI.ApplyIconSize()
    elseif key == "macroButton" then
        BI.Macros.ShowMain()
    end
end

local function register(key, default, label)
    local setting = Settings.RegisterAddOnSetting(category, "BestIcon_" .. key, key, BestIconDB, type(default), label, default)
    setting:SetValueChangedCallback(function() changed(key) end)
    return setting
end

function BI.Options.Register()
    if category or type(Settings) ~= "table" or not Settings.RegisterVerticalLayoutCategory then
        return
    end
    local L, layout = BI.L, nil
    category, layout = Settings.RegisterVerticalLayoutCategory("Best Icon")
    local function header(text)
        layout:AddInitializer(CreateSettingsListSectionHeaderInitializer(text))
    end
    local function button(label, text, click, tip)
        layout:AddInitializer(CreateSettingsButtonInitializer(label, text, click, tip, true))
    end

    button(L["optGuide"], L["optGuideButton"], function() BI.OpenWeb("Best Icon", "besticon") end, L["optGuideTip"])

    header(L["optLook"])
    Settings.CreateDropdown(category, register("language", "auto", L["optLanguage"]), function()
        local box = Settings.CreateControlTextContainer()
        box:Add("auto", L["optLanguageAuto"])
        box:Add("en", "English")
        box:Add("es", "Español")
        box:Add("de", "Deutsch")
        return box:GetData()
    end, L["optLanguageTip"])
    local sizes = Settings.CreateSliderOptions(24, 64, 4)
    sizes:SetLabelFormatter(MinimalSliderWithSteppersMixin.Label.Right)
    Settings.CreateSlider(category, register("iconSize", 40, L["optIconSize"]), sizes)
    button(L["optReset"], L["optResetButton"], BI.UI.ResetWindow)

    header(L["optMacros"])
    Settings.CreateCheckbox(category, register("macroButton", true, L["optMacroButton"]), L["optMacroButtonTip"])

    if BI.Updates then
        local label, tip = BI.Updates.Option()
        Settings.CreateCheckbox(category, Settings.RegisterProxySetting(category, "BestIcon_updates", "boolean", label, true,
            BI.Updates.IsEnabled, BI.Updates.SetEnabled), tip)
    end

    Settings.RegisterAddOnCategory(category)
end

function BI.Options.Open()
    if InCombatLockdown() then
        print(BI.L["optCombat"])
        return
    end
    if category then
        Settings.OpenToCategory(category:GetID())
    end
end
