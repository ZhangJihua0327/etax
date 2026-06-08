---
name: e-tax
description: Assist Chinese small-scale taxpayers, especially individual industrial and commercial households, with electronic tax bureau financial statement drafts and VAT return drafts from local invoice export spreadsheets and tax bureau financial report templates. Use when the user asks to prepare 小规模纳税人申报, 电子税务局财务报表, 增值税申报表, 小企业会计准则月季报, 发票汇总, or quarterly tax filing workbooks. This skill produces reviewable drafts only and must not submit tax returns automatically.
---

# E-Tax

Create reviewable drafts for Chinese electronic tax bureau filings from local invoice exports and official-style report templates.

## Guardrails

- Treat all outputs as draft calculations for human review. Do not log in, click submit, sign, pay, or otherwise complete tax filings without explicit user action.
- Verify current tax policy from official tax authority or finance ministry sources before relying on thresholds, form lines, or exemptions.
- Preserve the source template layout when filling financial statements.
- Surface assumptions explicitly, especially cash collection, unpaid expenses, opening balances, non-invoice income, income tax, and other receivables/payables.

## Workflow

1. Locate inputs:
   - Invoice export, usually an `.xlsx` with sheets such as `发票基础信息`.
   - Use the bundled quarterly template at `assets/templates/财务报表报送与信息采集（小企业会计准则）月季报.xls` unless the user supplies a newer template.
   - The bundled annual template is at `assets/templates/财务报表报送与信息采集（小企业会计准则）年报.xls`; the current generator does not yet fill annual reports.
2. Inspect invoice fields and report templates before writing.
3. Identify the VAT form version shown by the electronic tax bureau:
   - Standard `增值税及附加税费申报表（小规模纳税人适用）`.
   - Jiangsu pilot `增值税及附加税费申报表（试行）`, used for selected taxpayers from 2026-06-01.
   - Do not reuse standard-form line numbers when the taxpayer is assigned to the pilot form; remap against the live form and its official instructions.
4. Confirm period and costs:
   - Quarter start/end.
   - Monthly wage expense.
   - Monthly fixed costs such as fuel.
5. Generate drafts with `scripts/generate_small_taxpayer_q_report.py`.
6. Validate:
   - Financial statements balance.
   - No Excel formula errors.
   - VAT draft line recommendations match current policy and taxpayer type.
   - For the standard form, verify the relationships `9=10+11+12`, `17=18+19`, `20=15-16`, and `22=20-21`.
7. Report generated files and key assumptions.

## Script

Use the bundled script for the standard quarterly workflow:

```powershell
python scripts\generate_small_taxpayer_q_report.py `
  --invoice "全量发票查询导出结果.xlsx" `
  --template "assets\templates\财务报表报送与信息采集（小企业会计准则）月季报.xls" `
  --period-start 2026-01-01 `
  --period-end 2026-03-31 `
  --monthly-wages 38000 `
  --monthly-fixed-cost 35000 `
  --output-dir .
```

The script creates:

- `{period}-financial-report-draft.xls`
- `{period}-tax-filing-draft.xlsx`

## References

- Read `references/field-mapping.md` when deciding where values go in the financial report template.
- Read `references/vat-small-taxpayer.md` when preparing the VAT return draft or explaining the VAT line recommendations.
