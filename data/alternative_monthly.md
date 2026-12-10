# Producția hidroelectrică națională în cele zece țări dunărene

Source: Ember (ember-energy.org), licensed under CC BY 4.0. World Power Monitor publică seriile Ember pe țări. Fișierul păstrează observațiile disponibile pentru ianuarie 2019 – decembrie 2025, convertite în GWh. Fiecare rând conține adresa exactă a sursei. [Date Ember](https://ember-energy.org/data/monthly-electricity-data/) · [Distribuția World Power Monitor](https://worldpowermonitor.com/data/ember-monthly/) · [Licență](https://creativecommons.org/licenses/by/4.0/)

| Țara | Prima lună inclusă | Ultima lună inclusă | Luni |
|---|---|---|---:|
| Germania | 2019-01 | 2025-12 | 84 |
| Austria | 2024-12 | 2025-12 | 13 |
| Slovacia | 2024-12 | 2025-12 | 13 |
| Ungaria | 2024-12 | 2025-12 | 13 |
| Croația | 2024-11 | 2025-12 | 14 |
| Serbia | 2024-12 | 2025-12 | 13 |
| Bulgaria | 2024-11 | 2025-12 | 14 |
| România | 2024-12 | 2025-12 | 13 |
| Republica Moldova | 2024-12 | 2025-12 | 13 |
| Ucraina | 2020-10 | 2022-09 | 24 |

Germania provine din fișierul JSON public al țării. Pentru celelalte țări am folosit tabelele publicate pe paginile „Hydro Power” și am păstrat precizia afișată. Cele 214 observații au chei țară–lună distincte. Fereastra disponibilă pentru fiecare pagină reflectă ediția consultată în decembrie 2026. Un fișier de date vrac dintr-o ediție ulterioară poate adăuga luni sau valori revizuite. [Schema API](https://worldpowermonitor.com/api/)

Agregatele acoperă centralele din întreaga țară, inclusiv din alte bazine. De exemplu, producția națională românească include atât Porțile de Fier, cât și amenajările de pe alte râuri. Ele oferă un reper pentru relația dintre hidrologie și sistemul energetic național. Comparația între țări pe o anumită lună trebuie să folosească doar țările prezente în acea lună.

Ember actualizează datele de două ori pe lună. În mod obișnuit, o observație devine disponibilă la una sau două luni după sfârșitul lunii de referință. Datele de aici provin dintr-o ediție retrospectivă. Data primei publicări și valoarea din ediția inițială nu sunt disponibile pe rând. [Frecvență](https://ember-energy.org/data/monthly-electricity-data/) · [Decalaj de publicare](https://worldpowermonitor.com/data/ember-monthly/)

Pentru a extrage toate observațiile 2019–2025 disponibile într-o ediție nouă, rulați comanda următoare din rădăcina proiectului. Rezultatul se scrie într-un fișier separat pentru a putea compara edițiile.

```sh
python data/alternative_monthly_fetch.py --output data/alternative_monthly_latest.csv
```

Opțiunea `--source-file ember-monthly-generation.csv` permite și prelucrarea unui fișier descărcat anterior de pe pagina World Power Monitor. Importatorul verifică unitatea, unicitatea și reprezentarea celor zece țări și păstrează doar lunile raportate. [Fișierul CSV integral](https://worldpowermonitor.com/data/files/ember-monthly-generation.csv)
