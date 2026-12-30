local ADDON, BI = ...

local stringsByLocale = {}

BI.fallbackLocale = "enUS"
local CLIENT = GetLocale and GetLocale() or "enUS"
BI.locale = CLIENT

function BI.RegisterLocale(locale, strings)
    stringsByLocale[locale] = strings
end

local function lookup(key)
    local current = stringsByLocale[BI.locale]
    if current and current[key] ~= nil then
        return current[key]
    end
    local fallback = stringsByLocale[BI.fallbackLocale]
    if fallback and fallback[key] ~= nil then
        return fallback[key]
    end
    return key
end

BI.L = setmetatable({}, {
    __index = function(_, key)
        return lookup(key)
    end,
})

local watchers = {}

-- Pone los textos fijos de un control ahora y cada vez que cambie el idioma.
function BI.Localize(apply)
    watchers[#watchers + 1] = apply
    apply()
end

-- choice: "auto" (el del juego), "en", "es" o "de".
function BI.SetLanguage(choice)
    if choice == "en" then
        BI.locale = "enUS"
    elseif choice == "es" then
        BI.locale = CLIENT == "esMX" and "esMX" or "esES"
    elseif choice == "de" then
        BI.locale = "deDE"
    else
        BI.locale = CLIENT
    end
    for i = 1, #watchers do
        watchers[i]()
    end
end
