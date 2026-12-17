local ADDON, BI = ...

BI.Classes = BI.Classes or {}

BI.Classes.Order = {
    "WARRIOR", "PALADIN", "HUNTER", "ROGUE", "PRIEST",
    "SHAMAN", "MAGE", "WARLOCK", "DRUID",
}

local iconSets = {}
local byIcon
local sorted = false

local function buildIndex()
    if byIcon then
        return
    end
    byIcon = {}
    local data = type(BI.ClassSpells) == "table" and BI.ClassSpells or {}
    for classOrder, token in ipairs(BI.Classes.Order) do
        local spells = data[token]
        if type(spells) == "table" then
            for i = 1, #spells do
                local entry = spells[i]
                if type(entry) == "table" and entry[1] and entry[2] then
                    local list = byIcon[entry[2]]
                    if not list then
                        list = {}
                        byIcon[entry[2]] = list
                    end
                    list[#list + 1] = {
                        spellID = entry[1],
                        token = token,
                        kind = tonumber(entry[4]) or 0,
                        classOrder = classOrder,
                    }
                end
            end
        end
    end
end

local function compareEntries(a, b)
    if a.kind ~= b.kind then
        return a.kind < b.kind
    end
    if a.classOrder ~= b.classOrder then
        return a.classOrder < b.classOrder
    end
    return a.spellID < b.spellID
end

local function ensureSorted()
    buildIndex()
    if sorted then
        return
    end
    sorted = true
    for _, list in pairs(byIcon) do
        table.sort(list, compareEntries)
    end
end

local function spellName(spellID)
    local names = BI.SpellNames
    if type(names) ~= "table" then
        return nil
    end
    local current = names[BI.locale or "enUS"]
    local text = type(current) == "table" and current[spellID] or nil
    if not text then
        local fallback = names[BI.fallbackLocale or "enUS"]
        text = type(fallback) == "table" and fallback[spellID] or nil
    end
    return text
end

function BI.Classes.SpecName(lineID)
    local names = BI.SpecNames
    if type(names) ~= "table" then
        return nil
    end
    local current = names[BI.locale or "enUS"]
    local text = type(current) == "table" and current[lineID] or nil
    if not text then
        local fallback = names[BI.fallbackLocale or "enUS"]
        text = type(fallback) == "table" and fallback[lineID] or nil
    end
    return text
end

function BI.Classes.IconSet(classKey, specLine)
    if not classKey then
        return nil
    end
    local cacheKey = classKey
    if specLine ~= nil then
        cacheKey = classKey .. ":" .. tostring(specLine)
    end
    local cached = iconSets[cacheKey]
    if cached then
        return cached
    end
    local set = {}
    local data = type(BI.ClassSpells) == "table" and BI.ClassSpells or {}
    local spells = data[classKey]
    if type(spells) == "table" then
        for i = 1, #spells do
            local entry = spells[i]
            if type(entry) == "table" and entry[2]
                and (specLine == nil or entry[3] == specLine) then
                set[entry[2]] = true
            end
        end
    end
    iconSets[cacheKey] = set
    return set
end

function BI.Classes.AbilitiesFor(iconID, classKey)
    local out = {}
    if not iconID then
        return out
    end
    ensureSorted()
    local entries = byIcon[iconID]
    if not entries then
        return out
    end
    local seen = {}
    for i = 1, #entries do
        local entry = entries[i]
        if not classKey or entry.token == classKey then
            local name = spellName(entry.spellID)
            if name then
                local text = name .. " (" .. BI.L["class_" .. entry.token] .. ")"
                if not seen[text] then
                    seen[text] = true
                    out[#out + 1] = text
                end
            end
        end
    end
    return out
end
