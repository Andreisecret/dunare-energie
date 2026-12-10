# Stațiile sârbești de pe Dunăre

`water_serbia.csv` conține valorile zilnice din anuarele hidrologice publicate de serviciul hidrometeorologic sârb, RHMZ. Fiecare rând reprezintă o dată calendaristică. Unitățile sunt centimetri la miră pentru cote și m³/s pentru debit. O celulă goală marchează o valoare absentă. Fișierul `water_serbia_sources.csv` dă pagina PDF pentru fiecare stație și an. [Arhiva RHMZ](https://www.hidmet.gov.rs/latin/hidrologija/povrsinske_godisnjaci.php)

| Stație | Cod RHMZ | Km de la vărsare | Coordonate din registru | Serie | Zile disponibile |
|---|---:|---:|---|---|---:|
| Smederevo | 42055 | 1116,2 | 44°40,0′ N, 20°55,4′ E | Debit zilnic | 2.557 / 2.557 |
| Veliko Gradište | 42065 | 1059,8 | 44°46,2′ N, 21°31,6′ E | Cotă | 2.557 / 2.557 |
| Brza Palanka | 42090 | 883,8 | 44°25,0′ N, 22°30,2′ E | Cotă medie zilnică | 2.093 / 2.192 din 2020 |
| Prahovo | 42095 | 861,0 | 44°17,0′ N, 22°35,2′ E | Cotă medie zilnică | 2.544 / 2.557 |

Kilometrii provin din anuare, iar coordonatele din registrul istoric al stațiilor publicat de ICPDR (tabelul 4.1-1). La Veliko Gradište, anuarele din 2019–2021 indică o citire la miră la 06:00 UTC. Cele din 2022–2025 indică înregistrare digitală și medie zilnică. La Prahovo și Brza Palanka, tabelele anuale indică înregistrare digitală. Pentru Smederevo, RHMZ calculează debitele pornind de la măsurătorile de nivel. Anuarul nu dă ora publicării fiecărei valori zilnice. Fereastra unui model istoric trebuie să țină seama de această limită. [Metoda RHMZ, p. 9–10](https://www.hidmet.gov.rs/data/hidro_pov_godisnjaci/2024.pdf#page=9) · [Registrul stațiilor ICPDR, p. 74](https://www.icpdr.org/sites/default/files/YU_TECHNICAL_REPORTS_PARTS_C-D_PART-1.pdf#page=74)

La Prahovo lipsesc 13 cote în 2022. La Brza Palanka lipsesc tabelul pentru 2019 și 99 de valori în 2020–2025. Nicio valoare nu a fost interpolată. Dintre cele 312 medii lunare numerice publicate și verificate, diferența maximă față de media valorilor din CSV a fost de 0,62 cm pentru cote și 5,49 m³/s pentru debit. Anuarele rotunjesc debitele la trei cifre semnificative.

Din rădăcina proiectului, `python data/water_serbia_fetch.py` descarcă fiecare anuar și reconstruiește fișierul local. Este necesar Poppler, cu `pdftotext` disponibil în PATH sau specificat prin `--pdftotext`. Pentru PDF-uri deja descărcate, `--pdf-dir` acceptă un folder care conține `2019.pdf` până la `2025.pdf`. Opțiunea `--check` compară rezultatul cu amprenta SHA-256 a seriei folosite în studiu.
