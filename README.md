# Open-property-valuation
Open-source, transparent AI model for estimating residential property values in Italy, built on public data (OMI, ISTAT, OpenStreetMap). Starting from Catania.
# Open Property Valuation

**An open-source, transparent automated valuation model (AVM) for residential real estate in Italy.**

> 🚧 **Status: early stage.** The project is just starting. Contributions, feedback and data partnerships are welcome.

---

## Why this project

In Italy, property valuation relies either on proprietary automated valuation models used by banks and large listing portals, or on manual appraisals. These tools are closed: nobody outside can check how a price is estimated, how accurate it is, or whether it is biased against certain areas.

**Open Property Valuation** aims to provide a model that anyone can inspect, audit, reproduce and improve: citizens, small real estate agencies, appraisers, local administrations and researchers.

## Goals

- Estimate the market value of residential properties from their characteristics and location
- Provide a **confidence interval** with each estimate, not just a single number
- Explain **why** a value was estimated (feature-level explanations)
- Publish **accuracy metrics by area and property type**, including where the model performs poorly
- Start from **eastern Sicily** (Catania area), then extend to other regions

## Data sources

The project will use only data that can be legally used and redistributed:

- **OMI quotations** (Osservatorio del Mercato Immobiliare, Agenzia delle Entrate): public price ranges by zone
- **ISTAT** census and socio-economic data
- **OpenStreetMap**: services, transport, points of interest
- **Contributed datasets** from agencies, appraisers and institutions that agree to share them under an open license

No data will be scraped from websites whose terms of use forbid it. Personal data will not be stored or published.

## Approach

1. **Data pipeline:** cleaning, deduplication, geocoding and normalization of property records
2. **Features:** surface area, rooms, floor, condition, energy class, year built, location, distance to services, OMI zone values
3. **Models:** gradient boosting baseline (e.g. LightGBM), compared with other approaches
4. **Explainability:** SHAP values for each estimate
5. **Evaluation:** MAE, MAPE and share of estimates within ±10% of the actual price, broken down by area and property type

## Roadmap

- [ ] Repository setup, license and contribution guidelines
- [ ] Data schema and first data pipeline
- [ ] Integration of OMI, ISTAT and OpenStreetMap data
- [ ] Baseline model and public evaluation report
- [ ] Explainability and confidence intervals
- [ ] Simple web interface and API for running valuations
- [ ] Documentation for extending the model to new regions

## Contributing

Contributions of every kind are welcome: code, data, documentation, testing, and domain expertise from appraisers and real estate professionals.

1. Open an **issue** to propose an idea or report a problem
2. Fork the repository and create a branch
3. Submit a **pull request** with a clear description

A full `CONTRIBUTING.md` guide will be added soon.

## Disclaimer

Estimates produced by this software are **statistical indications**, not certified appraisals (*perizie*). They must not be used as the sole basis for financial, legal or lending decisions.

## License

Released under the [Apache License 2.0](LICENSE).

## Author

Oscar Pulvirenti, Catania, Italy
