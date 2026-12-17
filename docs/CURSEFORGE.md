# Best Icon

**Find the right icon in seconds.** Best Icon is a visual icon browser for **World of Warcraft: Forever**. Type what you are looking for, in **English or Spanish**, and see every matching icon at once, with its ID and texture path ready to copy.

Perfect for macros and for anyone who has ever scrolled the default macro icon list wondering where the campfire went.

## Features

- **Instant bilingual search.** Type "campfire", "hoguera" or "fogata" and get the same icons. English and Spanish are searched together; accents, capitals and plurals do not matter. You can also search by numeric ID or by texture path.
- **Search by intent.** Type "thanks", "hello", "help" or "party" and get the icons that fit the idea, even when no icon is named after the word. Also works in Spanish: "gracias", "saludo", "ayuda", "fiesta".
- **27,714 icons from your own client**, each with a readable name. Nothing is downloaded; the icons are read from the game.
- **Visual grid** with the game's own icon frame, adjustable icon size, mouse wheel scrolling and a resizable, movable window that remembers its position.
- **Info panel** with a large preview, name, ID, path, categories and keywords. *Copy* buttons next to the ID and the path select the text, so you only press Ctrl+C. Handy for pasting IDs into other addons.
- **Class filter:** pick a class to see only the icons of its abilities, runes and talents, with the ability name on each icon. No need to know the file name of Sinister Strike.
- **Categories:** camps, food and drink, weapons, armor, magic, fire, water, nature, creatures, professions, mounts, pets and more.
- **Favorites and history:** right-click an icon to favorite it; the last 40 icons you picked are kept.
- **Macro helper:** a *Best Icon* button in the macro window opens the finder in one click. With the macro icon picker open, press *Use in macro* or double-click an icon and Best Icon selects it for you. You still confirm in the macro window.
- **For addon authors:** other addons can open the finder and receive the chosen icon through the global BestIconAPI (MacroWeaver already does). Contract in the [architecture notes](https://github.com/warcrafted-server/besticon/blob/main/docs/ARQUITECTURA.md#api-para-otros-addons).
- **Native look.** Built with the game's own frame templates so it sits next to the macro window as if it were part of the UI.
- **Translated interface:** English and Spanish, with automatic fallback.

## Usage

1. Type **/bi** or **/besticon** to open or close the window.
2. Type a word, an ID or a path. Results appear as you type.
3. Click an icon to see its details. Right-click to favorite it.
4. Open **/macro** and press *Best Icon* (bottom row) to open the finder from the macro window. Or press *New* or *Change Name/Icon*, then press *Use in macro* (or double-click an icon).

## Notes

- Made for WoW Forever (Interface 16001). It is not meant for Retail, Classic Era or other clients.
- Applying an icon to a macro is not possible through the game API, so Best Icon drives the standard icon picker instead. You confirm in the macro window; if the icon cannot be applied it tells you in chat and you can copy the ID or path.
- Icon names are the game's own file names, taken from its data tables (see credits). Icons themselves belong to Blizzard Entertainment and are never redistributed.

## Feedback

Bugs and ideas: https://github.com/warcrafted-server/besticon/issues

## License

The license selector on this page only offers standard licenses, so it shows the closest one. The terms that apply are those of [WNCL-TP-1.0](https://github.com/warcrafted-server/besticon/blob/main/LICENSE): free to use, study, modify and share for non-commercial purposes. Selling or any commercial use requires written permission. Third-party material (icon names) keeps its own terms; see [CREDITS](https://github.com/warcrafted-server/besticon/blob/main/CREDITS.md).

---

# Best Icon (Español)

**Encuentra el icono que buscas en segundos.** Best Icon es un buscador visual de iconos para **World of Warcraft: Forever**. Escribe lo que buscas, en **español o inglés**, y verás todos los iconos que coinciden, con su ID y su ruta listos para copiar.

## Características

- **Búsqueda bilingüe instantánea:** «hoguera», «fogata» o «campfire» dan los mismos iconos. Ignora tildes, mayúsculas y plurales, y acepta ID numérico o ruta.
- **Búsqueda por intención:** escribe «gracias», «saludo», «ayuda» o «fiesta» y salen los iconos que encajan con la idea, aunque ningún icono se llame así. También en inglés: «thanks», «hello», «help».
- **27 714 iconos de tu propio cliente**, cada uno con nombre legible.
- **Cuadrícula visual** con el marco de iconos del propio juego, tamaño ajustable, rueda del ratón y ventana movible y redimensionable.
- **Panel de información** con vista previa, nombre, ID, ruta, categorías y palabras clave, con botones *Copiar* junto al ID y la ruta: seleccionan el texto y solo falta pulsar Ctrl+C. Útil para pegar IDs en otros addons.
- **Filtro por clase:** elige una clase y verás solo los iconos de sus habilidades, runas y talentos, con el nombre de la habilidad en cada uno. No hace falta saber cómo se llama el archivo de Golpe siniestro.
- **Categorías, favoritos** (clic derecho) **e historial** de los últimos 40.
- **Ayuda para macros:** un botón *Best Icon* en la ventana de macros abre el buscador con un clic. Con el selector de iconos de macros abierto, pulsa *Usar en macro* o haz doble clic en un icono; tú confirmas en la ventana de macros.
- **Para autores de addons:** otros addons pueden abrir el buscador y recibir el icono elegido con el global BestIconAPI (MacroWeaver ya lo usa). Contrato en las [notas de arquitectura](https://github.com/warcrafted-server/besticon/blob/main/docs/ARQUITECTURA.md#api-para-otros-addons).
- **Aspecto nativo**, con las plantillas del propio juego, e interfaz en español e inglés.

## Uso

**/bi** o **/besticon** abre y cierra la ventana. Escribe una palabra, un ID o una ruta; clic en un icono para ver sus datos y clic derecho para marcarlo como favorito.

Hecho para WoW Forever (Interface 16001). La API del juego no permite asignar iconos a macros, así que Best Icon selecciona el icono en el selector estándar y tú confirmas.
