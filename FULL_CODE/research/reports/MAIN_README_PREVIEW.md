# Zenith RT-04

**How much stock should a retailer buy for a product that has never been sold?**

This project forecasts the first eight weeks of demand for 150 new products. Buyers can compare expected sales with the cost of ordering too much or too little.

[Research findings](https://github.com/sidnim12/rt04/blob/Test/research/reports/ACCURACY_IMPROVEMENT_MASTER_REPORT.md) · [Experiments](https://github.com/sidnim12/rt04/tree/Test/research) · [Official challenge](https://www.zenith2k26.tech/problem-statements/?id=RT-04)

## Project status

Research is available on the **Test** branch. The product is awaiting approval. No application is published on this branch.

| Branch | Purpose |
| --- | --- |
| [main](https://github.com/sidnim12/rt04/tree/main) | Product release |
| [testing](https://github.com/sidnim12/rt04/tree/testing) | Product and integration tests |
| [Test](https://github.com/sidnim12/rt04/tree/Test) | Forecasting experiments and validation |

## Reading a forecast

Each SKU identifies one product. For each launch week, the forecast gives three estimates of national demand in units.

| Estimate | Meaning |
| --- | --- |
| P10 | Lower estimate |
| P50 | Median estimate |
| P90 | Upper estimate |

The range from P10 to P90 aims to cover 80% of weekly observations. The initial order uses the distribution of total eight-week demand and the buyer’s shortage and leftover costs.

## Explore the research

~~~bash
git clone --branch Test --single-branch https://github.com/sidnim12/rt04.git
cd rt04
~~~

Follow the [research setup guide](https://github.com/sidnim12/rt04/blob/Test/research/README.md) to prepare the organizer data and run the experiments. Historical results use synthetic data. Only organizers can score the hidden launches.
