# Energia și nivelul Dunării

Putem estima nivelul de mâine al Dunării din producția hidro sau din prețul energiei cunoscut azi? Ținta principală este cota medie zilnică la Novo Selo, la aproximativ 30 km în aval de Porțile de Fier II. Studiul pornește de la România și Serbia, urmărește semnalul hidrologic din Germania până în Bulgaria și compară prețul din România cu două coșuri de piețe europene.

[Raportul PDF](paper/raport.pdf) · [Sursa LaTeX](paper/raport.tex) · [Ipotezele și planul](PLAN.md) · [Centralele și stațiile din cele zece țări riverane](SECTOARE.md)

## Ce arată datele

**Producția hidro a României urmărește nivelul apei, dar aportul ei la prognoză este instabil.** Pe 84 de luni din 2019–2025, corelația producției în GWh/zi cu cota din aceeași lună la Novo Selo este 0,757. La sfârșitul lunii folosim producția de acum două luni, deja publicată. În cele 22 de prognoze pentru luna următoare din 2024–2025, adăugarea ei la reperul inițial reduce eroarea de la 54,63 la 49,29 cm. Când ambele modele cunosc și cota și debitul din luna producției, adăugarea energiei mărește eroarea de la 47,63 la 69,07 cm. Într-un test separat pe 2022–2023, semnul efectului se inversează. [Seria INS și datele de publicare](data/generation_ro_ins_monthly.csv) · [Comparația pe aceleași luni](results/monthly_lag_control.csv)

**Pentru ziua următoare, prețul aduce puțin peste informația despre apă.** Tabelul arată eroarea medie absolută la aceeași stație.

| Model la Novo Selo | Eroare la 1 zi | La 3 zile | La 7 zile |
|---|---:|---:|---:|
| Ultima cotă cunoscută | 15,34 cm | 29,65 cm | 53,77 cm |
| Hidrologie și calendar | 12,20 cm | 20,77 cm | 45,46 cm |
| Hidrologie și prețul românesc | 12,22 cm | 20,92 cm | 45,68 cm |
| Hidrologie și coșul vest-european | 12,19 cm | 20,99 cm | 46,02 cm |

Testul la o zi cuprinde 729 de prognoze din 2024 și 2025, făcute după încheierea zilei hidrologice precedente. Coșul vestic acordă ponderi egale Germaniei–Luxemburg, Franței, Spaniei și Țărilor de Jos. Calculele includ și un coș regional fără România. [Erori și intervale de incertitudine](results/prices_daily_scores.csv)

La Gabčíkovo, debitul mediu în amonte și producția efectivă a centralei au o corelație de 0,986 pe nouă ani. În schimb, pentru prognoza lunii următoare la Novo Selo, producția hidro germană adăugată cu întârzierea de publicare presupusă mărește eroarea modelului de la 55,0 la 58,6 cm. O relație puternică în aceeași perioadă poate fi inutilă la ora prognozei. [Seria centralei slovace](data/gabcikovo_annual.csv) · [Testele lunare](results/monthly_scores.csv)

Între Prahovo și Novo Selo, la 27,4 km distanță, variațiile de cotă se potrivesc cel mai bine în aceeași zi. Dinspre Pfelling, la aproape 1.472 km în amonte, decalajul de opt zile ales pe 2019–2022 are o corelație de doar 0,136 în 2023–2025. Aceste rezultate nu identifică întârzierea în ore dintre o manevră la baraj și măsurarea unei unde. [Surse și decalaje](data/water_notes.md)

## Date și reproducere

Pentru cotele și debitele din Serbia sunt disponibile sursele și extractorul. Tabelele integrale RHMZ și arhiva brută de prețuri se reconstruiesc local. Seriile redistribuite au sursa și condițiile de folosire în fișierele însoțitoare. [Date hidrologice](data/water_notes.md) · [Prețuri și conversii](data/price_sources.md) · [Producție hidro națională](data/alternative_monthly.md)

Din rădăcina proiectului, cu Python 3.10+ și Poppler (`pdftotext` în PATH):

```sh
python -m pip install -r requirements.txt
python data/water_serbia_fetch.py
python data/fetch_prices.py
python study.py water prices monthly ro_monthly
python scripts/monthly_lag_control.py
python data/water_lags.py
python scripts/figures.py
python -m unittest discover -s tests
```

Primele două descărcări necesită acces la sursele publice. Mediile lunare Ember din proiect sunt o ediție fixă. O extragere nouă poate conține mai multe observații sau revizuiri. Pentru compilarea raportului, `python scripts/build_pdf.py` folosește XeLaTeX dacă este disponibil. Opțiunea `--engine pandoc` folosește Pandoc, Poppler și PyQt6-WebEngine.

Arhiva independentă de citiri orare Transelectrica de pe Kaggle permite repetarea testului la frecvență zilnică. Studiul a verificat structura pe cinci citiri reale. Rezultatele de mai sus pentru producția românească provin din seriile lunare. Cu arhiva completă, rulați `python scripts/fetch_energy_hourly.py --input arhiva.zip`, apoi `python study.py generation`. Calculul folosește media citirilor în MW din zilele complete și presupune că valorile zilei anterioare erau deja disponibile. [Arhiva orară, seriile DEN și definițiile](data/energy_sources_ro.md) · [Construcția seriei INS](data/generation_ro_ins_notes.md)
