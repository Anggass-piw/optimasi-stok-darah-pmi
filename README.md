# optimasi-stok-darah-pmi

Optimasi stok komponen darah mudah rusak: simulasi inventaris FEFO umur simpan 35 hari, kebijakan reorder point (s,S), dan perbandingan Monte Carlo dengan order tetap.

## Struktur Proyek

```
optimasi-stok-darah-pmi/
├── .gitignore
├── requirements.txt
├── data/
│   ├── blood_demand_by_type.csv
├── src/
│   ├── monte_carlo.py
│   ├── perishable_inventory.py
│   ├── reorder_point.py
```

## Cara Menjalankan

```bash
pip install -r requirements.txt
python src/reorder_point.py
python src/monte_carlo.py
```

Grafik tersimpan di `stok_darah.png`.

## Catatan Data

Data di folder `data/` adalah data sintetis/contoh yang dihasilkan dengan seed tetap
agar proyek dapat dijalankan langsung. Ganti dengan data asli (BMKG, BPS, OpenStreetMap,
dsb.) dengan skema kolom yang sama.

## Lisensi

MIT
