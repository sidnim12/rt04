# Zenith RT-04 buyer prototype

Choose a product, read its eight-week demand forecast, and compare purchase quantities under five shortage and leftover cost policies.

## Run locally

Use Python 3.13.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
~~~

The demo includes 150 synthetic products, a review queue, component explanations, and the six-cluster allocation for the balanced policy. Streamlit's Settings menu provides light and dark themes.

The CSVs in data/demo come from the verified team blend on Test at 67e78dd. The interface reads these forecasts and precomputed orders directly. The team blend remains a research candidate pending fresh validation. [Research evidence](https://github.com/sidnim12/rt04/tree/Test)
