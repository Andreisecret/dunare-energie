# Stațiile și decalajul dintre observații

Cele patru stații sârbești provin din anuarele RHMZ. Tabelul separat de proveniență dă pagina pentru fiecare stație și an. La Brza Palanka se măsoară nivelul în acumularea Porțile de Fier II, la km 883,8. Prahovo se află la km 861,0, la circa 2,55 km în aval de baraj (km 863,55). Încă 27,4 km în aval se află stația bulgară Novo Selo. Smederevo, km 1116,23, precedă ambele amenajări. [Stații RHMZ](https://www.hidmet.gov.rs/eng/hidrologija/povrsinske/reka.php?hm_reka_id=1) · [Comisia Dunării, pp. 27 și 47–48](https://www.danubecommission.org/uploads/doc/2025/yearbook_2020.pdf)

`water_novo_selo.csv` cuprinde 2.557 de medii zilnice consecutive de nivel (cm față de miră) și debit (m³/s), în anii 2019–2025. Date primare: **Executive Agency for Exploration and Maintenance of the Danube River (EAEMDR)**. Am extras ultimele coloane din cele două tabele istorice pentru 2019, apoi coloanele H și Q din fișele anuale pentru 2020–2025. Am transformat datele calendaristice în format ISO și am ordonat înregistrările. Autorii studiului răspund pentru extragere și calcule. Adresele tuturor fișelor se găsesc în `water_novo_sources.csv`. Pentru 2019, toate cele 365 de perechi nivel–debit coincid cu tabelul Comisiei Dunării. [Arhivă și condiții EAEMDR](https://www.appd-bg.org/pages-en?id=opendata) · [Comisia Dunării, p. 155](https://www.danubecommission.org/uploads/doc/2022/yearbook_2019.pdf#page=155)

`water_pfelling.csv` cuprinde mediile zilnice din 2019–2025 la stația federală Pfelling, km 2305,5. Coloana `pfelling_h_cm` conține valorile publicate în cm. Date: Gewässerkundlicher Dienst Bayern, Bayerisches Landesamt für Umwelt, WSA Donau-MDK, stația 10078000, CC BY 4.0. Am selectat perioada și am redenumit coloana. [GKD Bayern, date și licență](https://www.gkd.bayern.de/de/fluesse/wasserstand/passau/pfelling-10078000/download) · [ELWIS, amplasament](https://www.elwis.de/DE/dynamisch/Wasserstaende/Pegeleinzeln:PFELLING) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

Punctul de raportare EFAS pentru secțiunea Novo Selo (ID 2532) are coordonatele aproximative 44,16° N, 22,82° E. Fișa EAEMDR poziționează mira după kilometrul fluvial, 833,6. Pentru hărți, coordonatele EFAS identifică secțiunea de modelare. [Registrul Copernicus EFAS, p. 53](https://dast.copernicus-climate.eu/documents/cems-flood/EFAS_v4_Fixed_Reporting_Points_Metadata.pdf#page=53)

## Cum se citește decalajul

Pentru fiecare zi t și întârziere k calculăm corelația Pearson între schimbarea de ieri până azi în aval și schimbarea de la t−k−1 la t−k în amonte. Folosim un calendar continuu. În fiecare pereche și perioadă, toate decalajele se compară pe aceleași zile, cu observații complete. Căutăm maximul între 0 și 10 zile pentru perechile sârbo-bulgare și între 0 și 21 de zile pentru Pfelling. Alegem decalajul pe anii 2019–2022, apoi îl păstrăm în 2023–2025. `python data/water_lags.py` reproduce coeficienții din `water_lags.csv`.

| Amonte → aval | Variabilă | Decalaj ales | r în eșantionul inițial | r în 2023–2025, decalaj fix | r în aceeași zi, 2023–2025 | Zile în 2023–2025 |
|---|---|---:|---:|---:|---:|---:|
| Brza Palanka → Prahovo | nivel | 1 zi | 0,397 | 0,381 | 0,189 | 1.007 |
| Prahovo → Novo Selo | nivel | 0 zile | 0,765 | 0,756 | 0,756 | 1.096 |
| Smederevo → Novo Selo | debit | 0 zile | 0,571 | 0,566 | 0,566 | 1.096 |
| Pfelling → Prahovo | nivel | 7 zile | 0,154 | 0,164 | −0,034 | 1.096 |
| Pfelling → Novo Selo | nivel | 8 zile | 0,155 | 0,136 | −0,044 | 1.096 |

Un maxim la zero zile înseamnă că variațiile zilnice se suprapun cel mai bine în aceeași zi calendaristică. Două unde decalate cu câteva ore pot avea același rezultat. Între Pfelling și Novo Selo sunt 1.471,9 km de fluviu, cu afluenți și acumulări. În perioada de verificare, maximul pentru ambele perechi cu Pfelling se mută la șase zile. Corelațiile descriu sincronizarea variațiilor de nivel și debit. Pentru timpul de tranzit al apei sau întârzierea între comanda de turbinare și senzor ar trebui măsurători distincte ale debitului uzinat, deversărilor și orei de manevră.

Pentru a reextrage datele, `python data/water_novo_fetch.py` citește manifestul EAEMDR. Pentru Serbia, comanda este `python data/water_serbia_fetch.py --check`. Ambele acceptă `--pdf-dir` pentru copii locale ale PDF-urilor și `--pdftotext` pentru calea către executabilul Poppler.

## Măsurători la oră

Într-un extras local din tabelele operative RHMZ, Smederevo și Prahovo au 160 de observații comune la oră fixă, de la 30 noiembrie 2026, 18:00 UTC, la 7 decembrie, 09:00 UTC. Coloana de timp a sursei folosește UTC+1 fix. La Prahovo, tabelul conține și citiri la jumătate de oră. RHMZ precizează că valorile sunt provizorii și actualizate de mai multe ori pe zi. Ora citirii figurează în tabel, ora primei publicări nu apare. În Bulgaria există un tabel operativ pentru Novo Selo și grafice pentru ultimele 24 de ore. Cele două arhive zilnice folosite în calcul nu permit estimarea decalajului dintre baraj și stație în minute sau ore. [RHMZ, Smederevo](https://www.hidmet.gov.rs/eng/osmotreni/nrt_tabela_grafik.php?hm_id=42055&period=7) · [RHMZ, Prahovo](https://www.hidmet.gov.rs/eng/osmotreni/nrt_tabela_grafik.php?hm_id=42095&period=7) · [EAEMDR, stații automate](https://www.appd-bg.org/hidrology-en)

Tabelele brute RHMZ sunt pentru analiza locală. Articolul 36 cere citarea sursei la utilizarea datelor publicate și acordul RHMZ pentru cesionarea către terți a datelor din fondul național. Pentru distribuirea studiului sunt disponibile trimiterile la surse, codul și rezultatele agregate. [Legea sârbă privind activitățile meteorologice și hidrologice, art. 36](https://www.hidmet.gov.rs/data/download/law_on_meteorological_and_hydrological_activities.pdf#page=22)
