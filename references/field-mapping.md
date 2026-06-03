# Field Mapping

This mapping is for `财务报表报送与信息采集（小企业会计准则）月季报.xls` as observed in June 2026.

## Header Cells

资产负债表:

- `D3`: 纳税人识别号
- `H3`: 纳税人名称
- `D4`: 所属期起
- `H4`: 所属期止

利润表_月季报:

- `D3`: 纳税人识别号
- `F3`: 纳税人名称
- `D4`: 所属期起
- `F4`: 所属期止

现金流量表_月季报:

- `D3`: 纳税人识别号
- `F3`: 纳税人名称
- `D4`: 所属期起
- `F4`: 所属期止

## Standard Draft Assumptions

When the user only provides invoice records plus monthly wages and fixed costs:

- Treat invoice `金额` total for the period as 营业收入.
- Treat `monthly_wages * months` plus `monthly_fixed_cost * months` as 营业成本.
- Treat all invoiced revenue as collected cash unless the user says otherwise.
- Treat wage and fixed costs as paid cash unless the user says otherwise.
- Leave opening balances, receivables/payables, income tax, borrowings, and capital accounts at zero unless provided.

## Financial Statement Lines

利润表_月季报:

- `D6/E6`: 一、营业收入
- `D7/E7`: 减：营业成本
- `D26/E26`: 二、营业利润
- `D35/E35`: 三、利润总额
- `D36/E36`: 所得税费用, default 0 without user-provided tax
- `D37/E37`: 四、净利润

现金流量表_月季报:

- `D7/E7`: 销售产成品、商品、提供劳务收到的现金
- `D10/E10`: 支付的职工薪酬
- `D12/E12`: 支付其他与经营活动有关的现金
- `D13/E13`: 经营活动产生的现金流量净额
- `D28/E28`: 现金净增加额
- `D29/E29`: 期初现金余额, default 0
- `D30/E30`: 期末现金余额

资产负债表:

- `D7`: 货币资金期末余额
- `E7`: 货币资金年初余额
- `D21/E21`: 流动资产合计
- `D37/E37`: 资产合计
- `H35`: 未分配利润期末余额
- `I35`: 未分配利润年初余额
- `H36/I36`: 所有者权益合计
- `H37/I37`: 负债和所有者权益总计

## Template Protection

Some tax bureau `.xls` templates are protected. If direct cell writing fails, copy the visible sheets into a new workbook, preserving layout, row heights, column widths, merged cells, and formulas, then fill the unprotected copy. Keep the original template unchanged.
