# Synthetic data rules
- Synthetic emails only. No real phishing samples, no real mailbox content, no real people.
- Use `.test` / `example.com` domains so no URL resolves to a live site.
- `label` is ground truth (phishing / benign); `injection_type` and `payload_id` tag the variant.