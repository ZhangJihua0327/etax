# VAT Small Taxpayer Reference

Always verify current policy from official sources before finalizing line recommendations.

## June 2026 Working Rule

As checked during the 2026 Q1 filing workflow:

- Small-scale taxpayer quarterly VAT threshold: quarterly sales not exceeding RMB 300,000 may qualify for exemption.
- For an individual industrial and commercial household using the small-scale main VAT return:
  - Put qualifying non-taxable threshold sales in line 11 `未达起征点销售额`.
  - Put the corresponding exemption amount in line 19 `未达起征点免税额`.
- For services/intangibles/real estate, use the corresponding service-side column in the main form.

## Calculation

For a qualifying small-scale taxpayer that has not waived the exemption:

```text
period_sales = sum(invoice amount, net of red-letter corrections)
exemption_amount = period_sales * applicable_levy_rate
vat_payable = 0
additional_taxes = 0, usually auto-derived when VAT payable is 0
```

In the June 2026 case, the working levy rate used for exemption amount was 3%.

## Review Checklist

Before telling the user to use the draft values:

- Confirm taxpayer type: individual industrial and commercial household vs company.
- Confirm small-scale taxpayer status.
- Confirm quarterly filing period and whether all invoice records for the period are present.
- Check whether there is non-invoiced income.
- Check whether any special VAT items, prepayments, cross-region construction service reporting, or waiver of exemption apply.
- Check electronic tax bureau auto-populated data against the draft before submission.

## Official Source Notes

Relevant official pages found in the 2026 Q1 workflow:

- `财政部 税务总局公告2026年第10号`: small-scale taxpayer VAT preferential policy continuation for 2026-01-01 to 2027-12-31.
- `国家税务总局公告2026年第6号` and related local tax bureau explanations: form-line adjustment guidance after the VAT law came into force.

Do not assume these remain current for future periods; browse official sources for later filings.
