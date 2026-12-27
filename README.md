# Seppa

A hackathon prototype of an air quality dashboard for North America, built around NASA's TEMPO satellite mission.
It shows a map, a forecast and health alerts. Built by Team StrawHats for a NASA hackathon.

**Status:** prototype. The hosted version is offline.

## What is real and what is simulated

| Part | State |
|---|---|
| Satellite processing (`New folder/`) | Python scripts that read TEMPO nitrogen dioxide (NO2) files and drop low-quality readings |
| Prediction model (`backend/`) | Random Forest training code, one model per city and pollutant. **Not connected to the dashboard forecast** |
| Dashboard forecast (`app/api/forecast`) | Hand-written formulas with **simulated** satellite values. Uses live weather if an API key is set |
| Map | Adds or falls back to sample data when live data is missing |

## What I would fix first

1. Connect the trained model to the dashboard forecast.
2. Test the model properly. It is tested on a random 20% of the data, so it can train on hours that come after the ones it is tested on. The test should use only the latest dates.

## Run it

```bash
npm install
npm run dev      # http://localhost:3000
```

`.env.example` lists the API keys. License: Apache-2.0.
