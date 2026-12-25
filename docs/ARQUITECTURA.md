# Arquitectura de Best Icon

Namespace compartido `local ADDON, BI = ...` en todos los archivos. Orden de carga en `BestIcon.toc`.

| Carpeta | Contenido |
|---|---|
| `Core/` | `API.lua` (global `BestIconAPI`, se carga el último), `Init.lua` (crea `BI.DB`, eventos y comandos), `Config.lua` (`BestIconDB`: posición, tamaño, `iconSize`, `favorites`, `history`, `activeTab`, `lastSelected`), `DB.lua` (acceso al catálogo: `Count`, `Get(pos)`, `GetByID`, `Path`) |
| `Locales/` | `Locale.lua` (`BI.L` con fallback a enUS y luego a la clave), `enUS.lua`, `esES.lua`. Ninguna cadena visible fuera de aquí |
| `Data/` | `Icons_NN.lua` (generados), `Aliases/esES_*.lua` (alias por palabra), `Categories.lua` (reglas por palabra) |
| `Search/` | `Normalize.lua` (minúsculas, sin tildes, plurales), `Index.lua` (índice por palabra, `BuildAsync` por tramos), `Search.lua` (`Run(consulta, categoría)`) |
| `Features/` | `Favorites.lua`, `History.lua`, `Results.lua` (resultados por pestaña, sin interfaz) |
| `Macros/` | `Macros.lua`: `Apply`, `UsePosition` y botón en `MacroPopupFrame` |
| `UI/` | `Main.lua` (ventana, pestañas, búsqueda), `Grid.lua` (cuadrícula virtualizada propia con la barra del juego y botones reciclados), `Info.lua` (panel de información), `Options.lua` (página en las opciones del juego), `Skin.lua` (fondos del juego), `Web.lua` (ayuda con la dirección de la web) |

## Datos

- **Catálogo:** `{FileDataID, "Nombre_De_Ruta"}`, unos 3 000 por archivo. Se regenera con `python tools/build_catalog.py <BestIconDump.lua> <ManifestInterfaceData.csv>`. `ManifestInterfaceData` es una tabla de Blizzard del cliente (ID, ruta y nombre de cada archivo de interfaz); se exporta a CSV de la misma build, por ejemplo desde wago.tools. Los iconos que no lista se nombran `Icon_<ID>`. El volcado sale del juego con `tools/BestIconDump` (`/bidump` y `/reload`; el archivo queda en `WTF/Account/<cuenta>/SavedVariables/BestIconDump.lua`).
- **Iconos nuevos del juego:** `python tools/check_catalog.py` consulta wago.tools, compara la última build de Forever con el catálogo e informa; con `--apply` regenera `Data/Icons_*.lua` y apunta la build en `tools/last_build.txt`. No hace falta abrir el juego: el catálogo son los iconos de `Interface\ICONS` cuyo nombre empieza por `inv_`, `ability_` o `spell_` (coincide exactamente con el selector de macros del cliente). Después: tests, prueba en el juego y release.
- **Alias:** `BI.Aliases.<locale>[palabra_en_ingles] = {sinónimos}`, sin tildes. Para ver qué palabras faltan por traducir, `tools/build_vocab.py` genera `tools/vocab.tsv` con frecuencias.
- **Añadir un idioma:** crear `Data/Aliases/<locale>_NN.lua` y `Locales/<locale>.lua`, y listarlos en el TOC. La búsqueda consulta todos los idiomas cargados.
- **Añadir una categoría:** una entrada en `Data/Categories.lua` y sus textos `cat_<clave>` en `Locales/`.

## Búsqueda

Cada palabra de la consulta se normaliza y se compara con las palabras de la ruta y sus alias: exacta (3), prefijo (2), subcadena de al menos 3 letras (1). Deben casar todas las palabras. Orden: puntuación, nombre más corto, ID. La construcción del índice (unos 1,6 s en Lua de escritorio) se hace por tramos para no bloquear el cliente.

## Integración con macros

`C_Macro` no permite asignar iconos, así que se actúa sobre el selector de Blizzard: `MacroPopupFrame:GetIndexOfIcon` y `IconSelector:SetSelectedIndex`. No se pulsa nunca el botón de aceptar ni se tocan frames protegidos, y no se actúa en combate.

## API para otros addons

Contrato estable para que otros addons (empezando por MacroWeaver) abran el selector y reciban el icono elegido. El global `BestIconAPI` existe en cuanto se carga Best Icon (`Core/API.lua`, último archivo del TOC); el cliente debe declarar `## OptionalDeps: BestIcon` y comprobar `BestIconAPI` antes de usarlo.

| Campo | Contrato |
|---|---|
| `BestIconAPI.version` | Entero, ahora `1`. Solo sube si el contrato cambia de forma incompatible. |
| `BestIconAPI.OpenPicker(opts) -> ok, err` | `opts = { onSelect = function(fileDataID, texturePath) end, onCancel = function() end, title = "..." }`; `onCancel` y `title` son opcionales. Devuelve `true` si abre. |
| `BestIconAPI.ClosePicker()` | Cierra la selección externa si la hay y llama a su `onCancel`. Sin selección abierta no hace nada. |

Comportamiento de `OpenPicker`:

- Abre la ventana en modo «selección para un cliente externo»: título `opts.title` (o «Best Icon») y botón *Elegir icono* en lugar de *Usar en macro*.
- Elegir = doble clic en un icono o el botón *Elegir icono*. Llama a `onSelect(fileDataID, texturePath)` una sola vez (`texturePath` como `Interface\ICONS\<nombre>`), apunta el icono en el historial y cierra la ventana. Un clic simple solo selecciona y muestra el panel de información.
- Cerrar sin elegir (botón de cierre, Escape, `/bi`, `ClosePicker`) llama a `onCancel`.
- Si ya hay una selección externa abierta, se llama antes a su `onCancel` y se sustituye.
- Errores: `false, "combat"` en combate (no abre nada); `false, "invalid"` si falta `onSelect` o `onCancel` no es función; `false, "unavailable"` si no se pudo crear la ventana.
- Los callbacks se ejecutan con `pcall`; un error del cliente se envía a `geterrorhandler()` y no rompe Best Icon.
- Este modo no toca `MacroPopupFrame` ni ninguna macro: solo devuelve el icono. Al salir de él, la ventana vuelve al modo normal.

Ejemplo:

```lua
if BestIconAPI and BestIconAPI.version == 1 then
    local ok, err = BestIconAPI.OpenPicker({
        title = "MacroWeaver",
        onSelect = function(fileDataID, texturePath) MyAddon:SetIcon(fileDataID) end,
        onCancel = function() end,
    })
end
```
