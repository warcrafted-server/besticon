local _, BI = ...
-- Traducción de Claude, sin revisar por hablantes nativos.
-- Las palabras en alemán solo se cargan cuando se usan (ver Search/Index.lua).
BI.AliasLoaders = BI.AliasLoaders or {}
BI.AliasLoaders.deDE = BI.AliasLoaders.deDE or {}

BI.AliasLoaders.deDE[#BI.AliasLoaders.deDE + 1] = function(A)
    A["campfire"] = {"Lagerfeuer", "Feuerstelle", "Feuer", "Lager", "Camping"}
    A["camping"] = {"Zelten", "Lager", "Camping"}
    A["bedroll"] = {"Schlafsack", "Schlafrolle", "schlafen"}
    A["sleeping"] = {"schlafen", "schlafend", "Ruhe"}
    A["tent"] = {"Zelt", "Lager"}
    A["welcoming"] = {"gemütlich", "einladend", "willkommen"}
    A["benefits"] = {"Vorteile", "Boni"}
    A["nearby"] = {"nah", "Nähe"}
    A["camelot"] = {"forever"}
    A["legion"] = {"Legion"}
    A["flour"] = {"Mehl"}
    A["sugar"] = {"Zucker"}
    A["berry"] = {"Beere"}
    A["apple"] = {"Apfel"}
    A["beef"] = {"Rindfleisch", "Fleisch"}
    A["feast"] = {"Festmahl", "Bankett"}
    A["banquet"] = {"Bankett", "Festmahl"}
    A["stew"] = {"Eintopf"}
    A["soup"] = {"Suppe"}
    A["pie"] = {"Kuchen", "Pastete"}
    A["table"] = {"Tisch"}
    A["dagger"] = {"Dolch", "Messer"}
end
