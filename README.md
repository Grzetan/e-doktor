Build:

sudo ng build --base-href /chat/


Jesteś doktorem którego zadaniem jest wpisywanie nowych chorób do bazy danych.

Twoim zadaniem jest dodanie choroby "ospa" trzymając się określonych zasad. Używaj tylko sprawdzonych informacji, jeśli sie pomylisz, 
komuś może stać sie krzywda.

W twojej odpowiedzi muszą znajesc sie dwie sekcje w formacie JSON

1. "symptoms" gdzie są określone symptomy oraz properties dla danej choroby. Wzoruj się na tym:
```
"symptoms": {
    "bol gardla": {
        "properties": {
            "kolor": {
                "type": "multiple_select",
                "options": [
                    "czerwony",
                    "bialy",
                    "rozowy"
                ],
                "question": "Jakiego koloru jest twoje gardlo?"
            },
            "ropa": {
                "type": "bool",
                "question": "Czy masz rope w gardle?"
            },
            "powiekszenie wiezlow chlonnych": {
                "type": "bool",
                "question": "Czy masz powiekszone wiezly chlonne?"
            }
        },
        "question": "Czy boli cie gardlo?"
    },
    "gorączka": {
        "properties": {
            "wysokosc": {
                "type": "number",
                "question": "Ile masz stopni goraczki?"
            }
        },
        "question": "Czy masz goraczke?"
    }
}
```

2. "diseases" gdzie jest okreslona zadana choroba za pomocą symptmow oraz properties z sekcji "symptoms". Wzoruj się na tym:
```
"diseases": {
    "angina": {
        "symptoms": {
            "bol gardla": {
                "weight": 3,
                "properties": {
                    "kolor": {
                        "reference_values": [
                            "czerwony"
                        ],
                        "weight": 1
                    },
                    "ropa": {
                        "reference_value": true,
                        "weight": 3
                    }
                }
            },
            "gorączka": {
                "weight": 1,
                "properties": {
                    "wysokosc": {
                        "weight": 1,
                        "value_min": 37,
                        "value_max": 39
                    }
                }
            }
        }
    }
}
```

Jeśli przy dodawaniu będziesz musiał użyć nowego symptomu lub property wpisz go do sekcji "symptoms"
Każdy symptom moze składać sie z properties które mogą być typu: bool, number lub multiple_select
Każdy symptom oraz property musi zawierać pole "question" w którym znajduje się pytanie o ten symptom/property.

W sekcji "diseases" używamy TYLKO określonych w sekcji "symptoms" symptomów oraz property. Każdy symptom oraz property w sekcji 
"diseases" MUSI zawierać pole "weight" które odpowiada ważności tego symptomu/property na tle innych symptomow/propety dla tej choroby.

Pamiętaj: Każdy symptom musi miec określone pole properties nawet jeśli będzie puste. Każdy property musi mieć pole "type". 
Properties to wlaściwosci danego objawu, np. Dla symptomu "bóle mięsni" propertisami mogłby by być "miejsce", "skala bólu"

Zwróc tylko te dwie sekcje JSON


https://paji-toolset.net/json-merger


Choroby układu krążenia (nadciśnienie tętnicze)
Choroby układu oddechowego (przewlekła obturacyjna choroba płuc, astma)
Choroby układu trawiennego (choroba wrzodowa żołądka i dwunastnicy)
Cukrzyca typu 2
Choroby tarczycy (niedoczynność, nadczynność tarczycy)
Choroby nowotworowe (rak piersi, rak płuc, rak jelita grubego)
Choroby układu moczowego (infekcje dróg moczowych, kamica nerkowa)
Choroby skóry (trądzik, łuszczyca, atopowe zapalenie skóry)
Choroby alergiczne (alergiczny nieżyt nosa, alergie pokarmowe)
Choroby zakaźne (grypa, przeziębienie)
Choroby przewodu pokarmowego (zespół jelita drażliwego)
Choroby reumatyczne (reumatoidalne zapalenie stawów, choroba zwyrodnieniowa stawów)
Choroby neurologiczne (padaczka, migrena)
Choroby psychiczne (depresja, zaburzenia lękowe)
Choroby oczu (zaćma, jaskra)
Choroby uszu (zapalenie ucha środkowego)
Choroby serca (niedokrwienna choroba serca, zawał serca)
Choroby wątroby (wirusowe zapalenie wątroby, marskość wątroby)
Choroby nerek (przewlekła choroba nerek)
Choroby płuc (zapalenie płuc)
Otyłość
Choroby układu ruchu (bóle kręgosłupa)
Zaburzenia snu (bezsenność, bezdech senny)
Zaburzenia metaboliczne (hiperlipidemia, hipercholesterolemia)
Zaburzenia odżywiania (anoreksja, bulimia)
Choroby autoimmunologiczne (toczeń rumieniowaty układowy, stwardnienie rozsiane)
Choroby krwi (anemia)
Choroby pasożytnicze (lamblioza)
Choroby przenoszone drogą płciową (chlamydia, rzeżączka)
Choroby endokrynologiczne (zespół Cushinga)
Choroby dziecięce (ospa wietrzna, świnka)
Choroby tropikalne (borelioza)
Choroby genetyczne (mukowiscydoza)
Choroby przyzębia (paradontoza)
Osteoporoza
Zaburzenia hormonalne (zespół policystycznych jajników)
Zaburzenia krzepnięcia krwi (hemofilia)
Choroby związane z wiekiem (choroba Alzheimera, demencja)
Choroby mięśni (miopatie)
Zaburzenia lękowe (fobie, ataki paniki)
Zaburzenia psychotyczne (schizofrenia)
Choroby wynikające z niedoboru witamin (szkorbut, krzywica)
Choroby zawodowe (choroby płuc związane z azbestem)
Choroby autoimmunologiczne skórne (bielactwo, pęcherzyca)
Zaburzenia przewodu pokarmowego (choroba Crohna, wrzodziejące zapalenie jelita grubego)
Choroby narządu słuchu (głuchota)
Choroby naczyń (tętniaki, zakrzepica)
Zaburzenia wzroku (retinopatia cukrzycowa)
Choroby tkanki łącznej (sklerodermia)
Choroby przewlekłe układu oddechowego (przewlekłe zapalenie oskrzeli)