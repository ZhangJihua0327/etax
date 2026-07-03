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
- In a live electronic tax bureau page, read the visible row label and column label before changing any amount. Do not rely on row position alone.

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
   - VAT sales are classified into the correct main-form column. For 2026 rules, `货物及劳务` means goods plus processing/repair/replacement services; ordinary services, construction services, leasing, pump service, intangibles and real estate belong in `服务、不动产和无形资产`.
   - For the standard form, verify the relationships `9=10+11+12`, `17=18+19`, `20=15-16`, and `22=20-21`.
7. Report generated files and key assumptions.

## Live Form Review

When helping with an already-open electronic tax bureau page:

- Use the current page as the source of truth for field labels and auto-populated values.
- If the page warns that an应税服务 taxpayer has values in `货物及劳务-本期数`, review invoice item names and tax classification before changing amounts.
- For a small-scale individual industrial and commercial household under the quarterly threshold, the common standard-form draft is: line 9 and line 11 for exempt/under-threshold sales, line 17 and line 19 for the related exemption amount, line 20/22 and additional-tax lines normally zero when no prepayment applies.
- For Q1, `本年累计` normally equals `本期数`; for later quarters, calculate cumulative values from January 1 through period end.
- Before any external-effect action such as `暂存`, `提交申报`, `签名`, or `缴税`, stop and require explicit user confirmation at action time.

## Script

The skill ships one dispatcher plus two platform implementations under `scripts/`:

- `generate_small_taxpayer_q_report.py` — dispatcher; auto-selects the Windows or macOS/Linux implementation based on `sys.platform`.
- `generate_small_taxpayer_q_report_win.py` — Windows implementation. Uses `win32com.client` to open the protected `.xls` template through Excel, so layout, merged cells and column widths stay intact.
- `generate_small_taxpayer_q_report_mac.py` — macOS/Linux implementation. Uses `xlrd(formatting_info=True) + xlutils.copy + xlwt.easyxf` to preserve the template layout without Excel/COM. Requires `--opening-cash` because it also writes the balance-sheet money-on-hand figure.

Common CLI:

```bash
python scripts/generate_small_taxpayer_q_report.py \
  --invoice "全量发票查询导出结果.xlsx" \
  --template "assets/templates/财务报表报送与信息采集（小企业会计准则）月季报.xls" \
  --period-start 2026-04-01 \
  --period-end 2026-06-30 \
  --period-wages 60000 \
  --period-fixed-cost 50000 \
  --opening-cash 59729.50 \
  --default-vat-column service \
  --output-dir .
```

Pass `--period-wages` / `--period-fixed-cost` (period totals) instead of `--monthly-wages` / `--monthly-fixed-cost` when the user quotes a quarterly total; that avoids float drift such as `50000 / 3 * 3 = 50000.01`. `--opening-cash` is required on macOS (used for both the cash-flow opening balance and the balance-sheet money-on-hand line) and is ignored by the Windows implementation.

The script creates:

- `{period}-financial-report-draft.xls`
- `{period}-tax-filing-draft.xlsx`

## References

- Read `references/field-mapping.md` when deciding where values go in the financial report template.
- Read `references/vat-small-taxpayer.md` when preparing the VAT return draft or explaining the VAT line recommendations.
