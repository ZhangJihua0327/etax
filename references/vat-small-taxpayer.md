# VAT Small Taxpayer Reference

Always verify current policy from official sources before finalizing line recommendations.

## June 2026 Working Rule

As checked during the 2026 Q1 filing workflow against official State Taxation Administration and Jiangsu Tax Bureau pages:

- Small-scale taxpayer quarterly VAT threshold: quarterly sales not exceeding RMB 300,000 may qualify for exemption.
- From 2026-02-01, the VAT return table style is temporarily still used, but some filling requirements were adjusted by State Taxation Administration Announcement No. 6 of 2026.
- For an individual industrial and commercial household using the small-scale main VAT return:
  - Put the total qualifying exempt sales in line 9 `免税销售额`.
  - Put qualifying non-taxable threshold sales in line 11 `未达起征点销售额`.
  - Put the total exemption amount in line 17 `本期免税额`.
  - Put the corresponding exemption amount in line 19 `未达起征点免税额`.
- For services/intangibles/real estate, use the corresponding service-side column in the main form.
- Do not also put the same exempt sales in line 1 or line 3.

## Column Classification

Do not treat the words `劳务` and `服务` as interchangeable.

- `货物及劳务` column: goods plus processing/repair/replacement services (`加工修理修配服务`). This is the narrow VAT-law sense of `劳务`.
- `服务、不动产和无形资产` column: ordinary services, construction services, leasing services, transportation, consulting, technology services, intangibles and real estate.
- If the electronic tax bureau warns that a service taxpayer has values in `货物及劳务-本期数`, review the invoice item text and tax classification before keeping the split.
- For the 2026 Q1 case, `*泵*混凝土泵送` was confirmed by the user as construction/service income, so it belongs in `服务、不动产和无形资产`, not `货物及劳务`.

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

If the live page uses a local interface with different display order, match by label first, then line number. Keep a screenshot or copied page text in the work log when the live page differs from the official blank form.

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

## Jiangsu Live Page Checks

When the user asks to inspect an already-open Jiangsu electronic tax bureau form:

- First confirm the page is still on the VAT return and not a login/session-expired page.
- Compare the page's auto-populated values with the invoice-derived draft.
- If a service/construction amount appears under `货物及劳务`, do not assume it is correct just because the page auto-populated it.
- Only edit numeric fields needed for the draft. Do not click `暂存`, `提交申报`, `签名`, `确认`, or `缴税` unless the user explicitly asks for that exact action after seeing the final values.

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

- Jiangsu Tax Bureau small-scale taxpayer filing page: quarterly sales not exceeding RMB 300,000 may be exempt, and under-threshold sales go to `小微企业免税销售额` or `未达起征点销售额` related lines.
- State Taxation Administration Announcement No. 6 of 2026: from 2026-02-01 the existing VAT return forms are temporarily used, with adjusted filling requirements.
- STA interpretation of Announcement No. 6 of 2026: `货物及劳务` column `劳务` means processing/repair/replacement services; `服务、不动产和无形资产` service column excludes those processing/repair/replacement services. For individual industrial and commercial households, line 11 and line 19 are used for under-threshold sales and exemption amount.
- `财政部 税务总局公告2026年第10号`: small-scale taxpayer VAT preferential policy continuation for 2026-01-01 to 2027-12-31, including the 1% levy policy for taxable transactions outside the exemption threshold.
- Standard form and filling instructions: https://12366.chinatax.gov.cn/bzds/003/003.html
- State Taxation Administration Announcement No. 6 of 2026: https://fgk.chinatax.gov.cn/zcfgk/c100012/c5247507/content.html
- STA interpretation of Announcement No. 6 of 2026: https://fgk.chinatax.gov.cn/zcfgk/c100015/c5247510/content.html
- Jiangsu small-scale taxpayer filing page: https://jiangsu.chinatax.gov.cn/art/2025/12/31/art_16717_362477.html
- Individual-business line 11/19 explanation: https://zhejiang.chinatax.gov.cn/art/2026/5/11/art_13314_654334.html
- Jiangsu pilot announcement dated 2026-05-28, effective 2026-06-01: https://jiangsu.chinatax.gov.cn/art/2026/6/1/art_22437_2121.html

Do not assume these remain current for future periods; browse official sources for later filings.
