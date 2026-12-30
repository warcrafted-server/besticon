# Changelog

Formato [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/), versionado SemVer.

## [Sin publicar]

## [0.8.0] - 2026-12-30

Novedad: Best Icon en alemán (menor: añade funciones compatibles).

### Añadido
- Alemán: la ventana y las opciones, los nombres de las habilidades y palabras de búsqueda en alemán («Schwert», «Lagerfeuer»…). Las palabras solo se cargan con el juego o el addon en alemán. Traducción de Claude, sin revisar por hablantes nativos.
- Aviso de versión nueva: si alguien de tu hermandad o de tu grupo lleva una más nueva, lo dice la ventana abajo a la izquierda. Solo viaja el número de versión, entre jugadores, y se apaga en las opciones.
- «Lo que viene»: lo primero de las opciones abre una ventana con la versión que tienes, la guía de la web y una lista corta de lo que estamos preparando. También desde la ventana de macros.
- En la ventana de la guía, segunda dirección para copiar: la de las sugerencias de la web, con el addon ya elegido.

### Cambiado
- En la lista de addons del juego, todos los de Campfire Addons salen juntos, y al pasar el ratón por encima se ve la dirección de la web.

## [0.7.1] - 2026-12-27

Parche: otra forma de abrirlo.

### Corregido
- Best Icon se abre también desde el menú de addons del minimapa.

## [0.7.0] - 2026-12-25

Novedad: filtros por especialización, búsqueda por habilidad y opciones (menor: añade funciones compatibles).

### Añadido
- Filtro por especialización dentro de cada clase, y filtros de runas (de una clase o de todas), raciales y profesiones.
- La búsqueda encuentra los iconos por el nombre de la habilidad; se combina con la clase y la categoría.
- Opciones del addon en Opciones > AddOns > Best Icon, con la pestaña lateral del engranaje o con `/besticon opciones`: idioma (el del juego, inglés o español, sin recargar), tamaño de los iconos, restablecer la ventana y botón de Best Icon en la ventana de macros.
- Los nombres de las habilidades se buscan en español y en inglés, sea cual sea el idioma del juego.
- Pestaña lateral de ayuda con la dirección de la guía ilustrada.

### Cambiado
- Cabecera nueva: el buscador arriba, a la derecha del retrato, y debajo los dos filtros, iguales y a la misma altura, con los desplegables del juego.
- Barra de desplazamiento del juego, la de la casa de subastas, en lugar de la pastilla marrón; la cuadrícula queda centrada.
- Icono propio de Best Icon en el retrato de la ventana y en la lista de addons.
- Ventana con el aspecto de la ventana de profesiones del juego: fondo de página y recuadros con el panel del juego.
- Pestañas laterales con el filete del borde bien marcado: el icono va dentro del marco y la máscara del juego lo recorta con el bisel, en lugar de taparlo y salirse por las esquinas.
- Las pestañas Todos, Favoritos e Historial pasan al lateral derecho de la ventana, con icono y nombre al pasar el ratón, como las del libro de hechizos.

### Corregido
- El texto del panel del icono ya no toca la caja de la ruta.
- El fondo de la ventana ya no asoma por la esquina superior izquierda.

## [0.6.0] - 2026-12-17

Novedad: filtro por clase (menor: añade una función compatible).

### Añadido
- Desplegable de clase (las nueve y «Todas las clases») que muestra solo los iconos de sus habilidades, runas y talentos; se combina con la categoría, la búsqueda y las pestañas.
- Nombre de la habilidad y de la clase en el tooltip y en el panel del icono.
- Interfaz y nombres de habilidades en español de México (esMX), que antes se veía en inglés.
- `tools/build_spells.py`: genera los datos de habilidades desde las tablas del juego (build 1.60.1.71427).

## [0.5.0] - 2026-12-05

Novedad: API pública para otros addons (menor: añade una función compatible).

### Añadido
- Global `BestIconAPI` (contrato versión 1) para que otros addons, empezando por MacroWeaver, abran el buscador y reciban el icono elegido: `OpenPicker(opts)` llama a `onSelect(fileDataID, texturePath)` una sola vez o a `onCancel` al cerrar sin elegir, y `ClosePicker()` cierra la selección. En combate devuelve `false, "combat"`; una selección abierta se sustituye llamando antes a su `onCancel`; los errores del otro addon no rompen Best Icon. Este modo no toca el selector de macros ni ninguna macro.
- Mientras otro addon espera un icono, la ventana muestra su título y el botón «Elegir icono» en lugar de «Usar en macro».
- Contrato documentado en `docs/ARQUITECTURA.md` y en el README; pruebas del modo externo en `tests/run_ui_smoke.py`.

## [0.4.2] - 2026-11-20

Parche: cambia el origen de los nombres de los iconos (sin función nueva).

### Cambiado
- Los nombres de los iconos salen ahora de la tabla `ManifestInterfaceData` del propio juego (build 1.60.1.70959) y ya no de la lista comunitaria wow-listfile. Se conserva el mismo catálogo de 27 714 iconos: 27 590 nombres idénticos, 78 cambian solo de mayúsculas y 46 iconos muy recientes que la tabla no lista pasan a llamarse `Icon_<ID>` (se encuentran por su número).
- `tools/build_catalog.py` lee esa tabla en lugar del listfile.

### Añadido
- `tools/check_catalog.py`: busca iconos nuevos del juego y regenera el catálogo (herramienta de desarrollo, no va en el paquete).

### Eliminado
- La dependencia de wow-listfile (sin licencia declarada); `CREDITS.md` y el README citan ahora la tabla de Blizzard.

## [0.4.1] - 2026-11-17

Parche: alineación y rendimiento de carga.

### Corregido
- Los botones «Copiar» del ID y de la ruta quedan alineados: los dos cuadros tienen el mismo ancho.

### Cambiado
- El índice de búsqueda se construye en menos tiempo (en un equipo real, de 3,4 s a 2,1 s) y sin el bloqueo de unos 2 s que producía tirones al abrir la ventana por primera vez: los ordenamientos usan una tabla de IDs en caché y los pasos finales se reparten en varios fotogramas, con 700 iconos por fotograma.
- `/bi debug` muestra los tiempos de construcción del índice y la memoria que usa.

## [0.4.0] - 2026-11-16

Novedad: copiar el ID y la ruta con un botón.

### Añadido
- Botones «Copiar» junto al ID y la ruta en el panel de información: seleccionan el texto para copiarlo con Ctrl+C (el juego no tiene portapapeles).

### Cambiado
- Los cuadros de ID y ruta son de solo lectura: si se escribe en ellos, se restaura el valor.

## [0.3.0] - 2026-11-14

Novedad: acceso desde la ventana de macros.

### Añadido
- Botón «Best Icon» en la ventana principal de macros (`/macro`), en la fila inferior entre Eliminar y Nuevo, con la misma altura y separación que los botones del juego. Abre y cierra el buscador sin pasar por el selector de iconos.
- `/bi debug` también informa del estado de ese botón.

## [0.2.0] - 2026-11-13

Novedad: búsqueda por intención.

### Añadido
- Búsqueda por intención: palabras como «gracias», «saludo», «bienvenida», «ayuda», «fiesta», «amor», «brindis», «victoria», «peligro», «muerte», «paz», «música» o «carta» (y sus equivalentes en inglés) llevan a los iconos que las representan, aunque ningún nombre de icono las contenga. Los conceptos están en `Data/Concepts.lua` y se pueden ampliar sin tocar la lógica.

## [0.1.1] - 2026-11-12

Ajustes visuales (parche: solo cambia el aspecto).

### Cambiado
- Los iconos de la cuadrícula llevan el marco de los botones del juego y la selección usa el resplandor clásico en lugar de un cuadro plano.
- El botón «Best Icon» pasa a la barra inferior del selector de iconos de macros, dentro de la ventana, en lugar de quedar suelto debajo, con capa de dibujo propia para que la barra del selector no lo tape.
- El botón del selector copia la altura y la fila de Aceptar/Cancelar y se recoloca al abrir el selector.
- Tamaño de icono por defecto 40 (antes 36).
- El icono seleccionado se marca con el marco dorado y el resplandor del juego.

### Documentación
- README en inglés y español, con el estado real de las funciones, y notas de versión y descripción de CurseForge (`docs/RELEASE_NOTES.md`, `docs/CURSEFORGE.md`) en inglés y español.

### Corregido
- Rutas de textura del marco y del resplandor mal escapadas, que dejaban la selección invisible.

### Añadido
- `/bi debug`: imprime el estado del botón del selector de macros (visible, capa, posición) para diagnosticar.

## [0.1.0] - 2026-11-10

Primera versión. Probada en el cliente.

### Añadido
- Addon `BestIcon` para WoW Forever (Interface 16001): comandos `/besticon` y `/bi`.
- Catálogo de 27 714 iconos volcado del cliente (build 1.60.1.70862), separado de la lógica y generado con `tools/build_catalog.py`.
- Búsqueda instantánea bilingüe (español e inglés), sin tildes, con plurales, por ID y por ruta; alias en español para el 99 % de los iconos.
- Categorías ampliables (Campamentos, Comida y bebida, Armas, etc.).
- Interfaz con aspecto nativo: marco con retrato, caja de búsqueda, cuadrícula virtualizada propia (marcos y deslizador estándar), panel de información con ID y ruta copiables, ventana movible y redimensionable.
- Favoritos, historial (40), pestañas Todos/Favoritos/Historial y tamaño de icono ajustable, con persistencia.
- Integración con el selector de iconos de macros de Blizzard con instrucciones de respaldo.
- Localización esES/enUS con respaldo.
- Herramientas de desarrollo: `tools/BestIconDump` (volcado en el juego), `tools/build_catalog.py`, `tools/build_vocab.py`.
- Tests fuera del cliente (`tests/run_tests.py`, `tests/run_ui_smoke.py`).
- Licencia WNCL-TP-1.0 (titular WarCrafted) y `CREDITS.md` con el material de terceros (nombres de iconos del listfile comunitario, sin licencia declarada).
- Material de publicación en CurseForge (`docs/curseforge/`) y `tools/package.py` para generar el zip.
- Documentación: README, informe de investigación, arquitectura y cobertura de idiomas.
