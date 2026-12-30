## 0.8.0 — German / Alemán

**English**

- **Best Icon speaks German:** window, options, ability names on German clients and search words. Try **Schwert** or **Lagerfeuer**. You can also pick **Deutsch** in the options of any client.
- **What's coming:** the first button in the options shows your version, the guide, the suggestions page and what we are preparing.
- **New version notice:** if someone in your guild or group has a newer one, the window tells you. It can be turned off in the options.
- Best Icon also opens from the addon menu by the minimap, and sits with the other Campfire Addons in the game's addon list.
- The German translation has not been reviewed by a native speaker yet. Tell us what sounds wrong.

**Español**

- **Best Icon habla alemán:** ventana, opciones, nombres de habilidades con el juego en alemán y palabras de búsqueda. Prueba **Schwert** o **Lagerfeuer**. También puedes elegir **Deutsch** en las opciones con el juego en otro idioma.
- **Lo que viene:** el primer botón de las opciones enseña tu versión, la guía, la página de sugerencias y lo que estamos preparando.
- **Aviso de versión nueva:** si alguien de tu hermandad o de tu grupo lleva una más nueva, lo dice la ventana. Se apaga en las opciones.
- Best Icon se abre también desde el menú de addons del minimapa y sale junto al resto de Campfire Addons en la lista del juego.
- La traducción al alemán todavía no la ha revisado nadie que hable el idioma. Avísanos de lo que suene raro.

## 0.7.0 — Specialization filters, options and a new window / Filtros por especialización, opciones y ventana nueva

**English**

- **Filter by specialization:** open the class menu, pick **Rogue** and then **Combat**, and see only those icons. Runes, racials and professions have their own filters.
- **Search by ability:** type “Sinister Strike” and get its icon. Ability names work in English and Spanish, whatever the language of your game.
- **Options:** press the gear tab or type **/besticon options**. Choose the language of the window (English or Spanish), the icon size, reset the window, or remove the button from the macro window.
- **New look:** the window now uses the game's own menus, scroll bar and side tabs, with the search box and both filters lined up at the top.
- The book tab gives you the address of the illustrated guide.

**Español**

- **Filtra por especialización:** abre el menú de clase, elige **Pícaro** y después **Combate**, y verás solo esos iconos. Las runas, las raciales y las profesiones tienen su propio filtro.
- **Busca por habilidad:** escribe «golpe siniestro» y sale su icono. Los nombres valen en español y en inglés, tengas el juego como lo tengas.
- **Opciones:** pulsa la pestaña del engranaje o escribe **/besticon opciones**. Elige el idioma de la ventana (español o inglés) y el tamaño de los iconos, restablece la ventana o quita el botón de la ventana de macros.
- **Aspecto nuevo:** la ventana usa los menús, la barra de desplazamiento y las pestañas laterales del propio juego, con el buscador y los dos filtros ordenados arriba.
- La pestaña del libro te da la dirección de la guía con imágenes.

## 0.6.0 — Class filter / Filtro por clase

**English**

- New class menu under the search box: pick a class and see only the icons of its abilities, runes and talents. Looking for Sinister Strike? Choose **Rogue**.
- The tooltip and the info panel now tell you which ability uses each icon.
- It combines with the category, the search box, favorites and history.
- Mexican Spanish clients now get the addon in Spanish.

**Español**

- Nuevo menú de clase bajo el buscador: elige una clase y verás solo los iconos de sus habilidades, runas y talentos. ¿Buscas Golpe siniestro? Elige **Pícaro**.
- El tooltip y el panel del icono dicen ahora qué habilidad usa cada icono.
- Se combina con la categoría, el buscador, los favoritos y el historial.
- Los clientes en español de México ven ahora el addon en español.

## 0.5.0 — API for other addons / API para otros addons

**English**

- New for addon authors: other addons can now open the Best Icon finder and receive the icon the player picks (global BestIconAPI, contract version 1). The first one to use it is MacroWeaver.
- When another addon asks for an icon, the window shows that addon's title and a **Choose icon** button. Double-click an icon or press **Choose icon** to send it back; close the window to cancel.
- This mode never touches the macro picker or your macros. Everything else works as before.

**Español**

- Novedad para autores de addons: otros addons pueden abrir el buscador de Best Icon y recibir el icono que elige el jugador (global BestIconAPI, contrato versión 1). El primero en usarlo es MacroWeaver.
- Cuando otro addon pide un icono, la ventana muestra su título y un botón **Elegir icono**. Haz doble clic en un icono o pulsa **Elegir icono** para enviarlo; cierra la ventana para cancelar.
- Este modo no toca el selector de macros ni tus macros. Todo lo demás funciona igual.

## 0.4.2 — Icon names from the game / Nombres de iconos del propio juego

**English**

- Icon names now come from the game's own data tables instead of a community list. The catalog is the same 27,714 icons and searches work as before.
- A few very recent icons that the game's table does not list appear as **Icon 1234567** and can be found by their number.

**Español**

- Los nombres de los iconos salen ahora de las tablas de datos del propio juego y no de una lista comunitaria. El catálogo son los mismos 27 714 iconos y las búsquedas funcionan igual.
- Unos pocos iconos muy recientes que la tabla del juego no lista aparecen como **Icon 1234567** y se encuentran por su número.

## 0.4.1 — Smoother loading / Carga más suave

**English**

- The first time you open the window, the icon index is now built faster and without the long freeze that caused stutter (about 3.4 s down to 2.1 s on a real client).
- The **Copy** buttons for the ID and the path are now aligned.
- **/bi debug** now reports index timings and memory use.

**Español**

- La primera vez que abres la ventana, el índice de iconos se construye ahora más rápido y sin el bloqueo largo que producía tirones (de unos 3,4 s a 2,1 s en un cliente real).
- Los botones **Copiar** del ID y de la ruta quedan alineados.
- **/bi debug** muestra ahora los tiempos del índice y la memoria que usa.

## 0.4.0 — Copy buttons / Botones de copiar

**English**

- New: **Copy** buttons next to the ID and the path in the info panel. Press one and the text is selected, so you only need Ctrl+C. Handy for pasting icon IDs into other addons.
- The ID and path boxes are now read-only, so an accidental keystroke cannot change them.

**Español**

- Nuevo: botones **Copiar** junto al ID y la ruta en el panel de información. Al pulsarlos el texto queda seleccionado y solo falta Ctrl+C. Útil para pegar IDs de iconos en otros addons.
- Los cuadros de ID y ruta son ahora de solo lectura, así que una tecla pulsada por error no los cambia.

## 0.3.0 — Button in the macro window / Botón en la ventana de macros

**English**

- New: a **Best Icon** button in the main macro window (**/macro**), in the bottom row between *Delete* and *New*. One click opens the finder, with no need to open the icon picker first.
- **/bi debug** now also reports the state of that button.

**Español**

- Nuevo: un botón **Best Icon** en la ventana principal de macros (**/macro**), en la fila inferior entre *Eliminar* y *Nuevo*. Con un clic se abre el buscador, sin tener que abrir antes el selector de iconos.
- **/bi debug** informa también del estado de ese botón.

## 0.2.0 — Search by intent / Búsqueda por intención

**English**

- New: search by intent. Words like "thanks", "hello", "welcome", "help", "party", "love", "cheers", "victory", "danger", "death", "peace", "music" or "letter" now lead to the icons that represent them, even when no icon is named after the word. It works in English and Spanish ("gracias", "saludo", "ayuda"...).
- Example: **thanks** or **gracias** shows gifts, bouquets, flowers and roses.

**Español**

- Nuevo: búsqueda por intención. Palabras como «gracias», «saludo», «bienvenida», «ayuda», «fiesta», «amor», «brindis», «victoria», «peligro», «muerte», «paz», «música» o «carta» llevan ahora a los iconos que las representan, aunque ningún icono se llame así. Funciona en español e inglés («thanks», «hello», «help»...).
- Ejemplo: **gracias** o **thanks** muestran regalos, ramos, flores y rosas.

## 0.1.1 — Visual polish / Ajustes visuales

**English**

- Grid icons now use the game's own button frame, and the selected icon is marked with the classic gold frame and glow.
- The **Best Icon** button moved into the bottom bar of the macro icon picker, matching the height and row of the native buttons.
- Default icon size is now 40.
- Fixed: the selection highlight was invisible because of a bad texture path.
- New: **/bi debug** prints the state of the picker button.

**Español**

- Los iconos de la cuadrícula llevan ahora el marco de los botones del juego, y el icono seleccionado se marca con el marco dorado y el resplandor clásico.
- El botón **Best Icon** pasa a la barra inferior del selector de iconos de macros, con la misma altura y fila que los botones nativos.
- El tamaño de icono por defecto es 40.
- Corregido: el resaltado de la selección era invisible por una ruta de textura mal escrita.
- Nuevo: **/bi debug** muestra el estado del botón del selector.

## 0.1.0 — First release / Primera versión

**English**

- Visual icon finder for WoW Forever: 27,714 icons from the client, each with a readable name.
- Bilingual search (English and Spanish), by ID or by texture path; accents, capitals and plurals do not matter.
- Visual grid, info panel with ID and path, categories, favorites and history.
- Macro helper: select the icon in the standard picker; you confirm in the macro window.
- Commands: **/besticon** and **/bi**.

**Español**

- Buscador visual de iconos para WoW Forever: 27 714 iconos del cliente, cada uno con nombre legible.
- Búsqueda bilingüe (español e inglés), por ID o por ruta; ignora tildes, mayúsculas y plurales.
- Cuadrícula visual, panel de información con ID y ruta, categorías, favoritos e historial.
- Ayuda para macros: selecciona el icono en el selector estándar y tú confirmas en la ventana de macros.
- Comandos: **/besticon** y **/bi**.
