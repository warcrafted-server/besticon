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
    if classKey == "RUNES" then
        local data = type(BI.ClassSpells) == "table" and BI.ClassSpells or {}
        for _, token in ipairs(BI.Classes.Order) do
            local spells = data[token]
            if type(spells) == "table" then
                for i = 1, #spells do
                    local entry = spells[i]
                    if type(entry) == "table" and entry[2]
                        and (tonumber(entry[4]) or 0) == 1 then
                        set[entry[2]] = true
                    end
                end
            end
        end
    elseif classKey == "RACIALS" or classKey == "PROFESSIONS" then
        local groupKey = classKey == "RACIALS" and "racials" or "professions"
        local spells = type(BI.SkillGroups) == "table" and BI.SkillGroups[groupKey] or nil
        if type(spells) == "table" then
            for i = 1, #spells do
                local entry = spells[i]
                if type(entry) == "table" and entry[2]
                    and (specLine == nil or entry[3] == specLine) then
                    set[entry[2]] = true
                end
            end
        end
    else
        local data = type(BI.ClassSpells) == "table" and BI.ClassSpells or {}
        local spells = data[classKey]
        if type(spells) == "table" then
            for i = 1, #spells do
                local entry = spells[i]
                if type(entry) == "table" and entry[2] then
                    local matches
                    if specLine == nil then
                        matches = true
                    elseif specLine == "RUNES" then
                        matches = (tonumber(entry[4]) or 0) == 1
                    else
                        matches = entry[3] == specLine
                    end
                    if matches then
                        set[entry[2]] = true
                    end
                end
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
    local seen = {}
    local function add(text)
        if text and not seen[text] then
            seen[text] = true
            out[#out + 1] = text
        end
    end
    local isGroup = classKey == "RUNES" or classKey == "RACIALS" or classKey == "PROFESSIONS"
    if not isGroup or classKey == "RUNES" then
        ensureSorted()
        local entries = byIcon[iconID]
        if entries then
            for i = 1, #entries do
                local entry = entries[i]
                if (not classKey or entry.token == classKey)
                    and (classKey ~= "RUNES" or entry.kind == 1) then
                    local name = spellName(entry.spellID)
                    if name then
                        add(name .. " (" .. BI.L["class_" .. entry.token] .. ")")
                    end
                end
            end
        end
    end
    local groups = type(BI.SkillGroups) == "table" and BI.SkillGroups or {}
    local function addGroup(groupKey, token)
        if classKey ~= nil and classKey ~= token then
            return
        end
        local spells = groups[groupKey]
        if type(spells) ~= "table" then
            return
        end
        for i = 1, #spells do
            local entry = spells[i]
            if type(entry) == "table" and entry[2] == iconID then
                local name = spellName(entry[1])
                if name then
                    local line = BI.Classes.SpecName(entry[3])
                    local text = name
                    if line and line ~= name then
                        text = name .. " (" .. line .. ")"
                    end
                    add(text)
                end
            end
        end
    end
    addGroup("racials", "RACIALS")
    addGroup("professions", "PROFESSIONS")
    return out
end
