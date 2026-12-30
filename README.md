# Best Icon

[English](#english) · [Español](#español)

---

## English

Visual icon browser for **WoW Forever** (build 1.60.1, Interface 16001). Search the 27,714 icons of the client by words in English, Spanish or German and use them in your macros.

### Requirements

- WoW Forever (`_forever_` client, Interface 16001).

### Installation

Install **Best Icon** from the CurseForge app (select your Forever installation), or copy the addon to `World of Warcraft\_forever_\Interface\AddOns\BestIcon\` and restart the game or type `/reload`.

### Usage

Commands: `/besticon` or `/bi` open and close the window; `/besticon options` opens the options and `/besticon help` shows the help.

- **Search:** type in the search box, no Enter needed. English and Spanish are searched together ("campfire", "hoguera", "fogata"…), German words too with the game or the addon in German, ignoring capitals and accents, and plurals work. Ability names ("Sinister Strike"), a numeric ID or a path also work. Concept words work too: "thanks", "hello", "help" or "party" lead to the icons that fit the idea.
- **Category:** the right menu under the search box filters by Camps, Food and drink, Weapons, etc.
- **Class:** the left menu shows only the icons of a class, one of its specializations or its runes; it also has racials and professions; the tooltip and the info panel name the ability.
- **Select:** click an icon to see its preview, name, ID, path, categories and keywords. Use the *Copy* buttons next to the ID and the path, then press Ctrl+C.
- **Favorites:** right-click an icon (or use the panel button). **History:** the last 40 selected icons. Both are in the side tabs, to the right of the window.
- **Icon size:** slider at the bottom right. The window can be moved and resized, and remembers its position and size.
- **Options:** the gear tab opens the page in the game options: window language (English, Spanish or German), icon size, reset the window and the button in the macro window. The book tab gives the address of the [illustrated guide](https://campfire.techmarc.es/besticon).
- **Macros:** open `/macro` and press *Best Icon* (bottom row, next to *New*) to open the finder, or press *New* or *Change Name/Icon* and, with the picker open, use *Use in macro* or double-click an icon. Then confirm in the macro window. If it cannot be applied automatically, the addon tells you what to do and you can copy the ID or path.

### Feature status

| Feature | Status |
|---|---|
| Interface 16001, Lua 5.1 | CONFIRMED |
| Catalog of 27,714 icons (`GetMacroIcons` + `GetMacroItemIcons`) | CONFIRMED |
| Bilingual search, class and specialization filters, categories, favorites, history, tabs, size slider | CONFIRMED (tested in the client) |
| Select the icon in Blizzard's macro picker | CONFIRMED (tested in the client) |
| Assign an icon to a macro through the API (`C_Macro`) | NOT AVAILABLE (only `RunMacroText`, `GetMacroName`, `GetSelectedMacroIcon` exist) |

### API for other addons

Other addons can open the finder and receive the chosen icon through the global `BestIconAPI` (contract version 1):

```lua
local ok, err = BestIconAPI.OpenPicker({
    title = "My addon",                                     -- optional
    onSelect = function(fileDataID, texturePath) end,       -- called once, then the window closes
    onCancel = function() end,                              -- optional: window closed without choosing
})
BestIconAPI.ClosePicker()                                   -- closes it and calls onCancel
```

It returns `false, "combat"` in combat. This mode never touches the macro picker or any macro. Full contract: [docs/ARQUITECTURA.md](docs/ARQUITECTURA.md#api-para-otros-addons) (in Spanish).

Technical details: [docs/INFORME-FASE1.md](docs/INFORME-FASE1.md), [docs/ARQUITECTURA.md](docs/ARQUITECTURA.md) and [docs/COBERTURA-IDIOMAS.md](docs/COBERTURA-IDIOMAS.md) (in Spanish).

### Development

```
pip install lupa
python tests/run_tests.py          # logic: search, aliases, favorites, macros (simulated)
python tests/run_ui_smoke.py       # UI with a simulated client; accepts esES as an argument
```

Development uses a junction `AddOns\BestIconDev` pointing to this folder, with its own `BestIconDev.toc` (ignored by git), so it can live next to the published version; enable only one of them at a time. Data tools are in `tools/` (in-game dump, catalog and vocabulary generation).

### Credits and license

**Best Icon** is developed and maintained by **WarCrafted**.
Copyright (C) 2026 WarCrafted.

Licensed under [WNCL-TP-1.0](LICENSE): free to use, study, modify and share for non-commercial purposes. Selling or any commercial use requires written permission. It covers only original material; third-party components keep their own licenses.

Copies and forks must keep this attribution and link to https://github.com/warcrafted-server/besticon.

#### Third-party material

| Component | Author | License | Link |
| --- | --- | --- | --- |
| Icon file names (`Data/Icons_*.lua`), from the game's own `ManifestInterfaceData` table | Blizzard Entertainment | Not declared for redistribution; they are the game's own file names | https://wago.tools/db2/ManifestInterfaceData |

The icons belong to Blizzard Entertainment and are not distributed: they are read from the game client.

Full credits: [CREDITS.md](CREDITS.md).

---

## Español

Buscador visual de iconos para **WoW Forever** (build 1.60.1, Interface 16001). Busca entre los 27 714 iconos del cliente por palabras en español, inglés o alemán y facilita usarlos en macros.

### Requisitos

- WoW Forever (cliente `_forever_`, Interface 16001).

### Instalación

Instala **Best Icon** desde la app de CurseForge (selecciona tu instalación de Forever), o copia el addon a `World of Warcraft\_forever_\Interface\AddOns\BestIcon\` y reinicia el juego o escribe `/reload`.

### Uso

Comandos: `/besticon` o `/bi` abren y cierran la ventana; `/besticon opciones` abre las opciones y `/besticon help` muestra la ayuda.

- **Buscar:** escribe en la caja de búsqueda, sin pulsar Enter. Funciona en español e inglés a la vez («hoguera», «campfire», «fogata»…), y en alemán con el juego o el addon en alemán, ignora mayúsculas y tildes y acepta plurales. También acepta el nombre de una habilidad («golpe siniestro»), un ID numérico o una ruta. Y palabras de concepto: «gracias», «saludo», «ayuda» o «fiesta» llevan a los iconos que encajan con la idea.
- **Categoría:** el menú de la derecha, bajo el buscador, filtra por Campamentos, Comida y bebida, Armas, etc.
- **Clase:** el menú de la izquierda muestra solo los iconos de una clase, de una de sus especializaciones o de sus runas; también tiene raciales y profesiones; el tooltip y el panel nombran la habilidad.
- **Seleccionar:** clic en un icono para ver su vista previa, nombre, ID, ruta, categorías y palabras clave. Usa los botones *Copiar* junto al ID y la ruta y pulsa Ctrl+C.
- **Favoritos:** clic derecho en un icono (o el botón del panel). **Historial:** los últimos 40 seleccionados. Se consultan en las pestañas laterales, a la derecha de la ventana.
- **Tamaño de icono:** deslizador abajo a la derecha. La ventana se mueve y se redimensiona, y recuerda posición y tamaño.
- **Opciones:** la pestaña del engranaje abre la página en las opciones del juego: idioma de la ventana (español, inglés o alemán), tamaño de los iconos, restablecer la ventana y botón en la ventana de macros. La pestaña del libro da la dirección de la [guía con imágenes](https://campfire.techmarc.es/besticon).
- **Macros:** abre `/macro` y pulsa *Best Icon* (fila inferior, junto a *Nuevo*) para abrir el buscador, o pulsa *Nuevo* o *Cambiar nombre/icono* y, con el selector abierto, usa *Usar en macro* o doble clic sobre un icono. Luego confirma tú en la ventana de macros. Si no se puede aplicar automáticamente, el addon explica qué hacer y puedes copiar el ID o la ruta.

### Estado de las funciones

| Función | Estado |
|---|---|
| Interface 16001 y Lua 5.1 | CONFIRMADA |
| Catálogo de 27 714 iconos (`GetMacroIcons` + `GetMacroItemIcons`) | CONFIRMADA |
| Búsqueda bilingüe, filtros de clase y especialización, categorías, favoritos, historial, pestañas y deslizador de tamaño | CONFIRMADA (probado en el cliente) |
| Fijar el icono en el selector de macros de Blizzard | CONFIRMADA (probado en el cliente) |
| Asignar un icono a una macro con la API (`C_Macro`) | NO DISPONIBLE (solo tiene `RunMacroText`, `GetMacroName`, `GetSelectedMacroIcon`) |

### API para otros addons

Otros addons pueden abrir el buscador y recibir el icono elegido con el global `BestIconAPI` (contrato versión 1):

```lua
local ok, err = BestIconAPI.OpenPicker({
    title = "Mi addon",                                     -- opcional
    onSelect = function(fileDataID, texturePath) end,       -- una sola vez; luego se cierra la ventana
    onCancel = function() end,                              -- opcional: se cerró sin elegir
})
BestIconAPI.ClosePicker()                                   -- la cierra y llama a onCancel
```

En combate devuelve `false, "combat"`. Este modo no toca el selector de macros ni ninguna macro. Contrato completo: [docs/ARQUITECTURA.md](docs/ARQUITECTURA.md#api-para-otros-addons).

Detalles técnicos: [docs/INFORME-FASE1.md](docs/INFORME-FASE1.md), [docs/ARQUITECTURA.md](docs/ARQUITECTURA.md) y [docs/COBERTURA-IDIOMAS.md](docs/COBERTURA-IDIOMAS.md).

### Desarrollo

```
pip install lupa
python tests/run_tests.py          # lógica: búsqueda, alias, favoritos, macros (simulado)
python tests/run_ui_smoke.py       # interfaz con un cliente simulado; admite esES como argumento
```

El desarrollo usa una junction `AddOns\BestIconDev` hacia esta carpeta, con su propio `BestIconDev.toc` (ignorado por git), para convivir con la versión publicada; activa solo una de las dos a la vez. Las herramientas de datos están en `tools/` (volcado en el juego, generación del catálogo y del vocabulario).

### Créditos y licencia

**Best Icon** está desarrollado y mantenido por **WarCrafted**.
Copyright (C) 2026 WarCrafted.

Licencia [WNCL-TP-1.0](LICENSE): puedes usarlo, estudiarlo, modificarlo y compartirlo gratis con fines no comerciales. Venderlo o cualquier uso comercial requiere permiso por escrito. Solo cubre el material propio; los componentes de terceros conservan su licencia.

Las copias y los forks deben conservar esta atribución y enlazar a https://github.com/warcrafted-server/besticon.

#### Material de terceros

| Componente | Autor | Licencia | Enlace |
| --- | --- | --- | --- |
| Nombres de archivo de los iconos (`Data/Icons_*.lua`), de la tabla `ManifestInterfaceData` del propio juego | Blizzard Entertainment | No declarada para su redistribución; son los nombres de archivo del propio juego | https://wago.tools/db2/ManifestInterfaceData |

Los iconos son de Blizzard Entertainment y no se distribuyen: se leen del cliente del juego.

Créditos completos: [CREDITS.md](CREDITS.md).
