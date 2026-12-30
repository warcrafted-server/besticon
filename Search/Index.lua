local ADDON, BI = ...

BI.Index = BI.Index or {}

local GENERIC = {
    inv = true, ability = true, spell = true, achievement = true, trade = true,
    classic = true, ui = true, icon = true, icons = true,
}

local function tokenize(name)
    local tokens = {}
    for part in (name or ""):gmatch("[^_]+") do
        local i = 1
        while i <= #part do
            local char = part:sub(i, i)
            if char:match("%d") then
                local j = i
                while j <= #part and part:sub(j, j):match("%d") do
                    j = j + 1
                end
                i = j
            elseif char:match("%u") then
                local j = i
                while j <= #part and part:sub(j, j):match("%u") do
                    j = j + 1
                end
                if part:sub(j, j):match("%l") then
                    if j - 1 > i then
                        tokens[#tokens + 1] = part:sub(i, j - 2)
                        i = j - 1
                    else
                        local k = j
                        while k <= #part and part:sub(k, k):match("%l") do
                            k = k + 1
                        end
                        tokens[#tokens + 1] = part:sub(i, k - 1)
                        i = k
                    end
                else
                    tokens[#tokens + 1] = part:sub(i, j - 1)
                    i = j
                end
            elseif char:match("%l") then
                local j = i
                while j <= #part and part:sub(j, j):match("%l") do
                    j = j + 1
                end
                tokens[#tokens + 1] = part:sub(i, j - 1)
                i = j
            else
                i = i + 1
            end
        end
    end

    local out = {}
    for i = 1, #tokens do
        local token = tokens[i]:lower()
        if not token:match("^%d+$") and #token > 1 and not GENERIC[token] then
            out[#out + 1] = token
        end
    end
    return out
end

local postings = {}
local tokenKeys = {}
local aliasPostings = {}
local aliasKeys = {}
local spellPostings = {}
local spellKeys = {}
local exactSpellPositions = {}
local categorySets = {}
local categoryLists = {}
local allPositions = {}
local totalIcons = 0
local ready = false
local building = false
local pendingDone = {}

-- ids[posicion] = FileDataID, rellenado al indexar: los ordenamientos comparan con un acceso
-- directo en lugar de llamar a BI.DB.Get miles de veces por lista.
local ids = {}

local function byID(a, b)
    return (ids[a] or 0) < (ids[b] or 0)
end

local function addPosting(key, position)
    local list = postings[key]
    if not list then
        list = {}
        postings[key] = list
        tokenKeys[#tokenKeys + 1] = key
    end
    list[#list + 1] = position
end

local function indexIcon(position)
    local id, name = BI.DB.Get(position)
    ids[position] = id or 0
    if not name then
        return
    end
    local seen = {}
    local tokens = tokenize(name)
    for i = 1, #tokens do
        local key = BI.Stem(BI.Normalize(tokens[i]))
        if key ~= "" and not seen[key] then
            seen[key] = true
            addPosting(key, position)
        end
    end
end

local function isWordVariant(a, b)
    if a == b then
        return true
    end
    if #a < #b then
        a, b = b, a
    end
    return #b >= 3 and #a - #b <= 1 and a:sub(1, #b) == b
end

-- Alias words are shared by several tokens; keeping the primary translation and
-- folding plural variants stops common synonyms from flooding every result.
-- Las palabras en alemán solo se cargan con el juego o el addon en alemán: en otro
-- idioma ocuparían memoria y se mezclarían con los resultados.
local function pendingAliases()
    local loaders = BI.AliasLoaders and BI.AliasLoaders.deDE
    local client = GetLocale and GetLocale()
    if loaders and (client == "deDE" or BI.locale == "deDE") then
        return loaders
    end
end

local function loadAliases()
    local loaders = pendingAliases()
    if not loaders then
        return
    end
    BI.Aliases = BI.Aliases or {}
    BI.Aliases.deDE = BI.Aliases.deDE or {}
    for i = 1, #loaders do
        loaders[i](BI.Aliases.deDE)
    end
    BI.AliasLoaders.deDE = nil
end

local function buildAliases()
    loadAliases()
    aliasPostings = {}
    aliasKeys = {}
    local info = {}
    for _, localeAliases in pairs(BI.Aliases or {}) do
        for token, aliases in pairs(localeAliases) do
            local tokenKey = BI.Stem(BI.Normalize(token))
            if postings[tokenKey] then
                for rank = 1, #aliases do
                    local words = BI.Normalize(aliases[rank]):gmatch("[%w]+")
                    for word in words do
                        if #word > 2 then
                            local key = BI.Stem(word)
                            local entry = info[key]
                            if not entry then
                                entry = { ranks = {} }
                                info[key] = entry
                                aliasKeys[#aliasKeys + 1] = key
                            end
                            local previous = entry.ranks[tokenKey]
                            if not previous or rank < previous then
                                entry.ranks[tokenKey] = rank
                            end
                        end
                    end
                end
            end
        end
    end

    for i = 1, #aliasKeys do
        local key = aliasKeys[i]
        local ranks = info[key].ranks
        local best = 100
        for _, rank in pairs(ranks) do
            if rank < best then
                best = rank
            end
        end

        local selected = {}
        local chosen
        local chosenSize = -1
        local tied = 0
        for tokenKey, rank in pairs(ranks) do
            if rank == best then
                tied = tied + 1
                local size = #postings[tokenKey]
                if size > chosenSize or (size == chosenSize and tokenKey < chosen) then
                    chosen = tokenKey
                    chosenSize = size
                end
            end
        end
        -- With several equally primary translations, prefer the most common token.
        if tied > 1 then
            selected[chosen] = true
        else
            for tokenKey, rank in pairs(ranks) do
                if rank == best then
                    selected[tokenKey] = true
                end
            end
        end
        for tokenKey in pairs(ranks) do
            if not selected[tokenKey] then
                for chosenKey in pairs(selected) do
                    if isWordVariant(tokenKey, chosenKey) then
                        selected[tokenKey] = true
                        break
                    end
                end
            end
        end

        local set = {}
        for tokenKey in pairs(selected) do
            local list = postings[tokenKey]
            for p = 1, #list do
                set[list[p]] = true
            end
        end
        local list = {}
        for position in pairs(set) do
            list[#list + 1] = position
        end
        table.sort(list, byID)
        aliasPostings[key] = list
    end
end

-- Concept words (Data/Concepts.lua) behave like aliases, but each one reaches
-- the icons of several tokens at once and is merged with any alias of the same word.
local function buildConcepts()
    for _, concept in ipairs(BI.Concepts or {}) do
        local set = {}
        for i = 1, #concept.icons do
            local list = postings[BI.Stem(BI.Normalize(concept.icons[i]))]
            if list then
                for p = 1, #list do
                    set[list[p]] = true
                end
            end
        end
        for w = 1, #concept.words do
            local key = BI.Stem(BI.Normalize(concept.words[w]))
            local merged = {}
            local known = aliasPostings[key]
            if known then
                for p = 1, #known do
                    merged[known[p]] = true
                end
            else
                aliasKeys[#aliasKeys + 1] = key
            end
            for position in pairs(set) do
                merged[position] = true
            end
            local list = {}
            for position in pairs(merged) do
                list[#list + 1] = position
            end
            table.sort(list, byID)
            aliasPostings[key] = list
        end
    end
end

local function buildCategories()
    categorySets = {}
    categoryLists = {}
    local used = {}
    for _, category in ipairs(BI.Categories or {}) do
        if category.key ~= "misc" then
            local set = {}
            for i = 1, #category.tokens do
                local key = BI.Stem(BI.Normalize(category.tokens[i]))
                local list = postings[key]
                if list then
                    for p = 1, #list do
                        set[list[p]] = true
                        used[list[p]] = true
                    end
                end
            end
            categorySets[category.key] = set
        end
    end

    local misc = {}
    for position = 1, totalIcons do
        if not used[position] then
            misc[position] = true
        end
    end
    categorySets["misc"] = misc

    for _, category in ipairs(BI.Categories or {}) do
        local set = categorySets[category.key]
        if set then
            local list = {}
            for position in pairs(set) do
                list[#list + 1] = position
            end
            table.sort(list, byID)
            categoryLists[category.key] = list
        end
    end
    if not categoryLists["misc"] then
        local list = {}
        for position in pairs(misc) do
            list[#list + 1] = position
        end
        table.sort(list, byID)
        categoryLists["misc"] = list
    end
end

local function buildAllPositions()
    allPositions = {}
    for position = 1, totalIcons do
        allPositions[position] = position
    end
    table.sort(allPositions, byID)
end

local ENGLISH_CLASS_NAMES = {
    WARRIOR = "Warrior", PALADIN = "Paladin", HUNTER = "Hunter", ROGUE = "Rogue",
    PRIEST = "Priest", SHAMAN = "Shaman", MAGE = "Mage", WARLOCK = "Warlock",
    DRUID = "Druid",
}

local function normalizePhrase(text)
    local out = BI.Normalize(text or ""):gsub("%s+", " ")
    return (out:gsub("^%s+", ""):gsub("%s+$", ""))
end

-- Ability and class names are indexed apart from aliases so their words are
-- never pruned by the alias synonym reduction.
local function buildSpells()
    local sets = {}
    local keys = {}
    local exactSets = {}
    local exactKeys = {}

    local function ensureSet(key)
        local set = sets[key]
        if not set then
            set = {}
            sets[key] = set
            keys[#keys + 1] = key
        end
        return set
    end

    local function addName(name, position)
        local text = BI.Normalize(name)
        for word in text:gmatch("[%w]+") do
            if #word > 2 then
                ensureSet(BI.Stem(word))[position] = true
            end
        end
        local phrase = normalizePhrase(name)
        if phrase ~= "" then
            local set = exactSets[phrase]
            if not set then
                set = {}
                exactSets[phrase] = set
                exactKeys[#exactKeys + 1] = phrase
            end
            set[position] = true
        end
    end

    local names = type(BI.SpellNames) == "table" and BI.SpellNames or {}
    local nameTables = {}
    local seenLocales = {}
    local function addLocale(locale)
        if not locale or seenLocales[locale] then
            return
        end
        local tbl = names[locale]
        if type(tbl) == "table" then
            seenLocales[locale] = true
            nameTables[#nameTables + 1] = tbl
        end
    end
    addLocale(BI.locale or "enUS")
    addLocale("enUS")
    if not seenLocales.esMX then
        addLocale("esES")
    end

    local data = type(BI.ClassSpells) == "table" and BI.ClassSpells or {}
    local tokens = {}
    if type(BI.Classes) == "table" and type(BI.Classes.Order) == "table" then
        for i = 1, #BI.Classes.Order do
            tokens[#tokens + 1] = BI.Classes.Order[i]
        end
    else
        for token in pairs(data) do
            tokens[#tokens + 1] = token
        end
        table.sort(tokens)
    end

    local positionByIcon = {}
    local function addEntryNames(spellID, iconID)
        local position = positionByIcon[iconID]
        if position == nil then
            local _, _, found = BI.DB.GetByID(iconID)
            position = found or false
            positionByIcon[iconID] = position
        end
        if position then
            for n = 1, #nameTables do
                local name = nameTables[n][spellID]
                if type(name) == "string" and name ~= "" then
                    addName(name, position)
                end
            end
        end
        return position
    end

    local classSets = {}
    for t = 1, #tokens do
        local token = tokens[t]
        local spells = data[token]
        if type(spells) == "table" then
            local classSet = {}
            classSets[token] = classSet
            for i = 1, #spells do
                local entry = spells[i]
                if type(entry) == "table" and entry[1] and entry[2] then
                    local position = addEntryNames(entry[1], entry[2])
                    if position then
                        classSet[position] = true
                    end
                end
            end
        end
    end

    local groups = type(BI.SkillGroups) == "table" and BI.SkillGroups or {}
    for _, groupKey in ipairs({ "racials", "professions" }) do
        local spells = groups[groupKey]
        if type(spells) == "table" then
            for i = 1, #spells do
                local entry = spells[i]
                if type(entry) == "table" and entry[1] and entry[2] then
                    addEntryNames(entry[1], entry[2])
                end
            end
        end
    end

    for token, classSet in pairs(classSets) do
        local labels = {}
        local localized = type(BI.L) == "table" and BI.L["class_" .. token]
        if type(localized) == "string" and localized ~= "class_" .. token then
            labels[#labels + 1] = localized
        end
        if ENGLISH_CLASS_NAMES[token] then
            labels[#labels + 1] = ENGLISH_CLASS_NAMES[token]
        end
        local seenLabels = {}
        for l = 1, #labels do
            local phrase = normalizePhrase(labels[l])
            if phrase ~= "" and not seenLabels[phrase] then
                seenLabels[phrase] = true
                for word in phrase:gmatch("[%w]+") do
                    if #word > 2 then
                        local set = ensureSet(BI.Stem(word))
                        for position in pairs(classSet) do
                            set[position] = true
                        end
                    end
                end
            end
        end
    end

    spellPostings = {}
    for i = 1, #keys do
        local key = keys[i]
        local list = {}
        for position in pairs(sets[key]) do
            list[#list + 1] = position
        end
        table.sort(list, byID)
        spellPostings[key] = list
    end
    spellKeys = keys

    exactSpellPositions = {}
    for i = 1, #exactKeys do
        local phrase = exactKeys[i]
        local list = {}
        for position in pairs(exactSets[phrase]) do
            list[#list + 1] = position
        end
        table.sort(list, byID)
        exactSpellPositions[phrase] = list
    end
end

-- Mediciones para /bi debug: ms de cada tramo (la pausa más larga es lo que nota el jugador).
local stats = {}

local function nowMs()
    if type(debugprofilestop) == "function" then
        return debugprofilestop()
    end
    if type(os) == "table" and type(os.clock) == "function" then
        return os.clock() * 1000
    end
    return 0
end

local function memoryKb()
    return collectgarbage("count")
end

-- Pasos finales: en segundo plano se ejecuta uno por fotograma para no congelar el juego.
local finishSteps = {
    { "aliasesMs", buildAliases },
    { "conceptsMs", buildConcepts },
    { "categoriesMs", buildCategories },
    { "spellsMs", buildSpells },
    { "positionsMs", buildAllPositions },
}

local function runFinishStep(i)
    local step = finishSteps[i]
    local t0 = nowMs()
    step[2]()
    stats[step[1]] = nowMs() - t0
    stats.finishMs = (stats.finishMs or 0) + stats[step[1]]
end

local function markReady()
    stats.kbAfter = memoryKb()
    ready = true
    building = false
end

local function finish()
    stats.finishMs = 0
    for i = 1, #finishSteps do
        runFinishStep(i)
    end
    markReady()
end

function BI.Index.Stats()
    return stats
end
local function reset()
    postings = {}
    tokenKeys = {}
    aliasPostings = {}
    aliasKeys = {}
    spellPostings = {}
    spellKeys = {}
    exactSpellPositions = {}
    categorySets = {}
    categoryLists = {}
    allPositions = {}
    ready = false
end

-- Al cambiar de idioma: si faltan palabras por cargar, la próxima búsqueda rehace el índice.
function BI.Index.Refresh()
    if ready and pendingAliases() then
        reset()
    end
end

function BI.Index.BuildSync()
    reset()
    ids = {}
    totalIcons = BI.DB.Count()
    for position = 1, totalIcons do
        indexIcon(position)
    end
    finish()
end

function BI.Index.BuildAsync(onDone)
    if ready then
        if onDone then
            onDone()
        end
        return
    end
    if building then
        if onDone then
            pendingDone[#pendingDone + 1] = onDone
        end
        return
    end
    if type(C_Timer) ~= "table" or type(C_Timer.After) ~= "function" then
        BI.Index.BuildSync()
        if onDone then
            onDone()
        end
        return
    end

    building = true
    reset()
    totalIcons = BI.DB.Count()
    ids = {}
    local position = 1
    stats = { kbBefore = memoryKb(), startMs = nowMs(), chunkMaxMs = 0, chunks = 0 }

    local function step()
        local chunkStart = nowMs()
        local last = position + 699
        if last > totalIcons then
            last = totalIcons
        end
        for i = position, last do
            indexIcon(i)
        end
        position = last + 1
        local took = nowMs() - chunkStart
        stats.chunks = stats.chunks + 1
        if took > stats.chunkMaxMs then
            stats.chunkMaxMs = took
        end
        if position <= totalIcons then
            C_Timer.After(0, step)
        else
            stats.finishMs = 0
            local function finishStep(i)
                if i <= #finishSteps then
                    runFinishStep(i)
                    C_Timer.After(0, function()
                        finishStep(i + 1)
                    end)
                    return
                end
                markReady()
                stats.totalMs = nowMs() - stats.startMs
                if onDone then
                    onDone()
                end
                for k = 1, #pendingDone do
                    pendingDone[k]()
                end
                pendingDone = {}
            end
            C_Timer.After(0, function()
                finishStep(1)
            end)
        end
    end

    C_Timer.After(0, step)
end

function BI.Index.IsReady()
    return ready
end

function BI.Index.TokenKeys()
    return tokenKeys
end

function BI.Index.AliasKeys()
    return aliasKeys
end

function BI.Index.TokenPostings(token)
    return postings[BI.Stem(BI.Normalize(token))]
end

function BI.Index.AliasPostings(token)
    return aliasPostings[BI.Stem(BI.Normalize(token))]
end

function BI.Index.SpellKeys()
    return spellKeys
end

function BI.Index.SpellPostings(token)
    return spellPostings[token] or spellPostings[BI.Stem(BI.Normalize(token))]
end

function BI.Index.ExactSpellPositions(name)
    return exactSpellPositions[normalizePhrase(name)] or {}
end

function BI.Index.CategoryPositions(key)
    return categoryLists[key] or {}
end

function BI.Index.AllPositions()
    return allPositions
end

function BI.Index.InCategory(key, position)
    local set = categorySets[key]
    return set ~= nil and set[position] == true
end

function BI.Index.TokensForName(name)
    return tokenize(name)
end

function BI.Index.CategoriesOf(position)
    local out = {}
    for _, category in ipairs(BI.Categories or {}) do
        local set = categorySets[category.key]
        if set and set[position] then
            out[#out + 1] = category.key
        end
    end
    return out
end
