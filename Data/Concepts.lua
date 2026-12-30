local _, BI = ...

-- Búsqueda por intención: palabras que una persona escribe cuando piensa en una idea
-- (gracias, saludo, ayuda...) y que no aparecen en el nombre de ningún icono.
-- Cada concepto reúne esas palabras (español, inglés y alemán, sin tildes) y las palabras de
-- icono del catálogo que mejor lo representan. Se pueden añadir conceptos sin tocar la lógica.
BI.Concepts = {
    {
        words = { "gracias", "agradecer", "agradecimiento", "thanks", "thank", "thankyou", "gratitude",
            "danke", "dankbar", "dankeschon" },
        icons = { "gift", "bouquet", "flower", "rose", "thanksgiving", "cornucopia" },
    },
    {
        words = { "saludo", "saludar", "hola", "hello", "greeting", "greet",
            "hallo", "gruss", "grussen", "begrussung" },
        icons = { "bouquet", "rose", "flower", "kiss" },
    },
    {
        words = { "bienvenida", "bienvenido", "welcome", "willkommen" },
        icons = { "campfire", "tent", "hearthstone", "door" },
    },
    {
        words = { "adios", "despedida", "despedirse", "bye", "goodbye", "farewell",
            "abschied", "tschuss", "verabschieden" },
        icons = { "portal", "hearthstone", "ship", "kiss", "flower" },
    },
    {
        words = { "ayuda", "auxilio", "socorro", "help", "aid", "assist", "hilfe", "helfen", "rettung" },
        icons = { "bandage", "firstaid", "heal", "healing", "flare" },
    },
    {
        words = { "fiesta", "celebracion", "celebrar", "cumpleanos", "felicidades", "felicitar",
            "party", "celebrate", "birthday", "congratulations", "feier", "feiern", "geburtstag", "gluckwunsch" },
        icons = { "cake", "party", "balloon", "firework", "celebration", "gift" },
    },
    {
        words = { "amor", "carino", "love", "liebe", "zuneigung" },
        icons = { "heart", "rose", "kiss", "flower", "bouquet" },
    },
    {
        words = { "brindis", "brindar", "cheers", "toast", "prost", "anstossen", "trinkspruch" },
        icons = { "beer", "ale", "wine", "mug", "goblet", "cup" },
    },
    {
        words = { "victoria", "ganar", "ganador", "victory", "win", "winner",
            "sieg", "sieger", "gewinnen", "gewinner" },
        icons = { "trophy", "crown", "banner", "star", "flag" },
    },
    {
        words = { "peligro", "cuidado", "alerta", "warning", "danger", "alert",
            "gefahr", "vorsicht", "warnung", "achtung" },
        icons = { "skull", "flare", "bell" },
    },
    {
        words = { "muerte", "morir", "muerto", "death", "dead", "tod", "sterben", "tot" },
        icons = { "skull", "grave", "ghost" },
    },
    {
        words = { "paz", "amistad", "amigo", "peace", "friendship", "friend",
            "frieden", "freund", "freundschaft" },
        icons = { "peace", "flower", "rose" },
    },
    {
        words = { "musica", "cancion", "music", "song", "musik", "lied" },
        icons = { "drum", "horn", "bell", "trumpet", "song" },
    },
    {
        words = { "carta", "mensaje", "message", "letter", "brief", "nachricht" },
        icons = { "letter", "note", "scroll", "envelope", "card" },
    },
}
