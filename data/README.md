# Data

The data files are **not** included in this repository. The dataset was collected from publicly available listings on Saudi online marketplaces and is kept local only.

## Layout

| Folder       | Contents                                            |
|--------------|-----------------------------------------------------|
| `raw/`       | Original collected listings (untouched)             |
| `interim/`   | Intermediate files produced during cleaning         |
| `processed/` | Clean, model-ready dataset (no personal data)       |

## Raw schema

| Column           | Description                                  |
|------------------|----------------------------------------------|
| `plate_raw_text` | Plate as written in the listing              |
| `arabic_letters` | Plate letters (Arabic)                       |
| `numbers`        | Plate digits                                 |
| `price`          | Listed price (SAR)                           |
| `price_type`     | Price kind (e.g. fixed)                      |
| `date_posted`    | Relative posting time                        |
| `scraped_at`     | Collection timestamp (UTC)                   |

Identifying columns (listing URLs, seller names, free-text card content) are dropped during cleaning and never appear in the processed dataset or notebooks.
