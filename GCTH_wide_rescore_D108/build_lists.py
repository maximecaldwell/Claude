"""Build the word lists for the wide rescoring (D108). Sources were downloaded 20 Dec 2026 into a scratch folder:
GeoNames CA dump, US Census 2010 surnames, public first-name and French-surname lists (smashew/NameDatabases,
dominictarr/random-name), kaikki.org Wiktionary extracts (Ojibwe, Mohawk, Potawatomi), wordfreq. Hand lists are below.
Output: lists/<category>.txt, one folded entry per line (a-z0-9 only)."""
import os, sys, csv, json, re, unicodedata
from wordfreq import top_n_list
SRC = sys.argv[1]; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lists'); os.makedirs(OUT, exist_ok=True)
def fold(t):
    t = unicodedata.normalize('NFKD', t.lower().replace('œ', 'oe').replace('æ', 'ae'))
    return re.sub(r'[^a-z0-9]', '', ''.join(c for c in t if not unicodedata.combining(c)))
L = {k: set() for k in ('place_ontario', 'place_canada_towns', 'indigenous_place', 'surname', 'given', 'project_people', 'indigenous_word', 'mineral', 'formula', 'dict_en', 'dict_fr')}
for row in csv.reader(open(os.path.join(SRC, 'CA.txt'), encoding='utf8'), delimiter='\t', quoting=csv.QUOTE_NONE):
    nm, asc, fcl, fcode, adm = row[1], row[2], row[6], row[7], row[10]
    for n in (nm, asc):
        f = fold(n)
        if len(f) < 4: continue
        if adm == '08': L['place_ontario'].add(f)
        if fcl == 'P': L['place_canada_towns'].add(f)
        if fcode == 'RESV': L['indigenous_place'].add(f)
        # also the single words of Ontario names (Ramsey from Ramsey Lake), 5+ letters
        if adm == '08':
            for w in re.split(r'[^A-Za-zÀ-ÿ]+', n):
                if len(fold(w)) >= 5: L['place_ontario'].add(fold(w))
for r in csv.DictReader(open(os.path.join(SRC, 'Names_2010Census.csv'), encoding='latin-1')):
    try:
        if int(r['rank']) <= 20000: L['surname'].add(fold(r['name']))
    except ValueError: pass
for fn in ('sur_fr.txt',): L['surname'] |= {fold(x) for x in open(os.path.join(SRC, fn), encoding='utf8') if len(fold(x)) >= 4}
for fn in ('first_us.txt', 'first_dt.txt'): L['given'] |= {fold(x) for x in open(os.path.join(SRC, fn), encoding='utf8') if len(fold(x)) >= 4}
for lang in ('Ojibwe', 'Mohawk', 'Potawatomi'):
    for line in open(os.path.join(SRC, f'kaikki_{lang}.jsonl'), encoding='utf8'):
        try: w = json.loads(line).get('word', '')
        except Exception: continue
        if len(fold(w)) >= 4: L['indigenous_word'].add(fold(w))
L['indigenous_place'] |= {fold(x) for x in """Atikameksheng Anishnawbek Wahnapitae Wanapitei Nswakamok N'Swakamok Wiikwemkoong Wikwemikong Sagamok Whitefish
Nipissing Temagami Mattagami Onaping Kukagami Makada Bitimagamasing Manitoulin Anishinaabe Anishinabek Ojibwe Ojibway Odawa Algonquin
Nishnawbe Shkagamik Kwe Dokis Henvey Magnetawan Shawanaga Wasauksing Sheshegwaning Zhiibaahaasing Aundeck Omni Kaning Mchigeeng
Sheguiandah Serpent Mississauga Garden Batchewana Missanabie Brunswick Chapleau Matachewan Wahgoshig Taykwa Tagamou Moose Cree
Nbisiing Nibi Aki Makwa Mukwa Migizi Wabun Giizis Mishomis Nokomis Manitou Manidoo Windigo Nanabozho Nanabush Kitchi Gitchi Gichi
Miigwech Meegwetch Boozhoo Aanii Mino Bimaadiziwin Ziibi Zaaga'igan Zaagaigan Asin Wiigwaas Wigwam Shkode Ishkode Miskwaabik Ozaawaabik
Biiwaabik Waabishki Makade Miskwaa Ozaawaa Aandeg Amik Waawaashkeshi Maiingan Animikii Wendat Huron Shawenekezhik Tecumseh Shingwauk
Penage Panache Vermilion Wanup Naughton Nairn Espanola Massey Kagawong Wawa Biscotasing Metagama Cartier Azilda Chelmsford Capreol
Hanmer Levack Onaping Dowling Coniston Garson Falconbridge Skead Wahnapitae Lively Walden Whitefish Worthington Creighton Copper Cliff
Gatchell Minnow Ramsey Nepahwin Laurentian Kelly Meatbird Junction Nolin Lily Robinson Bethel Fielding Hillfield""".split() if len(fold(x)) >= 4}
L['project_people'] |= {fold(x) for x in """Flanagan Selwyn Murray Abbott Laughrin Frood Stobie Ritchie Edison Lindsley Horne Salter Alexander Albert Thomas William
Henry John James Samuel Thayer Edmund Alfred Ranger McCharles Coleman Cronstedt Trenka Colville Machin Gillick Blunt Shingles Blackmore Kruger
Gray Pedery Hunt Susanna Arnold Stephen Mary Dora Elizabeth George Georges Edward Edouard Victoria Szilva Bert Cederberg Collins Barlow Bell
Creighton Howey Stewart McAree Evans Gracey Ann McVittie Pauli Wallace Agnew Mond Ludwig Langer Orford Thompson Wingate Gordon Parker Carter
Caldwell Vale Glencore Xstrata Inco Falconbridge Noranda Norilsk Talnakh""".split() if len(fold(x)) >= 4}
MIN = """chalcopyrite CuFeS2|pentlandite Fe9Ni9S8 FeNi9S8 Ni9S8 FeNiS|pyrrhotite Fe7S8 FeS Fe1xS|pyrite FeS2|millerite NiS|cubanite CuFe2S3|bornite Cu5FeS4
chalcocite Cu2S|covellite CuS|magnetite Fe3O4|hematite Fe2O3|sperrylite PtAs2|michenerite PdBiTe|froodite PdBi2|niccolite NiAs|nickeline NiAs
gersdorffite NiAsS|cobaltite CoAsS|violarite FeNi2S4|heazlewoodite Ni3S2|galena PbS|sphalerite ZnS|marcasite FeS2|arsenopyrite FeAsS
cryolite Na3AlF6|chromite FeCr2O4|bauxite|quartz SiO2|calcite CaCO3|ilmenite FeTiO3|molybdenite MoS2|electrum|platinum|palladium|rhodium
iridium|osmium|ruthenium|nickel|copper|cobalt|gold|silver|sulphur|sulfur|sulphide|sulfide|norite|gabbro|gossan|breccia|shattercone|pseudotachylite
granophyre|quartzite|greenstone|diabase|olivine|feldspar|tellurium|selenium|bismuth|arsenic|tombac|zinc|chromium|aluminum|aluminium|iron|steel"""
for item in re.split(r'[|\n]', MIN):
    parts = item.split()
    if not parts: continue
    if len(fold(parts[0])) >= 4: L['mineral'].add(fold(parts[0]))
    for f in parts[1:]:
        if len(fold(f)) >= 4: L['formula'].add(fold(f))
for lang, k in (('en', 'dict_en'), ('fr', 'dict_fr')):
    L[k] = {fold(w) for w in top_n_list(lang, 100000) if fold(w).isalpha() and len(fold(w)) >= 4 and fold(w) == fold(w).strip()}
for k, s in L.items():
    s = sorted(x for x in s if 4 <= len(x) <= 9)
    open(os.path.join(OUT, k + '.txt'), 'w').write('\n'.join(s) + '\n')
    print(k, len(s), {n: sum(len(x) == n for x in s) for n in range(4, 10)})
