# E-Commerce Growth, SEO & API Performance Hub

A Streamlit dashboard for exploring e-commerce growth, SEO acquisition, and API health across Shopify and WordPress stores. It uses a reproducible synthetic sample of 1,000 records spanning the last 12 months; no live store or API credentials are required.

## Dashboard features

- **Shopify and WordPress analytics:** filter by platform, traffic source, and date range; compare sales, conversion rate, API latency, and error rate.
- **SEO funnel tracking:** review visitors and conversions alongside revenue attributed to Organic SEO, Paid Ads, Direct, and Social traffic.
- **JMeter/Postman-style API performance monitoring:** inspect monthly response-time trends, a 500 ms threshold, and a table of slow endpoints. This is a sample monitoring view and does not execute JMeter or Postman tests.
- **Key metrics:** total sales, conversion rate, average API latency, and API error rate.

## Run locally

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

Streamlit prints a local URL after startup. The dashboard data is generated in `app.py` and is deterministic between runs.