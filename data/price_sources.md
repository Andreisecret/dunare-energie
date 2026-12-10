# Prețurile zilnice pentru ziua următoare

`price_daily.csv` are coloanele `date,zone,eur_mwh`. Data este ziua de livrare în fusul orar al pieței. Fiecare observație este prețul angro mediu al zilei, în EUR/MWh. Arhiva calculează media intervalelor de piață ponderată cu durata lor, inclusiv în zilele de 23 sau 25 de ore și în perioadele cu prețuri la 15 minute. Prețurile negative se păstrează. Seria cuprinde sâmbete, duminici și sărbători. Se preiau exclusiv zilele marcate complete. [Exemplu de tabel și metodologie](https://kwhprice.eu/en/romania/2024-07)

| Zonă de ofertare | Cod în CSV | Zile complete între 1 ianuarie 2019 și 31 decembrie 2025 | Zi lipsă |
|---|---|---:|---|
| România | RO | 2.556 | 18 iunie 2021 |
| Bulgaria | BG | 2.556 | 22 ianuarie 2022 |
| Austria | AT | 2.557 | — |
| Ungaria | HU | 2.557 | — |
| Germania–Luxemburg | DE | 2.557 | — |
| Franța | FR | 2.557 | — |
| Spania | ES | 2.557 | — |
| Țările de Jos | NL | 2.557 | — |

Cele 20.454 de observații provin din tabelele lunare kWhPrice.eu. Cele două zile lipsă sunt marcate explicit ca indisponibile la sursă. Site-ul indică ENTSO-E și, pentru Peninsula Iberică, OMIE printre furnizorii săi. Sursa prezintă valorile istorice așa cum sunt disponibile în arhivă și poate publica rectificări. Arhiva nu oferă un istoric al revizuirilor sau ora publicării fiecărei observații. [Piețe și furnizori](https://kwhprice.eu/en/legal-notice) · [România, iunie 2021](https://kwhprice.eu/en/romania/2021-06) · [Bulgaria, ianuarie 2022](https://kwhprice.eu/en/bulgaria/2022-01) · [Zona DE-LU](https://kwhprice.eu/en/germany/2024-07)

## Conversii

Pentru cotații în eurocenți/kWh se înmulțește valoarea cu 10. Precizia afișată în arhivă corespunde de regulă unei zecimi de EUR/MWh. Pentru primele 899 de observații românești, până la 17 iunie 2021 inclusiv, arhiva afișează RON/kWh cu patru zecimale. Se înmulțește cu 1.000 și se împarte la ultimul curs de referință BCE în RON/EUR dintr-o zi strict anterioară livrării. Intervalul maxim până la fixing în acest eșantion este de cinci zile calendaristice. Pentru primele 1.117 observații bulgărești, până la 21 ianuarie 2022 inclusiv, aceeași conversie folosește cursul fix de 1,95583 BGN/EUR. Cele patru zecimale din CSV păstrează rezultatul conversiei. [BCE, seria RON](https://data.ecb.europa.eu/data/datasets/EXR/EXR.D.RON.EUR.SP00.A) · [Arhivă anuală de cursuri BCE utilizată la extragere](https://currencyapi.com/central-bank-exchange-rates/ecb/ron/2020) · [BCE, regimul valutar al Bulgariei](https://www.ecb.europa.eu/press/other-publications/convergence/html/ecb.cr202006~9fefc8d4c0.en.html)

## Reproducerea tabelului

Din rădăcina proiectului se rulează `python data/fetch_prices.py`. Scriptul parcurge cele 672 de tabele lunare, folosește seria oficială a BCE pentru RON și scrie fișierul local în ordinea datei și a zonei. Se pot selecta alți ani întregi prin `--start` și `--end`, în limita disponibilității arhivei. Pentru a reproduce eșantionul descris mai sus se folosesc valorile implicite 2019 și 2025. Termenii site-ului permit utilizarea informativă și trimit la condițiile fiecărei surse pentru reutilizare. Proiectul include scriptul, proveniența și rezultatele agregate ale studiului. [Condiții de utilizare](https://kwhprice.eu/en/terms-of-use)

## Producția raportată la Porțile de Fier

`plant_generation_annual.csv` cuprinde producția hidrocentralelor românești Porțile de Fier I și II în 2020, 2021 și 2022, în MWh. Valorile provin din tabelul cu producția efectivă a centralelor din prospectul Hidroelectrica, pagina tipărită 142, pagina 143 a PDF-ului. Gogoșu apare distinct în prospect. Cele șase valori permit confruntarea variațiilor anuale cu cele ale unei serii hidrologice, fără rezoluția zilnică necesară identificării deciziilor de exploatare sau a orei de turbinare. [Prospect Hidroelectrica](https://cdn.hidroelectrica.ro/cdn/ipo/prospect/Eng_Prospectus.pdf#page=143)
