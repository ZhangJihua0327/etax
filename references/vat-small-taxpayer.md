# VAT Small Taxpayer Reference

Always verify current policy from official sources before finalizing line recommendations.

## June 2026 Working Rule

As checked during the 2026 Q1 filing workflow:

- Small-scale taxpayer quarterly VAT threshold: quarterly sales not exceeding RMB 300,000 may qualify for exemption.
- For an individual industrial and commercial household using the small-scale main VAT return:
  - Put the total qualifying exempt sales in line 9 `免税销售额`.
  - Put qualifying non-taxable threshold sales in line 11 `未达起征点销售额`.
  - Put the total exemption amount in line 17 `本期免税额`.
  - Put the corresponding exemption amount in line 19 `未达起征点免税额`.
- For services/intangibles/real estate, use the corresponding service-side column in the main form.
- Do not also put the same exempt sales in line 1 or line 3.

## Standard Form Line Mapping

For an individual industrial and commercial household whose qualifying quarterly sales do not exceed the threshold and that has not waived exemption:

| Line | Item | Working value |
|---|---|---|
| 9 | 免税销售额 | period sales |
| 11 | 未达起征点销售额 | period sales |
| 15 | 本期应纳税额 | 0 |
| 17 | 本期免税额 | period sales x 3% |
| 19 | 未达起征点免税额 | period sales x 3% |
| 20 | 应纳税额合计 | 0 |
| 21 | 本期预缴税额 | actual prepayment, otherwise 0 |
| 22 | 本期应补（退）税额 | line 20 - line 21 |
| 23 | 城市维护建设税本期应补（退）税额 | normally 0 when VAT payable is 0 |
| 24 | 教育费附加本期应补（退）费额 | normally 0 when VAT payable is 0 |
| 25 | 地方教育附加本期应补（退）费额 | normally 0 when VAT payable is 0 |

Validate the standard-form relationships:

```text
line 9 = line 10 + line 11 + line 12
line 17 = line 18 + line 19
line 20 = line 15 - line 16
line 22 = line 20 - line 21
```

For Q1, `本年累计` normally equals `本期数`. For Q2-Q4, calculate `本年累计` from January 1 through the period end rather than copying the current-quarter amount.

## Calculation

For a qualifying small-scale taxpayer that has not waived the exemption:

```text
period_sales = sum(invoice amount, net of red-letter corrections)
exemption_amount = period_sales * applicable_levy_rate
vat_payable = 0
additional_taxes = 0, usually auto-derived when VAT payable is 0
```

In the June 2026 case, the working levy rate used for exemption amount was 3%.

## Jiangsu Pilot Form

Jiangsu started a VAT and additional-tax return pilot for selected taxpayers on 2026-06-01. A selected taxpayer may see `增值税及附加税费申报表（试行）`, including a business information form, main form, sales details and additional-tax details.

- First identify whether the electronic tax bureau assigned the taxpayer to the pilot.
- If the pilot form is shown, do not directly apply standard-form lines 9, 11, 17 and 19.
- Use the live pilot form and the Jiangsu official filling instructions to remap the same underlying sales, exemption and prepayment data.
- Ask for a screenshot or exported blank form when the live interface cannot be inspected.

## Review Checklist

Before telling the user to use the draft values:

- Confirm taxpayer type: individual industrial and commercial household vs company.
- Confirm small-scale taxpayer status.
- Confirm quarterly filing period and whether all invoice records for the period are present.
- Check whether there is non-invoiced income.
- Check whether any special VAT items, prepayments, cross-region construction service reporting, or waiver of exemption apply.
- Check whether Jiangsu has assigned the taxpayer to the 2026 pilot return.
- Check electronic tax bureau auto-populated data against the draft before submission.

## Official Source Notes

Relevant official pages found in the 2026 Q1 workflow:

- `财政部 税务总局公告2026年第10号`: small-scale taxpayer VAT preferential policy continuation for 2026-01-01 to 2027-12-31.
- `国家税务总局公告2026年第6号` and related local tax bureau explanations: form-line adjustment guidance after the VAT law came into force.
- Standard form and filling instructions: https://12366.chinatax.gov.cn/bzds/003/003.html
- State Taxation Administration Announcement No. 6 of 2026: https://fgk.chinatax.gov.cn/zcfgk/c100012/c5247507/content.html
- Individual-business line 11/19 explanation: https://zhejiang.chinatax.gov.cn/art/2026/5/11/art_13314_654334.html
- Jiangsu pilot announcement dated 2026-05-28, effective 2026-06-01: https://jiangsu.chinatax.gov.cn/art/2026/6/1/art_22437_2121.html

Do not assume these remain current for future periods; browse official sources for later filings.
