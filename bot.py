import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = "YOUR_BOT_TOKEN_HERE"

# ─── DATA ─────────────────────────────────────────────────────────────────────

GRAMMAR_TOPICS = {
    "a1": [
        {"id": "a1_g1", "title": "Artikel (der, die, das)", "content": """📚 *Artikel — der, die, das*

Nemis tilida har bir ot 3 ta jinisdan biriga tegishli:

🔵 *Masculin (erkak)* → der
🔴 *Feminin (ayol)* → die
🟢 *Neutrum (o'rta)* → das

*Misollar:*
• der Mann — erkak
• der Tisch — stol
• die Frau — ayol
• die Schule — maktab
• das Kind — bola
• das Buch — kitob

💡 *Eslab qolish uchun:* Har bir so'zni artikli bilan birga o'rganing!"""},
        {"id": "a1_g2", "title": "Sein va Haben fe'llari", "content": """📚 *Sein (bo'lmoq) va Haben (ega bo'lmoq)*

*SEIN:*
• ich bin — men ...man
• du bist — sen ...san
• er/sie/es ist — u ...dir
• wir sind — biz ...miz
• ihr seid — sizlar ...siz
• sie/Sie sind — ular/Siz ...dir

*HABEN:*
• ich habe — menda bor
• du hast — senda bor
• er/sie/es hat — unda bor
• wir haben — bizda bor
• ihr habt — sizlarda bor
• sie/Sie haben — ularda bor

*Misollar:*
• Ich bin Lehrer. — Men o'qituvchiman.
• Er hat ein Auto. — Unda mashina bor."""},
        {"id": "a1_g3", "title": "Nominativ va Akkusativ", "content": """📚 *Nominativ va Akkusativ*

*Nominativ* — gapning egasi (kim? nima?)
*Akkusativ* — to'ldiruvchi (kimi? nimani?)

Artikl o'zgarishi:
| | Nominativ | Akkusativ |
|Mask.| der | den |
|Fem.| die | die |
|Neut.| das | das |

*Misollar:*
• *Der* Mann kauft *den* Tisch.
  Erkak stolni sotib oladi.
• *Die* Frau liest *das* Buch.
  Ayol kitob o'qiydi."""},
        {"id": "a1_g4", "title": "Plural (Ko'plik)", "content": """📚 *Plural — Ko'plik shakli*

Nemis tilida ko'plik turli qo'shimchalar bilan yasaladi:

*-e qo'shimchasi:*
• der Tisch → die Tische (stollar)
• der Tag → die Tage (kunlar)

*-er qo'shimchasi:*
• das Kind → die Kinder (bolalar)
• das Buch → die Bücher (kitoblar)

*-en qo'shimchasi:*
• die Frau → die Frauen (ayollar)
• die Schule → die Schulen (maktablar)

*-s qo'shimchasi:*
• das Auto → die Autos (mashinalar)
• das Foto → die Fotos (fotolar)

💡 Ko'plik artikli har doim *die* bo'ladi!"""},
        {"id": "a1_g5", "title": "W-Fragen (Savol so'zlari)", "content": """📚 *W-Fragen — Savol so'zlari*

• *Wer?* — Kim?
• *Was?* — Nima?
• *Wo?* — Qayerda?
• *Woher?* — Qaerdan?
• *Wohin?* — Qayerga?
• *Wann?* — Qachon?
• *Wie?* — Qanday?
• *Wie viel?* — Qancha?
• *Warum?* — Nima uchun?

*Misollar:*
• Wer ist das? — Bu kim?
• Was machst du? — Sen nima qilyapsan?
• Wo wohnst du? — Sen qayerda yashaysan?
• Wie heißt du? — Isming nima?"""},
    ],
    "a2": [
        {"id": "a2_g1", "title": "Perfekt (O'tgan zamon)", "content": """📚 *Perfekt — O'tgan zamon*

Perfekt = haben/sein + Partizip II

*Partizip II yasalishi:*
ge- + fe'l o'zagi + -t (zaif fe'llar)
ge- + fe'l o'zagi + -en (kuchli fe'llar)

*haben bilan:*
• Ich habe gegessen. — Men edim.
• Er hat geschlafen. — U uxladi.

*sein bilan (harakat fe'llari):*
• Ich bin gegangen. — Men bordim.
• Sie ist gekommen. — U keldi.

*Misollar:*
• Was hast du gestern gemacht?
  Kecha nima qilding?
• Ich habe einen Film gesehen.
  Men film ko'rdim."""},
        {"id": "a2_g2", "title": "Modalverben (Modal fe'llar)", "content": """📚 *Modalverben — Modal fe'llar*

• *können* — qila olmoq
• *müssen* — kerak/shart
• *wollen* — xohlamoq
• *dürfen* — ruxsat bo'lmoq
• *sollen* — aytilgan/kerak
• *möchten* — xohlamoq (muloyim)

*Konjugatsiya (können):*
• ich kann, du kannst, er/sie kann
• wir können, ihr könnt, sie können

*Misollar:*
• Ich kann Deutsch sprechen.
  Men nemischa gapira olaman.
• Du musst lernen.
  Sen o'qishing kerak.
• Darf ich fragen?
  So'rasam bo'ladimi?"""},
        {"id": "a2_g3", "title": "Dativ (Yo'nalish kelishigi)", "content": """📚 *Dativ — III kelishik*

Dativ savoli: *wem?* (kimga?)

Artikl o'zgarishi:
| | Nominativ | Dativ |
|Mask.| der | dem |
|Fem.| die | der |
|Neut.| das | dem |
|Ko'plik| die | den |

*Dativ talab qiluvchi predloglar:*
mit, bei, seit, von, nach, aus, zu, gegenüber

*Misollar:*
• Ich helfe *dem* Mann.
  Men erkakka yordam beraman.
• Sie wohnt bei *ihrer* Mutter.
  U onasi bilan yashaydi."""},
        {"id": "a2_g4", "title": "Komparativ va Superlativ", "content": """📚 *Komparativ va Superlativ*

*Komparativ* (qiyoslash) = sifat + -er
*Superlativ* (eng yuqori daraja) = am + sifat + -sten

*Misollar:*
| Sifat | Komparativ | Superlativ |
|klein (kichik)| kleiner | am kleinsten |
|groß (katta)| größer | am größten |
|schnell (tez)| schneller | am schnellsten |

*Istisnolar:*
• gut → besser → am besten
• viel → mehr → am meisten

*Gapda:*
• Berlin ist *größer als* Bonn.
  Berlin Bonndan kattaroq.
• Das ist *das beste* Restaurant.
  Bu eng yaxshi restoran."""},
        {"id": "a2_g5", "title": "Nebensatz (Qo'shma gap)", "content": """📚 *Nebensatz — Ergash gap*

Ergash gapda fe'l *oxirga* boradi!

*Muhim bog'lovchilar:*
• *weil* — chunki
• *dass* — ...ekanligi
• *wenn* — agar/qachon
• *obwohl* — garchi

*Misollar:*
• Ich lerne Deutsch, *weil* ich in Deutschland arbeiten *will*.
  Men Germaniyada ishlashni xohlaganimdan nemischa o'rganaman.

• Ich weiß, *dass* er krank *ist*.
  Bilaman, u kasal.

• *Wenn* du Zeit *hast*, ruf mich an.
  Vaqting bo'lsa, menga qo'ng'iroq qil."""},
    ],
    "b1": [
        {"id": "b1_g1", "title": "Konjunktiv II (Shart mayli)", "content": """📚 *Konjunktiv II — Shart mayli*

Iltimos, taklif, xayoliy holatlar uchun ishlatiladi.

*Asosiy shakllar:*
• ich *würde* + infinitiv (men ...ar edim)
• du *würdest*, er/sie *würde*
• wir *würden*, ihr *würdet*, sie *würden*

*Muhim fe'llar:*
• sein → wäre (bo'lar edi)
• haben → hätte (bo'lar edi)
• können → könnte (qila olar edi)

*Misollar:*
• Ich *würde* gern reisen.
  Men sayohat qilishni xohlar edim.
• *Könntest* du mir helfen?
  Menga yordam bera olasanmi?
• Wenn ich Zeit *hätte*, käme ich.
  Vaqtim bo'lganda, kelardim."""},
        {"id": "b1_g2", "title": "Passiv (Noaniq shaxs)", "content": """📚 *Passiv — Majhul nisbat*

Passiv = werden + Partizip II

*Present Passiv:*
• Das Buch *wird gelesen*.
  Kitob o'qilmoqda.

*Preteritum Passiv:*
• Das Buch *wurde gelesen*.
  Kitob o'qildi.

*Perfekt Passiv:*
• Das Buch *ist gelesen worden*.
  Kitob o'qilgan.

*Misollar:*
• Das Haus *wird gebaut*.
  Uy qurilmoqda.
• Die Aufgabe *wurde gemacht*.
  Vazifa bajarildi.
• *Von wem* wurde das geschrieben?
  Bu kim tomonidan yozilgan?"""},
        {"id": "b1_g3", "title": "Relativsatz (Aniqlovchi ergash gap)", "content": """📚 *Relativsatz — Aniqlovchi ergash gap*

Narsa yoki odamni aniqroq tavsiflash uchun ishlatiladi.

*Relativpronomen:*
| | Mask. | Fem. | Neut. | Ko'plik |
|Nom.| der | die | das | die |
|Akk.| den | die | das | die |
|Dat.| dem | der | dem | denen |

*Misollar:*
• Der Mann, *der* dort steht, ist mein Vater.
  U yerda turgan erkak mening otam.
• Das Buch, *das* ich lese, ist interessant.
  Men o'qiyotgan kitob qiziqarli.
• Die Frau, *der* ich helfe, ist krank.
  Men yordam berayotgan ayol kasal."""},
        {"id": "b1_g4", "title": "Infinitivkonstruktionen", "content": """📚 *Infinitivkonstruktionen*

*zu + Infinitiv* konstruktsiyasi

*um...zu* — maqsad bildiradi (uchun)
*ohne...zu* — holat bildiradi (siz)
*statt...zu* — o'rniga

*Misollar:*
• Ich lerne Deutsch, *um* in Deutschland *zu* arbeiten.
  Men Germaniyada ishlash *uchun* nemischa o'rganaman.

• Er ging weg, *ohne* etwas *zu* sagen.
  U hech narsa aytmasdan ketdi.

• *Statt zu* lernen, schaut er TV.
  O'qish *o'rniga* u televizor ko'radi.

• Es ist wichtig, Deutsch *zu* lernen.
  Nemischa o'rganish muhim."""},
        {"id": "b1_g5", "title": "Zweiteilige Konnektoren", "content": """📚 *Zweiteilige Konnektoren — Juft bog'lovchilar*

• *sowohl...als auch* — ham...ham
• *weder...noch* — na...na
• *entweder...oder* — yoki...yoki
• *nicht nur...sondern auch* — nafaqat...balki
• *zwar...aber* — to'g'ri...lekin

*Misollar:*
• *Sowohl* Deutsch *als auch* Englisch sind wichtig.
  Ham nemis ham ingliz tili muhim.

• Er spricht *weder* Englisch *noch* Französisch.
  U na inglizcha, na frantsuzcha gapiradi.

• *Entweder* kommst du jetzt, *oder* wir gehen ohne dich.
  Yoki hozir kelasan, yoki biz sensiz ketamiz.

• Sie ist *nicht nur* klug, *sondern auch* fleißig.
  U nafaqat aqlli, balki mehnatkash ham."""},
    ],
}

VOCABULARY = {
    "oila": {
        "title": "👨‍👩‍👧 Oila — Familie",
        "words": [
            ("die Mutter", "ona"), ("der Vater", "ota"), ("die Eltern", "ota-ona"),
            ("der Sohn", "o'g'il"), ("die Tochter", "qiz"), ("das Kind", "bola"),
            ("der Bruder", "aka/uka"), ("die Schwester", "opa/singil"),
            ("der Großvater", "bobo"), ("die Großmutter", "buvi"),
            ("die Großeltern", "buvalar"), ("der Onkel", "amaki/tog'a"),
            ("die Tante", "xola/amma"), ("der Mann", "er/erkak"),
            ("die Frau", "xotin/ayol"), ("verheiratet", "turmush qurgan"),
        ]
    },
    "kocha": {
        "title": "🏙 Ko'cha — Straße",
        "words": [
            ("die Straße", "ko'cha"), ("der Weg", "yo'l"), ("die Kreuzung", "chorrahа"),
            ("die Ampel", "svetofor"), ("der Gehweg", "piyodalar yo'li"),
            ("das Gebäude", "bino"), ("das Geschäft", "do'kon"),
            ("die Bank", "bank"), ("das Krankenhaus", "kasalxona"),
            ("die Schule", "maktab"), ("die Kirche", "cherkov"),
            ("der Park", "bog'"), ("der Platz", "maydon"),
            ("die Brücke", "ko'prik"), ("rechts", "o'ngga"), ("links", "chapga"),
            ("geradeaus", "to'g'ri"), ("nah", "yaqin"), ("weit", "uzoq"),
        ]
    },
    "oziqovqat": {
        "title": "🍎 Oziq-ovqat — Lebensmittel",
        "words": [
            ("das Brot", "non"), ("die Milch", "sut"), ("das Ei", "tuxum"),
            ("der Käse", "pishloq"), ("die Butter", "sariyog'"), ("das Fleisch", "go'sht"),
            ("der Fisch", "baliq"), ("das Gemüse", "sabzavot"), ("das Obst", "meva"),
            ("der Apfel", "olma"), ("die Banane", "banan"), ("die Tomate", "pomidor"),
            ("die Kartoffel", "kartoshka"), ("der Reis", "guruch"), ("die Nudeln", "makaron"),
            ("der Zucker", "shakar"), ("das Salz", "tuz"), ("das Wasser", "suv"),
            ("der Saft", "sharbat"), ("der Kaffee", "qahva"), ("der Tee", "choy"),
        ]
    },
    "uyjoy": {
        "title": "🏠 Uy-joy — Wohnung",
        "words": [
            ("das Haus", "uy"), ("die Wohnung", "kvartira"), ("das Zimmer", "xona"),
            ("die Küche", "oshxona"), ("das Badezimmer", "hammom"), ("das Schlafzimmer", "yotoqxona"),
            ("das Wohnzimmer", "mehmonxona"), ("der Keller", "er osti"), ("der Balkon", "balkon"),
            ("die Tür", "eshik"), ("das Fenster", "deraza"), ("die Treppe", "zina"),
            ("der Tisch", "stol"), ("der Stuhl", "stul"), ("das Bett", "karavot"),
            ("der Schrank", "shkaf"), ("das Sofa", "divan"), ("die Lampe", "chiroq"),
        ]
    },
    "transport": {
        "title": "🚗 Transport — Verkehr",
        "words": [
            ("das Auto", "mashina"), ("der Bus", "avtobus"), ("die Bahn", "poyezd"),
            ("das Fahrrad", "velosiped"), ("das Flugzeug", "samolyot"), ("das Schiff", "kema"),
            ("die U-Bahn", "metro"), ("die Straßenbahn", "tramvay"), ("der Bahnhof", "vokzal"),
            ("der Flughafen", "aeroport"), ("die Haltestelle", "to'xtash joyi"),
            ("das Ticket", "chipta"), ("der Fahrer", "haydovchi"), ("fahren", "bormoq/haydamoq"),
            ("abfahren", "jo'namoq"), ("ankommen", "yetib kelmoq"), ("umsteigen", "almashmoq"),
        ]
    },
    "ish": {
        "title": "💼 Ish — Beruf",
        "words": [
            ("die Arbeit", "ish"), ("der Beruf", "kasb"), ("das Büro", "ofis"),
            ("der Chef", "boshliq"), ("der Kollege", "hamkasb"), ("das Gehalt", "maosh"),
            ("die Stelle", "lavozim"), ("die Bewerbung", "ariza"), ("das Vorstellungsgespräch", "suhbat"),
            ("der Arzt", "shifokor"), ("der Lehrer", "o'qituvchi"), ("der Ingenieur", "muhandis"),
            ("der Kaufmann", "savdogar"), ("der Anwalt", "advokat"), ("der Koch", "oshpaz"),
            ("arbeiten", "ishlаmoq"), ("kündigen", "ishdan ketmoq"), ("einstellen", "ishga olmoq"),
        ]
    },
    "soglik": {
        "title": "🏥 Sog'liq — Gesundheit",
        "words": [
            ("die Gesundheit", "sog'liq"), ("die Krankheit", "kasallik"), ("der Schmerz", "og'riq"),
            ("das Fieber", "isitma"), ("der Husten", "yo'tal"), ("der Schnupfen", "shamollash"),
            ("der Kopfschmerz", "bosh og'rig'i"), ("der Bauchschmerz", "qorin og'rig'i"),
            ("das Medikament", "dori"), ("die Tablette", "tabletka"), ("das Krankenhaus", "kasalxona"),
            ("der Arzt", "shifokor"), ("der Patient", "bemor"), ("die Apotheke", "dorixona"),
            ("krank", "kasal"), ("gesund", "sog'lom"), ("sich erholen", "tuzalmoq"),
        ]
    },
    "fellar": {
        "title": "🔵 Fe'llar — Verben",
        "words": [
            ("gehen", "bormoq/yurmoq"), ("kommen", "kelmoq"), ("fahren", "haydamoq/bormoq"),
            ("fliegen", "uchmoq"), ("laufen", "yugurmoq"), ("stehen", "turmoq"),
            ("sitzen", "o'tirmoq"), ("liegen", "yotmoq"), ("schlafen", "uxlamoq"),
            ("aufwachen", "uyg'onmoq"), ("essen", "eymoq"), ("trinken", "ichmoq"),
            ("kochen", "pishirmoq"), ("kaufen", "sotib olmoq"), ("verkaufen", "sotmoq"),
            ("arbeiten", "ishlаmoq"), ("lernen", "o'rganmoq"), ("studieren", "o'qimoq"),
            ("lesen", "o'qimoq"), ("schreiben", "yozmoq"), ("sprechen", "gapirmoq"),
            ("hören", "eshitmoq"), ("sehen", "ko'rmoq"), ("suchen", "qidirmoq"),
            ("finden", "topmoq"), ("geben", "bermoq"), ("nehmen", "olmoq"),
            ("bringen", "olib kelmoq"), ("helfen", "yordam bermoq"), ("fragen", "so'ramoq"),
            ("antworten", "javob bermoq"), ("denken", "o'ylamoq"), ("verstehen", "tushunmoq"),
            ("wissen", "bilmoq"), ("kennen", "tanishmoq"), ("mögen", "yoqtirishmoq"),
            ("lieben", "sevmoq"), ("wohnen", "yashamoq"), ("heißen", "atalmoq/ismi bo'lmoq"),
        ]
    },
}

STORIES = {
    "a1": [
        {
            "id": "a1_s1",
            "title": "Familie Müller",
            "text": """Familie Müller wohnt in Berlin. Der Vater heißt Thomas. Er ist Lehrer. Die Mutter heißt Anna. Sie ist Ärztin. Sie haben zwei Kinder. Der Sohn heißt Max. Er ist 10 Jahre alt. Die Tochter heißt Lisa. Sie ist 8 Jahre alt. Sie haben auch einen Hund. Der Hund heißt Bello. Die Familie ist glücklich.""",
            "words": [
                ("wohnen", "yashamoq"), ("heißen", "atalmoq"), ("Jahre alt", "yosh"),
                ("auch", "ham"), ("der Hund", "it"), ("glücklich", "baxtli"),
            ],
            "audio_text": "Familie Müller wohnt in Berlin."
        },
        {
            "id": "a1_s2",
            "title": "Im Supermarkt",
            "text": """Anna geht in den Supermarkt. Sie braucht Milch, Brot und Äpfel. Im Supermarkt trifft sie ihre Nachbarin Maria. „Hallo Maria! Wie geht es dir?" „Danke, gut! Und dir?" „Mir geht es auch gut, danke." Anna kauft alles und geht nach Hause. Das Essen kostet 15 Euro.""",
            "words": [
                ("brauchen", "kerak bo'lmoq"), ("treffen", "uchramoq"), ("die Nachbarin", "qo'shni (ayol)"),
                ("alles", "hamma narsa"), ("kosten", "turmoq (narx)"), ("nach Hause", "uyga"),
            ],
            "audio_text": "Anna geht in den Supermarkt."
        },
    ],
    "a2": [
        {
            "id": "a2_s1",
            "title": "Ein freier Tag",
            "text": """Gestern hatte ich einen freien Tag. Ich bin spät aufgewacht und habe gefrühstückt. Dann habe ich meine Freundin angerufen. Wir haben uns im Park getroffen. Das Wetter war wunderschön. Wir haben Eis gegessen und viel geredet. Am Abend bin ich müde nach Hause gegangen. Es war ein toller Tag!""",
            "words": [
                ("frei", "bo'sh"), ("aufwachen", "uyg'onmoq"), ("frühstücken", "nonushta qilmoq"),
                ("anrufen", "qo'ng'iroq qilmoq"), ("sich treffen", "uchrashmoq"),
                ("wunderschön", "ajoyib"), ("müde", "charchagan"), ("toll", "zo'r"),
            ],
            "audio_text": "Gestern hatte ich einen freien Tag."
        },
    ],
    "b1": [
        {
            "id": "b1_s1",
            "title": "Die Bewerbung",
            "text": """Karim hatte endlich eine Einladung zum Vorstellungsgespräch bekommen. Er hatte sich monatelang beworben, ohne Erfolg zu haben. Diesmal bereitete er sich sorgfältig vor. Er zog seinen besten Anzug an und fuhr mit der U-Bahn zum Büro. Das Gespräch verlief gut. Der Chef war beeindruckt von seiner Erfahrung. Eine Woche später erhielt Karim einen Anruf: Er hatte die Stelle bekommen!""",
            "words": [
                ("die Einladung", "taklif"), ("sich bewerben", "ariza bermoq"),
                ("der Erfolg", "muvaffaqiyat"), ("sich vorbereiten", "tayyorlanmoq"),
                ("sorgfältig", "ehtiyotkorlik bilan"), ("beeindruckt", "hayratda"),
                ("die Erfahrung", "tajriba"), ("erhalten", "olmoq"), ("die Stelle", "ish o'rni"),
            ],
            "audio_text": "Karim hatte endlich eine Einladung zum Vorstellungsgespräch bekommen."
        },
    ],
}

TESTS = {
    "a1": [
        {"q": "\"Stol\" nemischa:", "opts": ["der Tisch", "die Tisch", "das Tisch", "der Stuhl"], "ans": 0},
        {"q": "\"Ich ___ Student.\" Bo'sh joyga nima?", "opts": ["bin", "bist", "ist", "sind"], "ans": 0},
        {"q": "Ko'plik artikli qaysi?", "opts": ["der", "die", "das", "den"], "ans": 1},
        {"q": "\"Ona\" nemischa:", "opts": ["der Vater", "das Kind", "die Mutter", "der Bruder"], "ans": 2},
        {"q": "\"Wie ___ du?\" (ism so'rash)", "opts": ["bist", "heißt", "hast", "machst"], "ans": 1},
        {"q": "\"Bola\" nemischa artikli bilan:", "opts": ["der Kind", "die Kind", "das Kind", "den Kind"], "ans": 2},
        {"q": "\"Wir ___ aus Usbekistan.\" ", "opts": ["bin", "bist", "ist", "sind"], "ans": 3},
        {"q": "\"Kitob\" nemischa:", "opts": ["der Buch", "die Buch", "das Buch", "das Bücher"], "ans": 2},
        {"q": "\"Qayerda?\" nemischa:", "opts": ["Wer", "Was", "Wo", "Wie"], "ans": 2},
        {"q": "\"Er ___ einen Bruder.\" ", "opts": ["bin", "hat", "ist", "habe"], "ans": 1},
        {"q": "Akkusativda \"der Mann\" qanday bo'ladi?", "opts": ["der Mann", "die Mann", "den Mann", "dem Mann"], "ans": 2},
        {"q": "\"Salom\" nemischa (rasmiy):", "opts": ["Tschüss", "Hallo", "Guten Tag", "Danke"], "ans": 2},
        {"q": "\"Uy\" nemischa:", "opts": ["die Haus", "das Haus", "der Haus", "den Haus"], "ans": 1},
        {"q": "\"Nima?\" nemischa:", "opts": ["Wer", "Was", "Wo", "Wann"], "ans": 1},
        {"q": "\"Du ___ sehr nett.\" ", "opts": ["bin", "bist", "ist", "seid"], "ans": 1},
    ],
    "a2": [
        {"q": "Perfektda \"gehen\" qanday?", "opts": ["hat gegangen", "ist gegangen", "hat gegenht", "ist gegeht"], "ans": 1},
        {"q": "\"Men qila olaman\" nemischa:", "opts": ["Ich will", "Ich muss", "Ich kann", "Ich darf"], "ans": 2},
        {"q": "Dativda \"der Mann\" qanday?", "opts": ["der Mann", "den Mann", "dem Mann", "des Mannes"], "ans": 2},
        {"q": "\"weil\" ergash gapda fe'l qayerda?", "opts": ["Boshida", "O'rtada", "Oxirida", "Istalgan joyda"], "ans": 2},
        {"q": "\"Yaxshiroq\" nemischa:", "opts": ["gut", "guter", "besser", "am besten"], "ans": 2},
        {"q": "\"Ich habe ___ Film gesehen.\" ", "opts": ["ein", "eine", "einen", "einem"], "ans": 2},
        {"q": "\"müssen\" ning \"du\" shakli:", "opts": ["musst", "muss", "müsst", "müssen"], "ans": 0},
        {"q": "\"Qachon?\" nemischa:", "opts": ["Wo", "Wie", "Wann", "Warum"], "ans": 2},
        {"q": "Perfektda \"essen\" qanday?", "opts": ["hat geesst", "ist gegessen", "hat gegessen", "hat geessen"], "ans": 2},
        {"q": "\"obwohl\" ma'nosi:", "opts": ["chunki", "agar", "garchi", "lekin"], "ans": 2},
        {"q": "\"mit\" qaysi kelishikni boshqaradi?", "opts": ["Nominativ", "Akkusativ", "Dativ", "Genitiv"], "ans": 2},
        {"q": "\"En yaxshi\" nemischa:", "opts": ["gut", "besser", "guter", "am besten"], "ans": 3},
        {"q": "\"dass\" ergash gapda fe'l qayerda?", "opts": ["Boshida", "O'rtada", "Oxirida", "2-o'rinda"], "ans": 2},
        {"q": "\"dürfen\" ma'nosi:", "opts": ["kerak", "xohlamoq", "ruxsat", "qila olmoq"], "ans": 2},
        {"q": "\"Er ist ___ Hause gegangen.\" ", "opts": ["zu", "nach", "bei", "von"], "ans": 1},
    ],
    "b1": [
        {"q": "\"Konjunktiv II\" da \"haben\" qanday?", "opts": ["hatte", "hätte", "habe", "haben"], "ans": 1},
        {"q": "Passiv: \"Das Buch ___ gelesen.\" (hozirgi)", "opts": ["hat", "ist", "wird", "wurde"], "ans": 2},
        {"q": "\"um...zu\" konstruktsiyasi nima bildiradi?", "opts": ["Sabab", "Maqsad", "Shart", "Ziddiyat"], "ans": 1},
        {"q": "Relativpronomen: \"Der Mann, ___ dort steht...\" (Nominativ, mask.)", "opts": ["den", "dem", "der", "die"], "ans": 2},
        {"q": "\"sowohl...als auch\" ma'nosi:", "opts": ["yoki...yoki", "na...na", "ham...ham", "lekin...lekin"], "ans": 2},
        {"q": "\"weder...noch\" ma'nosi:", "opts": ["ham...ham", "na...na", "yoki...yoki", "nafaqat...balki"], "ans": 1},
        {"q": "Passiv o'tgan: \"Das Haus ___ gebaut.\" ", "opts": ["wird", "wurde", "ist", "war"], "ans": 1},
        {"q": "\"ohne...zu\" konstruktsiyasi:", "opts": ["maqsad", "sabab", "-siz", "o'rniga"], "ans": 2},
        {"q": "Konjunktiv II: \"Wenn ich Zeit ___, käme ich.\" ", "opts": ["habe", "hatte", "hätte", "haben"], "ans": 2},
        {"q": "Relativpronomen Dativ fem.: \"Die Frau, ___ ich helfe...\" ", "opts": ["die", "der", "den", "dem"], "ans": 1},
        {"q": "\"nicht nur...sondern auch\" ma'nosi:", "opts": ["na...na", "yoki...yoki", "nafaqat...balki", "ham...ham"], "ans": 2},
        {"q": "\"statt...zu\" konstruktsiyasi:", "opts": ["maqsad", "sabab", "o'rniga", "-siz"], "ans": 2},
        {"q": "Perfekt Passiv: \"Das Buch ___ gelesen worden.\" ", "opts": ["hat", "ist", "wird", "wurde"], "ans": 1},
        {"q": "Konjunktiv II: \"Er ___ gern kommen.\" ", "opts": ["wird", "würde", "wäre", "hätte"], "ans": 1},
        {"q": "\"zwar...aber\" ma'nosi:", "opts": ["ham...ham", "to'g'ri...lekin", "chunki...shuning uchun", "agar...unda"], "ans": 1},
    ],
}

VORBEREITUNG = {
    "schreiben": {
        "teil1": {
            "title": "✍️ Schreiben — Teil 1: Nachricht/Mitteilung",
            "desc": "Qisqa xabar yozish (40-50 so'z). Do'stingizga, qo'shniga yoki hamkasbingizga xabar.",
            "briefe": [
                {
                    "title": "Uchrashuvni bekor qilish",
                    "aufgabe": "Sie können sich heute Abend nicht mit Ihrem Freund treffen. Schreiben Sie ihm eine Nachricht:\n• Warum Sie nicht kommen können\n• Wann Sie sich treffen können\n• Was Sie zusammen machen möchten",
                    "beispiel": "Hallo Jonas,\ntut mir leid, ich kann heute Abend leider nicht kommen. Ich muss noch arbeiten und bin sehr müde. Können wir uns am Samstag treffen? Wir könnten ins Kino gehen oder zusammen kochen. Das wäre toll!\nBis dann,\nKarim"
                },
                {
                    "title": "Yordam so'rash",
                    "aufgabe": "Sie ziehen in eine neue Wohnung. Schreiben Sie Ihrem Freund:\n• Wann Sie umziehen\n• Wobei Sie Hilfe brauchen\n• Was Sie ihm anbieten",
                    "beispiel": "Hey Alex,\nich ziehe am Samstag in meine neue Wohnung um. Kannst du mir helfen? Ich brauche Hilfe beim Tragen der Möbel. Es gibt nicht viel, nur ein Sofa und einige Kartons. Als Dankeschön lade ich dich zum Essen ein! Ich koche dein Lieblingsessen.\nLiebe Grüße,\nKarim"
                },
                {
                    "title": "Tadbir haqida xabar",
                    "aufgabe": "Sie organisieren eine Party. Schreiben Sie Ihrer Freundin:\n• Wann und wo die Party ist\n• Was sie mitbringen soll\n• Was auf der Party geplant ist",
                    "beispiel": "Liebe Sara,\nich mache am Freitag eine Party bei mir zu Hause! Sie beginnt um 19 Uhr. Kannst du etwas zu trinken mitbringen? Wir werden Musik hören, tanzen und leckeres Essen haben. Ich freue mich sehr auf dich!\nBis Freitag,\nKarim"
                },
            ]
        },
        "teil2": {
            "title": "✍️ Schreiben — Teil 2: Forum/Meinung",
            "desc": "Internet forumiga fikr yozish (80-100 so'z). O'z fikringizni asoslang.",
            "briefe": [
                {
                    "title": "Shahar yoki qishloqda yashash",
                    "aufgabe": "In einem Internetforum wird diskutiert: \"Ist es besser, in der Stadt oder auf dem Land zu leben?\"\nSchreiben Sie Ihren Beitrag:\n• Wo Sie wohnen und warum\n• Was die Vorteile Ihres Wohnortes sind\n• Was Sie an Stadt/Land nicht mögen",
                    "beispiel": "Ich lebe in der Stadt und finde das sehr praktisch. In der Stadt gibt es viele Möglichkeiten: gute Verkehrsverbindungen, Geschäfte, Restaurants und Kulturangebote. Man kann alles schnell erreichen, ohne ein Auto zu brauchen. Natürlich ist es manchmal laut und stressig. Aber für mich überwiegen die Vorteile. Auf dem Land ist die Natur schön, aber ich vermisse die Lebendigkeit der Stadt. Außerdem sind die Arbeitsmöglichkeiten in der Stadt besser. Deshalb bevorzuge ich das Stadtleben."
                },
                {
                    "title": "Internet va ijtimoiy tarmoqlar",
                    "aufgabe": "Thema: \"Verbringen junge Menschen zu viel Zeit im Internet?\"\nSchreiben Sie Ihre Meinung:\n• Wie viel Zeit Sie im Internet verbringen\n• Was die Vor- und Nachteile sind\n• Was Sie anderen empfehlen würden",
                    "beispiel": "Ich verbringe täglich etwa 3-4 Stunden im Internet, hauptsächlich für die Arbeit und Kommunikation. Das Internet hat viele Vorteile: Man kann schnell Informationen finden, mit Freunden in Kontakt bleiben und online lernen. Jedoch gibt es auch Nachteile. Viele Menschen vernachlässigen ihre echten sozialen Kontakte und bewegen sich zu wenig. Ich empfehle, bewusst mit der Internetnutzung umzugehen: feste Zeiten setzen und regelmäßig Pausen machen. Balance ist das Wichtigste."
                },
            ]
        },
        "teil3": {
            "title": "✍️ Schreiben — Teil 3: Brief/E-Mail",
            "desc": "Rasmiy yoki yarim rasmiy xat/email (100-150 so'z).",
            "briefe": [
                {
                    "title": "Kurs haqida so'rov",
                    "aufgabe": "Sie möchten einen Deutschkurs besuchen. Schreiben Sie eine E-Mail an die Sprachschule:\n• Welchen Kurs Sie interessiert\n• Wann Sie Zeit haben\n• Was Sie noch wissen möchten (Preis, Größe der Gruppe usw.)",
                    "beispiel": "Sehr geehrte Damen und Herren,\nich bin an einem Deutschkurs auf dem Niveau B2 interessiert. Auf Ihrer Website habe ich gesehen, dass Sie verschiedene Kurse anbieten. Ich hätte gerne mehr Informationen über Ihre Kurse. Ich bin montags bis mittwochs nachmittags verfügbar. Könnten Sie mir bitte mitteilen, wie hoch die Kursgebühren sind und wie viele Teilnehmer in einer Gruppe sind? Außerdem würde mich interessieren, ob die Kurse auch online möglich sind.\nIch freue mich auf Ihre Antwort.\nMit freundlichen Grüßen,\nKarim Toshmatov"
                },
                {
                    "title": "Kvartira haqida e'lon javobi",
                    "aufgabe": "Sie haben eine Wohnungsanzeige gelesen und möchten die Wohnung mieten. Schreiben Sie eine E-Mail:\n• Warum Sie sich für die Wohnung interessieren\n• Informationen über sich\n• Fragen zur Wohnung",
                    "beispiel": "Sehr geehrte Frau Schmidt,\nich schreibe Ihnen bezüglich Ihrer Wohnungsanzeige vom 10. Mai. Die Wohnung interessiert mich sehr, da sie zentral gelegen und bezahlbar ist. Ich bin 28 Jahre alt, arbeite als Ingenieur und bin sehr ordentlich und ruhig. Ich habe keine Haustiere. Darf ich fragen, ob die Wohnung möbliert ist? Gibt es auch einen Kellerraum? Wäre es möglich, die Wohnung diese Woche zu besichtigen?\nVielen Dank für Ihre Zeit.\nMit freundlichen Grüßen,\nKarim Toshmatov"
                },
            ]
        }
    },
    "sprechen": {
        "teil1": {
            "title": "🗣 Sprechen — Teil 1: Über sich erzählen",
            "desc": "O'zingiz haqingizda gapirasiz. Ekzaminator savol beradi.",
            "beispiele": [
                {"thema": "O'zingizni tanishtiring", "text": "Ich heiße Karim Toshmatov. Ich bin 25 Jahre alt und komme aus Usbekistan, aus Samarkand. Ich wohne seit zwei Jahren in Taschkent. Ich studiere Informatik im dritten Jahr. In meiner Freizeit lese ich gern und lerne Sprachen. Ich spreche Usbekisch, Russisch und jetzt lerne ich Deutsch. Mein Traum ist es, in Deutschland zu arbeiten und zu leben."},
                {"thema": "Oilangiz haqida", "text": "Meine Familie ist nicht sehr groß. Wir sind vier Personen: meine Eltern, mein jüngerer Bruder und ich. Mein Vater ist Lehrer und meine Mutter arbeitet als Ärztin. Mein Bruder ist 18 Jahre alt und geht noch zur Schule. Wir wohnen alle zusammen in Samarkand. Wir sind eine sehr enge Familie und treffen uns oft."},
                {"thema": "Hobbilaringiz", "text": "In meiner Freizeit mache ich viele verschiedene Dinge. Am liebsten lese ich Bücher, besonders Romane und Sachbücher über Geschichte. Außerdem treibe ich regelmäßig Sport: Ich gehe dreimal pro Woche joggen. Am Wochenende treffe ich mich gern mit Freunden. Wir gehen manchmal ins Kino oder ins Restaurant. Das Lernen von Fremdsprachen ist auch ein Hobby von mir."},
            ]
        },
        "teil2": {
            "title": "🗣 Sprechen — Teil 2: Gemeinsam planen",
            "desc": "Hamkor bilan biror narsa rejalashtirasiz (3-4 daqiqa).",
            "beispiele": [
                {"thema": "Umumiy do'stga tug'ilgan kun sovg'asi", "text": "Also, was könnten wir unserem Freund schenken? Ich dachte an ein Buch oder vielleicht Konzertkarten. Was meinst du? Wir könnten auch etwas zusammen machen, zum Beispiel ihn zum Essen einladen. Das wäre persönlicher. Oder wir kaufen ihm eine Sporttasche, weil er so viel Sport macht. Was hältst du davon? Sollen wir das Geschenk zusammen kaufen oder separat?"},
                {"thema": "Sinfni birga tozalash", "text": "Wir müssen die Klasse gemeinsam aufräumen. Ich schlage vor, dass wir die Aufgaben aufteilen. Ich könnte die Tafel putzen und den Boden fegen. Kannst du die Fenster putzen und die Stühle hochstellen? Vielleicht sollten wir auch den Abfall rausbringen. Wie viel Zeit haben wir dafür? Wenn wir gut zusammenarbeiten, schaffen wir das in 20 Minuten."},
                {"thema": "Ekskursiyani rejalash", "text": "Wir sollen eine Klassenausfahrt planen. Wohin könnten wir fahren? Ich finde, ein Ausflug in die Natur wäre schön, zum Beispiel in die Berge. Wir könnten wandern und ein Picknick machen. Oder möchtest du lieber eine Stadt besichtigen? Was ist mit dem Transport? Sollen wir mit dem Bus fahren oder mit dem Zug? Und wie lange soll der Ausflug dauern, einen Tag oder zwei Tage?"},
            ]
        },
        "teil3": {
            "title": "🗣 Sprechen — Teil 3: Redemittel",
            "desc": "Foydali iboralar — bular ekzamenda ko'p kerak bo'ladi!",
            "redemittel": [
                ("Fikr bildirish", [
                    "Ich bin der Meinung, dass... — Mening fikrimcha...",
                    "Ich denke/glaube, dass... — O'ylaymanki...",
                    "Meiner Meinung nach... — Mening nuqtai nazarimdan...",
                    "Ich finde, dass... — Menimcha...",
                    "Es scheint mir, dass... — Menga shunday tuyuladiki...",
                ]),
                ("Rozi bo'lish", [
                    "Da haben Sie/hast du Recht. — Siz/sen haqsiz.",
                    "Das stimmt. — Bu to'g'ri.",
                    "Ich bin (völlig) einverstanden. — Men (to'liq) roziman.",
                    "Das sehe ich genauso. — Men ham shunday deb o'ylayman.",
                    "Gute Idee! — Yaxshi g'oya!",
                ]),
                ("Rozi bo'lmaslik", [
                    "Ich bin anderer Meinung. — Mening boshqa fikrim bor.",
                    "Das stimmt nicht ganz. — Bu to'liq to'g'ri emas.",
                    "Ich sehe das anders. — Men buni boshqacha ko'raman.",
                    "Ja, aber... — Ha, lekin...",
                    "Das bezweifle ich. — Men bunga shubhalayman.",
                ]),
                ("Taklif qilish", [
                    "Wir könnten... — Biz ... qilishimiz mumkin.",
                    "Ich schlage vor, dass... — Taklif qilamanki...",
                    "Was halten Sie/hältst du von...? — ... haqida nima deysan?",
                    "Wie wäre es mit...? — ... nima bo'ladi?",
                    "Vielleicht sollten wir... — Balki biz ... qilsak?",
                ]),
                ("Vaqt so'rash", [
                    "Einen Moment bitte. — Bir daqiqa.",
                    "Wie bitte? — Kechirasiz?",
                    "Könnten Sie das wiederholen? — Qaytara olasizmi?",
                    "Was meinen Sie damit? — Buning bilan nimani nazarda tutyapsiz?",
                    "Ich bin mir nicht sicher, aber... — Ishonchim komil emas, lekin...",
                ]),
            ]
        }
    }
}

# ─── HELPERS ──────────────────────────────────────────────────────────────────

def make_keyboard(buttons):
    return InlineKeyboardMarkup([[InlineKeyboardButton(text, callback_data=data)] for text, data in buttons])

def make_row_keyboard(buttons):
    rows = []
    row = []
    for i, (text, data) in enumerate(buttons):
        row.append(InlineKeyboardButton(text, callback_data=data))
        if len(row) == 2:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    return InlineKeyboardMarkup(rows)

# ─── HANDLERS ─────────────────────────────────────────────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = make_keyboard([
        ("🟢 A1 — Boshlang'ich", "level_a1"),
        ("🟡 A2 — Oddiy", "level_a2"),
        ("🟠 B1 — O'rta", "level_b1"),
        ("🎓 B1 Vorbereitung (Goethe/ÖSD)", "level_vorbereitung"),
    ])
    await update.message.reply_text(
        "🇩🇪 *DeutschUz* ga xush kelibsiz!\n\nNemis tilini o'zbek tilida o'rganing.\n\nDarajangizni tanlang:",
        parse_mode="Markdown",
        reply_markup=keyboard
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    # LEVEL SELECTION
    if data in ("level_a1", "level_a2", "level_b1"):
        lvl = data.split("_")[1]
        names = {"a1": "🟢 A1 — Boshlang'ich", "a2": "🟡 A2 — Oddiy", "b1": "🟠 B1 — O'rta"}
        keyboard = make_keyboard([
            ("📝 Grammatika", f"grammar_{lvl}"),
            ("📚 Lug'at", f"vocab_{lvl}"),
            ("📖 Hikoyalar", f"stories_{lvl}"),
            ("🏠 Bosh menyu", "home"),
        ])
        await query.edit_message_text(f"*{names[lvl]}*\n\nNimani o'rganmoqchisiz?", parse_mode="Markdown", reply_markup=keyboard)

    elif data == "level_vorbereitung":
        keyboard = make_keyboard([
            ("✍️ Schreiben", "vorb_schreiben"),
            ("🗣 Sprechen", "vorb_sprechen"),
            ("🏠 Bosh menyu", "home"),
        ])
        await query.edit_message_text("*🎓 B1 Vorbereitung*\n\nGoethe va ÖSD imtihoniga tayyorgarlik.\n\nNimani mashq qilasiz?", parse_mode="Markdown", reply_markup=keyboard)

    elif data == "home":
        keyboard = make_keyboard([
            ("🟢 A1 — Boshlang'ich", "level_a1"),
            ("🟡 A2 — Oddiy", "level_a2"),
            ("🟠 B1 — O'rta", "level_b1"),
            ("🎓 B1 Vorbereitung (Goethe/ÖSD)", "level_vorbereitung"),
        ])
        await query.edit_message_text("🇩🇪 *DeutschUz*\n\nDarajangizni tanlang:", parse_mode="Markdown", reply_markup=keyboard)

    # GRAMMAR
    elif data.startswith("grammar_"):
        lvl = data.split("_")[1]
        topics = GRAMMAR_TOPICS.get(lvl, [])
        buttons = [(t["title"], f"gramtopic_{t['id']}") for t in topics]
        buttons.append(("📊 Testlar", f"test_{lvl}"))
        buttons.append(("🔙 Orqaga", f"level_{lvl}"))
        await query.edit_message_text(f"*📝 Grammatika — {lvl.upper()}*\n\nMavzuni tanlang:", parse_mode="Markdown", reply_markup=make_keyboard(buttons))

    elif data.startswith("gramtopic_"):
        topic_id = data[len("gramtopic_"):]
        lvl = topic_id.split("_")[0]
        topic = next((t for t in GRAMMAR_TOPICS.get(lvl, []) if t["id"] == topic_id), None)
        if topic:
            keyboard = make_keyboard([("🔙 Grammatika", f"grammar_{lvl}")])
            await query.edit_message_text(topic["content"], parse_mode="Markdown", reply_markup=keyboard)

    # TEST
    elif data.startswith("test_") and not data.startswith("test_q"):
        lvl = data.split("_")[1]
        context.user_data["test_lvl"] = lvl
        context.user_data["test_idx"] = 0
        context.user_data["test_score"] = 0
        await send_test_question(query, context)

    elif data.startswith("test_q_"):
        parts = data.split("_")
        lvl = parts[2]
        idx = int(parts[3])
        chosen = int(parts[4])
        questions = TESTS.get(lvl, [])
        correct = questions[idx]["ans"]
        score = context.user_data.get("test_score", 0)
        if chosen == correct:
            score += 1
            context.user_data["test_score"] = score
            result_text = "✅ To'g'ri!"
        else:
            correct_opt = questions[idx]["opts"][correct]
            result_text = f"❌ Noto'g'ri! To'g'ri javob: *{correct_opt}*"

        next_idx = idx + 1
        context.user_data["test_idx"] = next_idx

        if next_idx >= len(questions):
            total = len(questions)
            final_score = context.user_data["test_score"]
            if final_score >= 13:
                emoji = "🏆"
            elif final_score >= 10:
                emoji = "🎉"
            elif final_score >= 7:
                emoji = "👍"
            else:
                emoji = "📚"
            keyboard = make_keyboard([
                ("🔄 Qayta urinish", f"test_{lvl}"),
                ("🔙 Grammatika", f"grammar_{lvl}"),
            ])
            await query.edit_message_text(
                f"{result_text}\n\n{emoji} *Test tugadi!*\n\nNatija: *{final_score}/{total}*\n\n{'Ajoyib natija! 🌟' if final_score >= 13 else 'Yaxshi! Yana mashq qiling 💪' if final_score >= 10 else 'Ko\\'proq o\\'rganing va qayta urining 📖'}",
                parse_mode="Markdown", reply_markup=keyboard
            )
        else:
            await query.edit_message_text(result_text, parse_mode="Markdown")
            await send_test_question(query, context, edit=False)

    # VOCABULARY
    elif data.startswith("vocab_"):
        lvl = data.split("_")[1]
        buttons = [
            ("👨‍👩‍👧 Oila", "vocabtopic_oila"),
            ("🏙 Ko'cha", "vocabtopic_kocha"),
            ("🍎 Oziq-ovqat", "vocabtopic_oziqovqat"),
            ("🏠 Uy-joy", "vocabtopic_uyjoy"),
            ("🚗 Transport", "vocabtopic_transport"),
            ("💼 Ish", "vocabtopic_ish"),
            ("🏥 Sog'liq", "vocabtopic_soglik"),
            ("🔵 Fe'llar", "vocabtopic_fellar"),
            ("🔙 Orqaga", f"level_{lvl}"),
        ]
        await query.edit_message_text(f"*📚 Lug'at — {lvl.upper()}*\n\nMavzuni tanlang:", parse_mode="Markdown", reply_markup=make_keyboard(buttons))

    elif data.startswith("vocabtopic_"):
        topic_key = data[len("vocabtopic_"):]
        topic = VOCABULARY.get(topic_key)
        if topic:
            words_text = "\n".join([f"• *{de}* — {uz}" for de, uz in topic["words"]])
            keyboard = make_keyboard([("🔙 Lug'at", "vocab_a1")])
            await query.edit_message_text(
                f"{topic['title']}\n\n{words_text}",
                parse_mode="Markdown", reply_markup=keyboard
            )

    # STORIES
    elif data.startswith("stories_"):
        lvl = data.split("_")[1]
        stories = STORIES.get(lvl, [])
        buttons = [(s["title"], f"story_{s['id']}") for s in stories]
        buttons.append(("🔙 Orqaga", f"level_{lvl}"))
        await query.edit_message_text(f"*📖 Hikoyalar — {lvl.upper()}*\n\nHikoyani tanlang:", parse_mode="Markdown", reply_markup=make_keyboard(buttons))

    elif data.startswith("story_"):
        story_id = data[len("story_"):]
        lvl = story_id.split("_")[0]
        story = next((s for s in STORIES.get(lvl, []) if s["id"] == story_id), None)
        if story:
            words_text = "\n".join([f"• *{de}* — {uz}" for de, uz in story["words"]])
            full_text = (
                f"📖 *{story['title']}*\n\n"
                f"{story['text']}\n\n"
                f"📋 *Muhim so'zlar:*\n{words_text}"
            )
            keyboard = make_keyboard([("🔙 Hikoyalar", f"stories_{lvl}")])
            await query.edit_message_text(full_text, parse_mode="Markdown", reply_markup=keyboard)
            await query.message.reply_voice(
                voice=f"https://translate.google.com/translate_tts?ie=UTF-8&q={story['audio_text'].replace(' ', '+')}&tl=de&client=tw-ob",
            )

    # VORBEREITUNG — SCHREIBEN
    elif data == "vorb_schreiben":
        keyboard = make_keyboard([
            ("✍️ Teil 1 — Nachricht", "vorb_sch_teil1"),
            ("✍️ Teil 2 — Forum/Meinung", "vorb_sch_teil2"),
            ("✍️ Teil 3 — Brief/E-Mail", "vorb_sch_teil3"),
            ("🔙 Orqaga", "level_vorbereitung"),
        ])
        await query.edit_message_text(
            "*✍️ Schreiben*\n\nGoethe/ÖSD B1 imtihonida 3 ta Schreiben vazifasi bo'ladi.\n\nQaysi qismni mashq qilasiz?",
            parse_mode="Markdown", reply_markup=keyboard
        )

    elif data.startswith("vorb_sch_"):
        teil_key = data[len("vorb_sch_"):]
        teil = VORBEREITUNG["schreiben"].get(teil_key)
        if teil:
            buttons = [(b["title"], f"vorb_brief_{teil_key}_{i}") for i, b in enumerate(teil["briefe"])]
            buttons.append(("🔙 Schreiben", "vorb_schreiben"))
            await query.edit_message_text(
                f"*{teil['title']}*\n\n{teil['desc']}\n\nBriefni tanlang:",
                parse_mode="Markdown", reply_markup=make_keyboard(buttons)
            )

    elif data.startswith("vorb_brief_"):
        parts = data[len("vorb_brief_"):].rsplit("_", 1)
        teil_key = parts[0]
        idx = int(parts[1])
        teil = VORBEREITUNG["schreiben"].get(teil_key)
        if teil and idx < len(teil["briefe"]):
            brief = teil["briefe"][idx]
            keyboard = make_keyboard([("🔙 Orqaga", f"vorb_sch_{teil_key}")])
            await query.edit_message_text(
                f"*{brief['title']}*\n\n*📋 Vazifa:*\n{brief['aufgabe']}\n\n*✅ Namuna javob:*\n_{brief['beispiel']}_",
                parse_mode="Markdown", reply_markup=keyboard
            )

    # VORBEREITUNG — SPRECHEN
    elif data == "vorb_sprechen":
        keyboard = make_keyboard([
            ("🗣 Teil 1 — O'zingiz haqida", "vorb_spr_teil1"),
            ("🗣 Teil 2 — Birga rejalashtirish", "vorb_spr_teil2"),
            ("📌 Teil 3 — Redemittel", "vorb_spr_teil3"),
            ("🔙 Orqaga", "level_vorbereitung"),
        ])
        await query.edit_message_text(
            "*🗣 Sprechen*\n\nGoethe/ÖSD B1 imtihonida 3 ta Sprechen vazifasi bo'ladi.\n\nQaysi qismni mashq qilasiz?",
            parse_mode="Markdown", reply_markup=keyboard
        )

    elif data == "vorb_spr_teil1":
        teil = VORBEREITUNG["sprechen"]["teil1"]
        buttons = [(b["thema"], f"vorb_spr1_{i}") for i, b in enumerate(teil["beispiele"])]
        buttons.append(("🔙 Sprechen", "vorb_sprechen"))
        await query.edit_message_text(
            f"*{teil['title']}*\n\n{teil['desc']}\n\nMavzuni tanlang:",
            parse_mode="Markdown", reply_markup=make_keyboard(buttons)
        )

    elif data.startswith("vorb_spr1_"):
        idx = int(data[len("vorb_spr1_"):])
        teil = VORBEREITUNG["sprechen"]["teil1"]
        if idx < len(teil["beispiele"]):
            b = teil["beispiele"][idx]
            keyboard = make_keyboard([("🔙 Orqaga", "vorb_spr_teil1")])
            await query.edit_message_text(
                f"*{b['thema']}*\n\n*🗣 Namuna javob:*\n\n{b['text']}",
                parse_mode="Markdown", reply_markup=keyboard
            )

    elif data == "vorb_spr_teil2":
        teil = VORBEREITUNG["sprechen"]["teil2"]
        buttons = [(b["thema"], f"vorb_spr2_{i}") for i, b in enumerate(teil["beispiele"])]
        buttons.append(("🔙 Sprechen", "vorb_sprechen"))
        await query.edit_message_text(
            f"*{teil['title']}*\n\n{teil['desc']}\n\nMavzuni tanlang:",
            parse_mode="Markdown", reply_markup=make_keyboard(buttons)
        )

    elif data.startswith("vorb_spr2_"):
        idx = int(data[len("vorb_spr2_"):])
        teil = VORBEREITUNG["sprechen"]["teil2"]
        if idx < len(teil["beispiele"]):
            b = teil["beispiele"][idx]
            keyboard = make_keyboard([("🔙 Orqaga", "vorb_spr_teil2")])
            await query.edit_message_text(
                f"*{b['thema']}*\n\n*🗣 Namuna:*\n\n{b['text']}",
                parse_mode="Markdown", reply_markup=keyboard
            )

    elif data == "vorb_spr_teil3":
        teil = VORBEREITUNG["sprechen"]["teil3"]
        buttons = [(rm[0], f"vorb_rm_{i}") for i, rm in enumerate(teil["redemittel"])]
        buttons.append(("🔙 Sprechen", "vorb_sprechen"))
        await query.edit_message_text(
            f"*{teil['title']}*\n\n{teil['desc']}\n\nKategoriyani tanlang:",
            parse_mode="Markdown", reply_markup=make_keyboard(buttons)
        )

    elif data.startswith("vorb_rm_"):
        idx = int(data[len("vorb_rm_"):])
        teil = VORBEREITUNG["sprechen"]["teil3"]
        if idx < len(teil["redemittel"]):
            cat, items = teil["redemittel"][idx]
            text = "\n".join([f"• {item}" for item in items])
            keyboard = make_keyboard([("🔙 Redemittel", "vorb_spr_teil3")])
            await query.edit_message_text(
                f"*📌 {cat}*\n\n{text}",
                parse_mode="Markdown", reply_markup=keyboard
            )

async def send_test_question(query, context, edit=True):
    lvl = context.user_data["test_lvl"]
    idx = context.user_data["test_idx"]
    questions = TESTS.get(lvl, [])
    q = questions[idx]
    buttons = []
    for i, opt in enumerate(q["opts"]):
        buttons.append([InlineKeyboardButton(opt, callback_data=f"test_q_{lvl}_{idx}_{i}")])
    keyboard = InlineKeyboardMarkup(buttons)
    text = f"*Test {idx+1}/15 — {lvl.upper()}*\n\n{q['q']}"
    if edit:
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=keyboard)
    else:
        await query.message.reply_text(text, parse_mode="Markdown", reply_markup=keyboard)

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    print("DeutschUz Bot ishga tushdi! ✅")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
