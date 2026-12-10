# Producția hidro a României

## Energie lunară publicată de Dispecerul Energetic Național

`energy_ro_monthly_reports.csv` include 48 de observații consecutive din ianuarie 2019 până în decembrie 2022. Coloana `hydro_gwh` cuprinde producția hidro a tuturor producătorilor din SEN. Fiecare rând conține pagina raportului Hidroelectrica unde se reproduce seria DEN. Valorile sunt etichete numerice în GWh. Cele din 2019 apar pe coloanele albastre ale graficului de la pagina 25. În anii următori apar în tabele pe coloana „Hidro”. De exemplu, raportul pentru 2019 indică 15.955 GWh la nivel național și 15.205 GWh pentru centralele administrate de Hidroelectrica.

| An | Suma celor 12 luni (GWh) | Total anual publicat (GWh) |
|---|---:|---:|
| 2019 | 15.955 | 15.955 |
| 2020 | 15.700 | 15.700 |
| 2021 | 17.710 | 17.710 |
| 2022 | 14.311 | 14.311 |

Acestea sunt observații retrospective. Data producerii și data publicării au semnificații diferite. Rapoartele anuale nu precizează când era disponibilă fiecare valoare lunară în forma sa finală.

## Instantanee orare de putere

Transelectrica publică puterea hidro sub denumirea „Ape”, în MW. Operatorul descrie valorile ca instantanee la ora afișată. Harta publică are un câmp pentru ultima actualizare. Arhiva publicată pe Kaggle de Stefan Comanita reproduce serii orare. Versiunea 4 anunțată de autor ajunge la 14 martie 2026. Catalogul indică licența CC0. Sursele consultate nu precizează fusul orar al fiecărui marcaj din CSV și nici istoricul revizuirilor. [Grafic și tabel Transelectrica](https://www.transelectrica.ro/widget/web/tel/sen-grafic/-/SENGrafic_WAR_SENGraficportlet) · [Harta SEN](https://transelectrica.ro/sen-harta) · [Set de date](https://www.kaggle.com/datasets/stefancomanita/hourly-electricity-consumption-and-production) · [Anunțul autorului](https://www.kaggle.com/accomplishments/683874) · [Metadate versiunea 4](https://nichedb.dev/i/752395502)

`energy_ro_hourly_sample.csv` conține primele cinci valori orare din 1 ianuarie 2019, transcrise dintr-un exemplu public al setului istoric. Studiul de predicție descrie independent sursa Transelectrica și câmpurile primelor versiuni. Arhiva orară completă nu a putut fi descărcată în acest mediu. Eșantionul acoperă numai cinci ore și nu intră în rezultatele estimării zilnice sau lunare. [Valori publicate](https://www.scribd.com/document/783258715/Time-Series-Visualization-From-Raw-Data-to-Insights) · [Descrierea setului și a sursei](https://www.mdpi.com/2079-9292/13/20/4080)

Din rădăcina proiectului, `python scripts/fetch_energy_hourly.py` apelează CLI-ul oficial Kaggle pentru versiunea 4. Cu CSV-ul original sau arhiva deja descărcată, se poate rula `python scripts/fetch_energy_hourly.py --input arhiva.zip` folosind doar biblioteca standard Python. Fișierul rezultat `data/energy_ro_daily_mw.csv` raportează media aritmetică în MW pentru zilele cu 24 de ore distincte valide. Datele cu ore lipsă, duplicate, observații nevalide sau schimbare a orei păstrează o medie lipsă și un cod de stare. Media estimează nivelul de putere pentru ziua respectivă. Calculul exact al energiei în GWh ar necesita valori integrate pe interval. [Sintaxa de descărcare Kaggle](https://github.com/Kaggle/kaggle-cli/blob/main/docs/datasets.md)
