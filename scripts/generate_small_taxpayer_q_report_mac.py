#!/usr/bin/env python3
"""macOS-friendly Q-report generator for the e-tax skill.

Skips win32com. Uses xlrd + xlwt + xlutils to fill the .xls financial-report
template while preserving layout, then reuses write_tax_workbook from the
Windows sibling script to build the VAT/tax draft workbook.
"""
import argparse
import datetime as dt
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from generate_small_taxpayer_q_report_win import (  # type: ignore
    GOODS_LABOR_COLUMN,
    SERVICE_COLUMN,
    load_invoice_rows,
    money_sum,
    money_sum_by_vat_column,
    quarter_label,
    write_tax_workbook,
)

import xlrd
import xlwt
from xlutils.copy import copy as xl_copy


COL = "ABCDEFGHIJ"


def addr_to_rc(addr: str):
    col = COL.index(addr[0])
    row = int(addr[1:]) - 1
    return row, col


def write_cell(sheet, addr, value, style=None):
    r, c = addr_to_rc(addr)
    if style is not None:
        sheet.write(r, c, value, style)
    else:
        sheet.write(r, c, value)


def fill_financial_report_mac(
    template: pathlib.Path,
    output: pathlib.Path,
    rows,
    start: dt.date,
    end: dt.date,
    monthly_wages: float,
    monthly_fixed_cost: float,
    opening_cash: float,
):
    rb = xlrd.open_workbook(str(template), formatting_info=True)
    wb = xl_copy(rb)

    seller_id = next(r["销方识别号"] for r in rows if r.get("销方识别号"))
    seller_name = next(r["销方名称"] for r in rows if r.get("销方名称"))
    revenue = money_sum(rows, "金额")
    total_with_tax = money_sum(rows, "价税合计")
    months = (end.year - start.year) * 12 + end.month - start.month + 1
    wages = monthly_wages * months
    fixed_cost = monthly_fixed_cost * months
    operating_cost = wages + fixed_cost
    profit = round(revenue - operating_cost, 2)

    # Cash flow figures (assume all revenue collected, all costs paid cash)
    cash_in = total_with_tax
    cash_out = wages + fixed_cost
    net_cash = round(cash_in - cash_out, 2)
    closing_cash = round(opening_cash + net_cash, 2)

    money_style = xlwt.easyxf(
        "align: horiz right, vert center;",
        num_format_str="#,##0.00",
    )
    text_style = xlwt.easyxf("align: horiz left, vert center;")

    # === Sheet 0: 资产负债表 ===
    bs = wb.get_sheet(0)
    write_cell(bs, "D3", seller_id, text_style)
    write_cell(bs, "H3", seller_name, text_style)
    write_cell(bs, "D4", start.isoformat(), text_style)
    write_cell(bs, "H4", end.isoformat(), text_style)

    # Money on hand (货币资金)
    write_cell(bs, "D7", closing_cash, money_style)  # 期末
    write_cell(bs, "E7", opening_cash, money_style)  # 年初 (using given opening balance)

    # 流动资产合计 = 货币资金 only in this draft
    write_cell(bs, "D21", closing_cash, money_style)
    write_cell(bs, "E21", opening_cash, money_style)
    # 资产合计
    write_cell(bs, "D37", closing_cash, money_style)
    write_cell(bs, "E37", opening_cash, money_style)

    # 所有者权益: 未分配利润 = profit; 期初=0 假设; 期末=profit
    write_cell(bs, "H35", profit, money_style)   # 未分配利润 期末
    write_cell(bs, "I35", 0, money_style)        # 年初
    # 实收资本 让期初=opening_cash 平衡资产负债
    write_cell(bs, "H32", opening_cash + 0, money_style)  # 期末实收资本（含拟平衡）
    write_cell(bs, "I32", opening_cash, money_style)      # 年初实收资本
    # 所有者权益合计
    write_cell(bs, "H36", round(opening_cash + profit, 2), money_style)
    write_cell(bs, "I36", opening_cash, money_style)
    # 负债合计 (0) 保持空; 负债+所有者权益总计
    write_cell(bs, "H37", round(opening_cash + profit, 2), money_style)
    write_cell(bs, "I37", opening_cash, money_style)

    # === Sheet 1: 利润表_月季报 ===
    pl = wb.get_sheet(1)
    write_cell(pl, "D3", seller_id, text_style)
    write_cell(pl, "F3", seller_name, text_style)
    write_cell(pl, "D4", start.isoformat(), text_style)
    write_cell(pl, "F4", end.isoformat(), text_style)
    write_cell(pl, "D6", revenue, money_style)  # 营业收入 本期
    write_cell(pl, "E6", revenue, money_style)  # 本年累计 (Q2: 若无Q1数据则等于本期, 需人工复核)
    write_cell(pl, "D7", operating_cost, money_style)  # 营业成本
    write_cell(pl, "E7", operating_cost, money_style)
    # 二、营业利润 = 收入-成本
    write_cell(pl, "D26", profit, money_style)
    write_cell(pl, "E26", profit, money_style)
    # 三、利润总额
    write_cell(pl, "D35", profit, money_style)
    write_cell(pl, "E35", profit, money_style)
    # 所得税费用 0
    write_cell(pl, "D36", 0, money_style)
    write_cell(pl, "E36", 0, money_style)
    # 四、净利润
    write_cell(pl, "D37", profit, money_style)
    write_cell(pl, "E37", profit, money_style)

    # === Sheet 2: 现金流量表_月季报 ===
    cf = wb.get_sheet(2)
    write_cell(cf, "D3", seller_id, text_style)
    write_cell(cf, "F3", seller_name, text_style)
    write_cell(cf, "D4", start.isoformat(), text_style)
    write_cell(cf, "F4", end.isoformat(), text_style)
    write_cell(cf, "D7", cash_in, money_style)  # 销售收到的现金
    write_cell(cf, "E7", cash_in, money_style)
    write_cell(cf, "D10", wages, money_style)   # 支付职工薪酬
    write_cell(cf, "E10", wages, money_style)
    write_cell(cf, "D12", fixed_cost, money_style)  # 支付其他与经营活动有关的现金
    write_cell(cf, "E12", fixed_cost, money_style)
    write_cell(cf, "D13", net_cash, money_style)  # 经营活动现金流量净额
    write_cell(cf, "E13", net_cash, money_style)
    # 投资/筹资 = 0 -> 现金净增加额 = 经营净额
    write_cell(cf, "D20", 0, money_style)
    write_cell(cf, "E20", 0, money_style)
    write_cell(cf, "D27", 0, money_style)
    write_cell(cf, "E27", 0, money_style)
    write_cell(cf, "D28", net_cash, money_style)  # 现金净增加额
    write_cell(cf, "E28", net_cash, money_style)
    write_cell(cf, "D29", opening_cash, money_style)  # 期初现金余额
    write_cell(cf, "E29", opening_cash, money_style)
    write_cell(cf, "D30", closing_cash, money_style)  # 期末现金余额
    write_cell(cf, "E30", closing_cash, money_style)

    wb.save(str(output))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--invoice", required=True, type=pathlib.Path)
    p.add_argument("--template", required=True, type=pathlib.Path)
    p.add_argument("--period-start", required=True, type=lambda s: dt.date.fromisoformat(s))
    p.add_argument("--period-end", required=True, type=lambda s: dt.date.fromisoformat(s))
    p.add_argument("--monthly-wages", type=float)
    p.add_argument("--monthly-fixed-cost", type=float)
    p.add_argument("--period-wages", type=float, help="Total wages for the whole period (overrides monthly-wages)")
    p.add_argument("--period-fixed-cost", type=float, help="Total fixed cost for the whole period (overrides monthly-fixed-cost)")
    p.add_argument("--opening-cash", required=True, type=float)
    p.add_argument("--levy-rate", type=float, default=0.03)
    p.add_argument("--default-vat-column", choices=["service", "goods"], default="service")
    p.add_argument("--output-dir", type=pathlib.Path, default=pathlib.Path("."))
    args = p.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    rows = load_invoice_rows(args.invoice, args.period_start, args.period_end)
    months = (args.period_end.year - args.period_start.year) * 12 + args.period_end.month - args.period_start.month + 1
    if args.period_wages is not None:
        monthly_wages = args.period_wages / months
    elif args.monthly_wages is not None:
        monthly_wages = args.monthly_wages
    else:
        raise SystemExit("Must provide --monthly-wages or --period-wages")
    if args.period_fixed_cost is not None:
        monthly_fixed_cost = args.period_fixed_cost / months
    elif args.monthly_fixed_cost is not None:
        monthly_fixed_cost = args.monthly_fixed_cost
    else:
        raise SystemExit("Must provide --monthly-fixed-cost or --period-fixed-cost")
    label = quarter_label(args.period_start)
    financial = args.output_dir / f"{label}-financial-report-draft.xls"
    tax = args.output_dir / f"{label}-tax-filing-draft.xlsx"
    default_col = SERVICE_COLUMN if args.default_vat_column == "service" else GOODS_LABOR_COLUMN

    fill_financial_report_mac(
        args.template, financial, rows,
        args.period_start, args.period_end,
        monthly_wages, monthly_fixed_cost,
        args.opening_cash,
    )
    write_tax_workbook(
        tax, args.invoice, args.template, rows,
        args.period_start, args.period_end,
        monthly_wages, monthly_fixed_cost,
        args.levy_rate, default_col,
    )
    print(f"created: {financial}")
    print(f"created: {tax}")


if __name__ == "__main__":
    main()
