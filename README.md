# Business Card Generator

Reads employee data from a CSV file and generates personalized business cards by merging values into an SVG template. Each row produces an SVG and a PNG file. Department-based color coding and a seniority position marker are applied automatically.

## Setup

```
pip install -r requirements.txt
```

## Usage

```
python generate.py --csv sample_data.csv --template template.svg --outdir output
```
