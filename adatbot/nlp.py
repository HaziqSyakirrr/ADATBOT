"""PART: WAN IMRAN. Text preprocessing for English and Malay.

raw text -> normalise -> tokenise -> expand chat spelling -> remove stopwords
         -> map to concept or stem -> list of index terms
"""
import re
import unicodedata

# Informal Malay and English spellings seen in chat messages.
SHORTFORMS = {
    "x": "tak", "xleh": "tak boleh", "xboleh": "tak boleh", "tk": "tak", "tdk": "tidak",
    "blh": "boleh", "bleh": "boleh", "nk": "nak", "mcm": "macam", "cmne": "macam mana",
    "camne": "macam mana", "camna": "macam mana", "mne": "mana", "ape": "apa", "pe": "apa",
    "knp": "kenapa", "nape": "kenapa", "kalo": "kalau", "klu": "kalau", "klau": "kalau",
    "org": "orang", "dgn": "dengan", "utk": "untuk", "yg": "yang", "dlm": "dalam",
    "kat": "di", "dkt": "di", "pastu": "lepas itu", "sbb": "sebab", "bg": "bagi",
    "mkn": "makan", "pki": "pakai", "msk": "masuk", "rmh": "rumah", "tgn": "tangan",
    "u": "you", "r": "are", "ur": "your", "pls": "please", "plz": "please",
    "thx": "thanks", "tq": "terima kasih", "cny": "chinese new year", "bf": "boyfriend",
    "gf": "girlfriend", "pda": "public display of affection",
}

# Function words. They also drive language detection.
EN_WORDS = set("""a an the is are am was were be been do does did can could should would will may must
i you he she it we they me my your his her their our its this that these those what which who whom when
where why how to of in on at for from with by about into and or but if as so not no yes there here than
then any some someone something have has had get go need want okay ok please tell mean means way also
just very really during while before after malaysia malaysian malaysians people person use used make
without happen happens called say like difference different beza first it's don't can't""".split())
MS_WORDS = set("""ada adalah ialah apa apakah siapa bila bilakah mana kenapa mengapa bagaimana macam
berapa ini itu tu ni di ke dari daripada pada kepada untuk dengan dalam yang dan atau tetapi tapi kalau
jika saya aku awak kau anda kamu dia mereka kita kami boleh bolehkah tak tidak bukan jangan nak hendak
mahu perlu kena patut akan telah sudah dah sedang masih lagi juga pula pun sahaja je saja semasa masa
ketika waktu sebelum selepas lepas orang malaysia sesuai cara betul kah nanti jadi sebab ikut guna
elok biasa buat perkara tentang pasal secara oleh seperti sangat semua setiap kat tolong terangkan sebutkan
ceritakan maksud maksudnya adakah perlukah""".split())
STOPWORDS = EN_WORDS | MS_WORDS

# Hand-built bilingual concept lexicon. Words on one line share one index term,
# so "masjid" and "mosque" become the same feature.
_CONCEPTS = """
mosque: mosque mosques masjid surau
temple_hindu: kuil
temple: temple temples tokong
church: church churches gereja
pray: pray prays praying prayer prayers solat sembahyang bersembahyang doa berdoa beribadat worship ibadat
wear: wear wearing wears worn dress dressing dressed pakai memakai dipakai pakaian berpakaian clothes clothing outfit attire costume baju
shorts: shorts pendek
shoe: shoe shoes footwear sandals slippers kasut selipar sandal
remove: remove removing off tanggal tanggalkan buka membuka
eat: eat eating eats ate makan memakan
food: food foods meal meals dish dishes makanan hidangan lauk juadah
hand: hand hands tangan
left: left kiri
right: right kanan
head: head heads kepala
foot: foot feet sole soles kaki tapak
touch: touch touching touched sentuh menyentuh pegang usap pat patted ruffle
gift: gift gifts present presents hadiah hadiahkan cenderahati
money: money cash duit wang tunai
wedding: wedding weddings marriage kahwin perkahwinan kenduri
house: house houses home homes rumah
visit: visit visiting visits visitor visitors guest guests tourist tourists traveller travellers traveler travelers melawat pelawat tetamu ziarah menziarahi pelancong
greet: greet greeting greetings greets menyapa sapa bertegur
shake: shake shaking handshake handshakes bersalam salam berjabat salaman
elder: elder elders elderly older old tua warga
child: boy boys nephew nephews niece child children kid kids budak kanak anak
woman: woman women female lady ladies girl girls perempuan wanita gadis
man: man men male lelaki
opposite: opposite berlainan
fast: fast fasting ramadan ramadhan puasa berpuasa
break_fast: berbuka iftar
bazaar: bazaar bazar pasar
harvest: harvest menuai
festival: festival festivals celebrate celebrated celebration perayaan pesta sambut disambut sambutan
raya: raya aidilfitri eid syawal
chinese: chinese cina
indian: indian indians india
hindu: hindu hindus
muslim: muslim muslims islam
malay: malay malays melayu
yearnew: baharu baru
price: price cost harga
thank: thank thanks terima
sorry: sorry apologise apologize apology maaf
morning: morning pagi
night: night malam
photo: photo photos photograph photography snap picture pictures gambar fotografi bergambar
incense: incense joss colok
smoke: smoke smoking cigarette cigarettes vape vaping merokok rokok
litter: litter littering rubbish trash garbage sampah
fine: fined penalty penalties punishment denda hukuman saman
train: train trains lrt mrt tren komuter
seat: seat seats kerusi
escalator: escalator escalators eskalator
kiss: kiss kissing bercium cium
hug: hug hugging berpeluk peluk berpelukan
sit: sit sitting duduk
pillow: pillow pillows cushion bantal
nail: nail nails kuku
cut: cut cutting trim trimming potong memotong kerat
sing: sing singing menyanyi nyanyi
kitchen: kitchen dapur cooking memasak
whistle: whistle whistling bersiul siul
sweep: sweep sweeping menyapu sapu
four: four 4 4th fourth empat keempat
three: three 3 tiga bertiga
certified: certified certificate certificates certification sijil logo
discount: discount bargain reduce diskaun tawar menawar
enter: enter entering entry inside masuk
carry: carry carries bring bringing bawa membawa
number: number numbers nombor angka
point: point pointing menunjuk tunjuk tuding
finger: finger fingers thumb jari
bow: bow bowing tunduk menunduk membongkok
walk: walk walking berjalan jalan lalu melintas
refuse: refuse refusing decline reject tolak menolak
angry: angry anger shout shouting marah menjerit
complain: complain complaint complaining aduan mengadu
taboo: taboo taboos superstition superstitions pantang larang belief beliefs kepercayaan forbidden
rude: rude impolite disrespectful biadab
rule: rule rules regulation regulations peraturan code kod
polite: polite politely properly respectful respectfully etiquette manners behave behaviour sopan adab beradab tatasusila etika
rice: rice nasi
cover: cover covered covering headscarf scarf tudung menutup tutup
meat: meat daging
sunset: sunset sundown dusk maghrib senja sunsets
early: early earlier shorter awal
eye: eye eyes stare staring gaze mata pandang pandangan bertentang
floor_level: floors storey tingkat 
pregnant: pregnant hamil mengandung ibu
nonmuslim: nonmuslim
hold: hold holding berpegang berpegangan
host: host hosts tuan
aunt: aunt aunty auntie makcik uncle pakcik
afternoon: afternoon petang
open_house: terbuka
green: green hijau
leather: leather kulit
flower: flower flowers bunga
statue: statue statues patung
office: office pejabat work working kerja bekerja
reply: reply respond response answer balas jawab jawapan
invite: invite invited jemput dijemput ajak
stand: stand standing berdiri
offend: offend offending offensive
dance: dance tarian
step: steps tangga
number_five: five lima
chopstick: chopstick chopsticks penyepit
pork: pork babi pig
beef: beef lembu cow
alcohol: alcohol beer wine arak
colour: colour colours color colors warna
yellow: yellow kuning
clock: clock clocks watch jam
restaurant: restaurant restaurants eatery restoran kedai
spicy: spicy pedas
word_name: name names nama surname
hair: hair rambut
public: public awam khalayak
king: king royal royalty raja sultan diraja
race: race ethnic ethnicity kaum bangsa
politics: politics political politik
longhouse: longhouse panjang
porridge: porridge bubur
envelope: packet packets envelope sampul
"""
CONCEPTS = {}
for _line in _CONCEPTS.strip().splitlines():
    _name, _words = _line.split(":")
    for _w in _words.split():
        CONCEPTS[_w] = "c_" + _name

MS_PREFIXES = ("meng", "meny", "mem", "men", "peng", "peny", "pem", "pen", "ber", "ter", "per", "di", "me", "ke", "se")
MS_SUFFIXES = ("kannya", "annya", "kan", "nya", "lah", "kah", "an")


def normalise(text):
    """Lowercase, unify quotes, keep a/l and a/p, drop punctuation."""
    text = unicodedata.normalize("NFKC", text).lower().replace("\u2019", "'")
    text = re.sub(r"\ba\s*/\s*([lp])\b", r"a_\1", text)
    text = re.sub(r"\b(not (a )?muslims?|non[ -]?muslims?|(bukan|tak|tidak) (orang )?(islam|muslim)|christian|kristian)\b", "nonmuslim", text)
    text = re.sub(r"[^\w\s'-]", " ", text)
    text = re.sub(r"[-']", " ", text) if "'t" not in text else text.replace("-", " ")
    text = re.sub(r"([a-z])\1{2,}", r"\1", text)  # bolehhhh -> boleh
    return re.sub(r"\s+", " ", text).strip()


def tokenise(text):
    words = []
    for token in normalise(text).split():
        words.extend(SHORTFORMS.get(token, token).split())
    return words


def light_stem(word):
    """Strip common English or Malay affixes. Short words are left alone."""
    if len(word) <= 4 or not word.isalpha():
        return word
    for suffix in MS_SUFFIXES:
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            word = word[: -len(suffix)]
            break
    for prefix in MS_PREFIXES:
        if word.startswith(prefix) and len(word) - len(prefix) >= 4:
            return word[len(prefix):]
    for suffix in ("ing", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            return word[: -len(suffix)]
    return word


def index_terms(text):
    """Return the terms used by the word-level TF-IDF index."""
    terms = []
    for word in tokenise(text):
        if word in CONCEPTS:
            terms.append(CONCEPTS[word])
        elif word not in STOPWORDS:
            terms.append(light_stem(word))
    return terms


def content_text(text):
    """Return the message without stopwords, for the character n-gram index."""
    words = [w for w in tokenise(text) if w not in STOPWORDS]
    return " ".join(words)


def detect_language(text, default="en"):
    """Compare counts of English and Malay function words."""
    words = tokenise(text)
    en = sum(w in EN_WORDS and w not in MS_WORDS for w in words)
    ms = sum(w in MS_WORDS and w not in EN_WORDS for w in words)
    if en == ms:
        return default
    return "en" if en > ms else "ms"
