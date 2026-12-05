local ADDON, BI = ...

-- Public contract for other addons (MacroWeaver and others). Documented in docs/ARQUITECTURA.md.
-- Bump `version` only on incompatible changes; the global exists as soon as this file loads.

local function inCombat()
    if type(InCombatLockdown) ~= "function" then
        return false
    end
    local ok, combat = pcall(InCombatLockdown)
    return ok and combat == true
end

local API = {}
API.version = 1

function API.OpenPicker(opts)
    if type(opts) ~= "table" or type(opts.onSelect) ~= "function" then
        return false, "invalid"
    end
    if opts.onCancel ~= nil and type(opts.onCancel) ~= "function" then
        return false, "invalid"
    end
    if inCombat() then
        return false, "combat"
    end
    return BI.UI.OpenExternal({
        onSelect = opts.onSelect,
        onCancel = opts.onCancel,
        title = type(opts.title) == "string" and opts.title or nil,
    })
end

function API.ClosePicker()
    BI.UI.CloseExternal()
end

BestIconAPI = API
BI.API = API
